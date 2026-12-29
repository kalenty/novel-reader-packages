"""Verify and list only signed desktop release assets. Never execute incoming data."""
import hashlib
import subprocess

PACKAGES = ('youce-windows-amd64.zip','youce-linux-amd64.tar.gz','youce-linux-arm64.tar.gz')
ASSETS = (*PACKAGES,'SHA256SUMS','SHA256SUMS.asc')
SIGNER = 'CAB5A235DB1BED41C46AEF4D3AFC345B1F86DCD7'
REPO = 'https://github.com/kalenty/novel-reader-packages'
START = '<!-- downloads:start -->'
END = '<!-- downloads:end -->'


def verify_sums(directory, tag, incoming_digest):
    sums = (directory/'SHA256SUMS').read_text().splitlines()
    if len(sums)!=4 or sums[0]!='# '+tag+' '+incoming_digest:
        raise ValueError('Desktop manifest does not match the signed candidate')
    digests = {}
    for name,line in zip(PACKAGES,sums[1:]):
        digest = hashlib.sha256((directory/name).read_bytes()).hexdigest()
        if line != digest+'  '+name:
            raise ValueError('Unexpected desktop package or checksum')
        digests[name] = digest
    return digests


def prepare_desktop(source, directory, manifest, trusted_keyring):
    for name in ASSETS:
        obj = source+':'+name
        size = int(subprocess.check_output(['git','cat-file','-s',obj]))
        if not 0 < size < (95*1024**2 if name in PACKAGES else 16384):
            raise ValueError('Unexpected asset size')
        with (directory/name).open('xb') as f:
            subprocess.run(['git','show',obj],check=True,stdout=f)
    return check_signature(directory,manifest,trusted_keyring)


def check_signature(directory, manifest, trusted_keyring):
    status = subprocess.check_output(['gpgv','--status-fd','1','--keyring',str(trusted_keyring.resolve()),
                                      str(directory/'SHA256SUMS.asc'),str(directory/'SHA256SUMS')],text=True)
    if not any(line.startswith('[GNUPG:] VALIDSIG '+SIGNER+' ') for line in status.splitlines()):
        raise ValueError('Unexpected desktop signer')
    return verify_sums(directory,manifest['tag'],manifest['sha256'])


def downloads(text, manifest, english=False):
    if text.count(START)!=1 or text.count(END)!=1 or text.index(START)>text.index(END):
        raise ValueError('Missing or repeated download section')
    tag = manifest['tag']
    url = REPO+'/releases/download/'+tag+'/'
    release = REPO+'/releases/tag/'+tag
    label = 'Preview' if english else '预览版'
    if manifest['channel']=='stable':
        label = 'Stable' if english else '稳定版'
    lines = [START,'',f"**[{manifest['applicationVersion']} · {label}]({release})**",'',
             '| Platform | Download | Start |' if english else '| 平台 | 下载 | 启动方式 |',
             '| --- | --- | --- |']
    for platform,name in zip(('Windows x64','Linux x64','Linux ARM64'),PACKAGES):
        launcher = 'Youce.cmd' if name.endswith('.zip') else './youce'
        lines.append(f'| {platform} | [{name}]({url}{name}) | `{launcher}` |')
    lines.extend(['',f'[SHA256SUMS]({url}SHA256SUMS) · [SHA256SUMS.asc]({url}SHA256SUMS.asc)','',END])
    return text.split(START)[0]+'\n'.join(lines)+text.split(END)[1]


def scoop_manifest(manifest, repo=REPO):
    """Use the exact Windows archive already verified for this publication."""
    import json
    name = PACKAGES[0]
    package = {
        'version': manifest['applicationVersion'],
        'description': 'Youce local TXT and EPUB reader',
        'homepage': repo,
        'license': 'Proprietary',
        'architecture': {'64bit': {
            'url': repo+('/' if repo==REPO else '/-/')+'releases/download/'+manifest['tag']+'/'+name,
            'hash': manifest['desktop'][name],
        }},
        'bin': [['Youce.cmd', 'youce']],
        'post_install': 'New-Item -ItemType File -Force -Path (Join-Path $dir ".youce-scoop") | Out-Null',
    }
    return json.dumps(package, indent=4)+'\n'
