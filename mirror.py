"""Replicate verified public assets. No application checkout or signing key needed."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.parse
import urllib.request

from deploy import unpack, validate_manifest, verify, verify_channel
from desktop import ASSETS, check_signature, scoop_manifest


def repo_url(slug):
    if not re.fullmatch(r'[a-z0-9][a-z0-9_-]*(?:/[a-z0-9][a-z0-9_-]*)+',slug):
        raise ValueError('Invalid CNB repository')
    return 'https://cnb.cool/'+slug


def library_api():
    readme=Path('README.md').read_text()
    start='<!-- library-api:start -->'
    end='<!-- library-api:end -->'
    if readme.count(start)!=1 or readme.count(end)!=1:
        raise ValueError('Missing library API documentation')
    section=readme.partition(start)[2].partition(end)[0].strip()
    if not section.startswith('## 书库 API\n'):
        raise ValueError('Invalid library API documentation')
    return section


def prepare(src, dest, slug):
    repo = repo_url(slug)
    m=json.loads((src/'release.json').read_text())
    validate_manifest(m)
    if m!=json.loads(Path('release.json').read_text()):
        raise ValueError('Not the current public release')
    archive=src/'apt-site.tar.gz'
    if hashlib.sha256(archive.read_bytes()).hexdigest()!=m['sha256']:
        raise ValueError('APT archive mismatch')
    dest.mkdir()
    apt=dest/'apt'
    unpack(archive,apt)
    verify(apt,allow_expired=True)
    active=verify_channel(apt,m['channel'])
    if active['sha256']!=m['packageSha256'] or active['version']!=m['packageVersion']:
        raise ValueError('Package differs from release')
    if (apt/'novel-reader.asc').read_bytes()!=Path('testdata/novel-reader.asc').read_bytes():
        raise ValueError('Unexpected certificate')
    digests=check_signature(src,dict(m,sha256=m['sourceBundleSha256']),apt/'novel-reader.gpg')
    if digests!=m['desktop']:
        raise ValueError('Desktop checksums differ')
    for filename in ['index.html','audit.json']:
        (apt/filename).unlink(missing_ok=True)
    (dest/'bucket').mkdir()
    (dest/'bucket/youce.json').write_text(scoop_manifest(m,repo))
    shutil.copyfile(src/'release.json',dest/'release.json')
    installer=Path('install.sh').read_text()
    github='https://kalenty.github.io/novel-reader-packages'
    marker='sites=('+github+' https://cnb.cool/7abb8ef3/youce-packages/-/git/raw/main/apt)'
    if marker not in installer:
        raise ValueError('Installer template missing')
    installer=installer.replace(marker,'sites=('+repo+'/-/git/raw/main/apt '+github+')')
    (dest/'install.sh').write_text(installer)
    checksum=hashlib.sha256((dest/'install.sh').read_bytes()).hexdigest()
    bootstrap=(f'(set -e; f=$(mktemp); trap \'rm -f "$f"\' EXIT; '
               f'curl -fsSL --proto "=https" --proto-redir "=https" {repo}/-/git/raw/main/install.sh -o "$f"; '
               f'echo "{checksum}  $f" | sha256sum -c -; bash "$f")')
    tag=m['tag']
    text=['# 游册 · Youce','',f'版本 [{m["applicationVersion"]}]({repo}/-/releases/tag/{tag})','']
    for name in ASSETS:
        text.append(f'- [{name}]({repo}/-/releases/download/{tag}/{name})')
    text+=['','Windows 解压后运行 `Youce.cmd`，Linux 解压后运行 `./youce`。浏览器打开 http://127.0.0.1:8080/。',
           '','## Termux ARM64','','```sh',bootstrap,'```',
           '','## Scoop','','```powershell',f'scoop bucket add youce {repo}','scoop install youce/youce','```','']
    text.extend([library_api(),''])
    (dest/'README.md').write_text('\n'.join(text))
    return m


class Direct(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None


def api(slug, path, payload=None, optional=False):
    root='https://api.cnb.cool/'+slug+'/-/releases'
    url=urllib.parse.urljoin(root+'/',path) if path else root
    if url!=root and not url.startswith(root+'/'):
        raise ValueError('Invalid CNB API path')
    req=urllib.request.Request(url,data=None if payload is None else json.dumps(payload).encode(),
        headers={'Authorization':'Bearer '+os.environ['CNB_TOKEN'],'Accept':'application/json','Content-Type':'application/json'})
    try:
        with urllib.request.build_opener(Direct).open(req,timeout=45) as res:
            data=res.read()
            return json.loads(data) if data else {}
    except urllib.error.HTTPError as e:
        if optional and e.code==404:
            return None
        raise RuntimeError(f'CNB API returned HTTP {e.code}') from None


def check_publish_scopes():
    # A read-only token could otherwise pass a complete retry of an existing release.
    req=urllib.request.Request('https://api.cnb.cool/user/token/introspect',
        headers={'Authorization':'Bearer '+os.environ['CNB_TOKEN'],'Accept':'application/json'})
    with urllib.request.build_opener(Direct).open(req,timeout=30) as res:
        scopes=json.load(res).get('scopes') or []
    missing={'repo-code:rw','repo-release:rw'}.difference(scopes)
    if missing:
        raise RuntimeError('Missing CNB permissions: '+', '.join(sorted(missing)))


def public_matches(url,path):
    with urllib.request.urlopen(url,timeout=90) as response:
        if response.geturl().split(':')[0]!='https' or response.read(path.stat().st_size+1)!=path.read_bytes():
            raise ValueError('Unexpected public download '+path.name)


def upload(src,slug,m):
    tag=m['tag']
    release=api(slug,'tags/'+tag,optional=True)
    if release is None:
        release=api(slug,'',dict(tag_name=tag,target_commitish='main',name='游册 · Youce '+m['applicationVersion'],
            body='Windows 使用 Youce.cmd，Linux 使用 ./youce。校验清单附 OpenPGP 签名。',prerelease=m['channel']=='testing'))
    rid=int(release['id'])
    existing={x['name'] for x in release.get('assets') or []}
    for name in (*ASSETS,'release.json'):
        path=src/name
        if name not in existing:
            info=api(slug,f'{rid}/asset-upload-url',dict(asset_name=name,size=path.stat().st_size,overwrite=False))
            if urllib.parse.urlsplit(info['upload_url']).scheme!='https':
                raise ValueError('Insecure upload URL')
            # A presigned PUT must never receive API credentials.
            req=urllib.request.Request(info['upload_url'],method='PUT',data=path.read_bytes(),
                                        headers={'Content-Type':'application/octet-stream'})
            with urllib.request.build_opener(Direct).open(req,timeout=180) as res:
                res.read()
            api(slug,info['verify_url'],{})
        public_matches(repo_url(slug)+'/-/releases/download/'+tag+'/'+name,path)


def git(work,*args):
    auth='!f() { if test "$1" = get; then printf "username=cnb\\npassword=%s\\n" "$CNB_TOKEN"; fi; }; f'
    return subprocess.check_output(['git','-c','credential.helper=','-c','credential.https://cnb.cool.helper='+auth,
         '-c','http.followRedirects=false','-c','user.name=Novel Reader Contributors',
         '-c','user.email=contributors@users.noreply.github.com','-c','commit.gpgSign=false',*args],cwd=work,text=True)


def publish(src,dest,slug,m):
    repo=repo_url(slug)
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)
        git(work,'init','-b','main')
        git(work,'remote','add','origin',repo+'.git')
        if not git(work,'ls-remote','--heads','origin').strip():
            (work/'README.md').write_text('# 游册 · Youce\n')
            git(work,'add','README.md')
            git(work,'commit','-m','Initialize distribution mirror')
            git(work,'push','origin','HEAD:main')
        else:
            git(work,'fetch','--depth=1','origin','main')
            git(work,'reset','--soft','FETCH_HEAD')
            names=set(git(work,'ls-tree','--name-only','HEAD').splitlines())
            if names-set(['README.md','release.json','install.sh','bucket','apt']):
                raise ValueError('Expected a dedicated distribution mirror')
            if 'release.json' in names:
                old=json.loads(git(work,'show','HEAD:release.json'))
                validate_manifest(old)
                if old['channel']==m['channel']:
                    if subprocess.call(['dpkg','--compare-versions',old['packageVersion'],'gt',m['packageVersion']])==0:
                        raise ValueError('Refusing downgrade')
                    if old['packageVersion']==m['packageVersion'] and old!=m:
                        raise ValueError('Refusing replacement')
        upload(src,slug,m)
        shutil.copytree(dest,work,dirs_exist_ok=True)
        git(work,'add','--all')
        if git(work,'diff','--cached','--name-only').strip():
            git(work,'commit','-m','Publish '+m['tag'])
            git(work,'push','origin','HEAD:main')
    for path in dest.rglob('*'):
        if path.is_file():
            public_matches(repo+'/-/git/raw/main/'+path.relative_to(dest).as_posix(),path)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('repository')
    parser.add_argument('release',type=Path)
    parser.add_argument('--publish',action='store_true')
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        dest=Path(tmp)/'mirror'
        manifest=prepare(args.release,dest,args.repository)
        if args.publish:
            check_publish_scopes()
            publish(args.release,dest,args.repository,manifest)
        print(('Published ' if args.publish else 'Validated ')+manifest['tag'])
