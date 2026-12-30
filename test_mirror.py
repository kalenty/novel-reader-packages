import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import mirror
from desktop import scoop_manifest

class MirrorTests(unittest.TestCase):
    def test_mirror_includes_only_library_api_section(self):
        section=mirror.library_api()
        self.assertIn('YOUCE_TOKEN',section)
        self.assertIn('PATCH books/{id}',section)
        self.assertNotIn('## 关于发布',section)
        self.assertNotIn('install.sh',section)

    def test_publish_scopes(self):
        with patch.dict(mirror.os.environ,{'CNB_TOKEN':'test'}), patch('urllib.request.build_opener') as opener:
            response=opener.return_value.open.return_value.__enter__.return_value
            for scope in ('repo-code:rw','repo-release:rw'):
                response.read.return_value=json.dumps({'scopes':[scope]})
                with self.assertRaisesRegex(RuntimeError,'Missing CNB permissions'):
                    mirror.check_publish_scopes()
            response.read.return_value=json.dumps({'scopes':['repo-code:rw','repo-release:rw']})
            mirror.check_publish_scopes()

    def test_destinations(self):
        for bad in ('example','../site','https://github.com/abc/xyz','a/b?token=x','test/.git','a/b/../c','a/b.git/..'):
            with self.assertRaises(ValueError):
                mirror.repo_url(bad)
        repo=mirror.repo_url('example/youce')
        m=json.loads(Path('release.json').read_text())
        win=json.loads(scoop_manifest(m,repo))['architecture']['64bit']
        self.assertEqual(win['url'],repo+'/-/releases/download/'+m['tag']+'/youce-windows-amd64.zip')
        self.assertEqual(win['hash'],m['desktop']['youce-windows-amd64.zip'])
        with self.assertRaises(ValueError):
            mirror.api('example/youce','https://example.invalid/verify')

    def test_retry_and_downgrade(self):
        m=json.loads(Path('release.json').read_text())
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)
            dest=path/'export'
            dest.mkdir()
            (dest/'README.md').write_text('example')
            (dest/'release.json').write_text(json.dumps(m))
            remote=path/'bare.git'
            subprocess.check_call(['git','init','-q','--bare',str(remote)])
            with patch.object(mirror,'repo_url',return_value=str(remote)[:-4]),patch.object(mirror,'upload'),patch.object(mirror,'public_matches'):
                mirror.publish(path,dest,'example/youce',m)
                first=mirror.git(remote,'rev-parse','main')
                mirror.publish(path,dest,'example/youce',m)
                self.assertEqual(mirror.git(remote,'rev-parse','main'),first)
                with self.assertRaises(ValueError):
                    mirror.publish(path,dest,'example/youce',dict(m,packageVersion='0.0.1'))
                with self.assertRaises(ValueError):
                    mirror.publish(path,dest,'example/youce',dict(m,sha256='0'*64))
                self.assertEqual(mirror.git(remote,'rev-parse','main'),first)

    def test_refuse_unverified_bundle(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)
            (path/'release.json').write_bytes(Path('release.json').read_bytes())
            (path/'apt-site.tar.gz').write_bytes(b'changed')
            with self.assertRaisesRegex(ValueError,'archive mismatch'):
                mirror.prepare(path,path/'export','example/youce')
