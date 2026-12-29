import hashlib
import tempfile
import unittest
from pathlib import Path

from desktop import PACKAGES, downloads, verify_sums


class DesktopTests(unittest.TestCase):
    def test_signed_checksums_are_bound_to_candidate_and_file_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            sums=['# release digest']
            for name in PACKAGES:
                data=name.encode()
                (out/name).write_bytes(data)
                sums.append(hashlib.sha256(data).hexdigest()+'  '+name)
            (out/'SHA256SUMS').write_text('\n'.join(sums)+'\n')
            self.assertEqual(set(verify_sums(out,'release','digest')),set(PACKAGES))
            with self.assertRaises(ValueError):
                verify_sums(out,'release','another')
            (out/PACKAGES[1]).write_bytes(b'changed')
            with self.assertRaises(ValueError):
                verify_sums(out,'release','digest')

    def test_readmes_refresh_only_downloads(self):
        manifest=dict(tag='testing-1.0.0-rc1-123456789abc',applicationVersion='1.0.0-rc1',channel='testing')
        for doc in ('README.md','README.en.md'):
            template=Path(doc).read_text()
            new=downloads(template,manifest,doc=='README.en.md')
            self.assertEqual(new,downloads(new,manifest,doc=='README.en.md'))
            self.assertIn('install.sh',new)
            for name in PACKAGES:
                self.assertIn('/download/'+manifest['tag']+'/'+name,new)
            self.assertNotIn('source.tar.gz',new)

    def test_scoop_tracks_verified_windows_release(self):
        import json
        from desktop import scoop_manifest
        release = json.loads(Path('release.json').read_text())
        data = json.loads(Path('bucket/youce.json').read_text())
        self.assertEqual(data, json.loads(scoop_manifest(release)))
        windows = data['architecture']['64bit']
        self.assertEqual(windows['hash'],release['desktop'][PACKAGES[0]])
        self.assertTrue(windows['url'].endswith('/'+release['tag']+'/'+PACKAGES[0]))
        self.assertEqual(data['bin'],[['Youce.cmd','youce']])
