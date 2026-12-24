"""Exercise the packaged CLI without contacting the live grade service."""
import io
import json
from pathlib import Path
import runpy
import shutil
import tempfile
import unittest
from unittest.mock import patch
from urllib.error import HTTPError


class ApiTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        shutil.copyfile(Path(__file__).resolve().parents[1] / 'cs61a/mograde.py', root / 'mograde.py')
        (root / 'mograde.json').write_text(json.dumps({'id': 'cs61a-hw01'}))
        self.api = runpy.run_path(str(root / 'mograde.py'))['api']
        self.key = 'ma_' + '0' * 64
        opener = patch('urllib.request.build_opener')
        self.open = opener.start().return_value.open
        self.addCleanup(opener.stop)

    def test_cli_identifies_itself_for_status_and_submit(self):
        for route, payload in [('status?hw=cs61a-hw01&track=course', None), ('submit', {'results': {}})]:
            with self.subTest(route=route):
                self.open.return_value = io.BytesIO(b'{"ok":true}')
                self.assertTrue(self.api(route, self.key, payload)['ok'])
                request = self.open.call_args.args[0]
                self.assertTrue(request.get_header('User-agent', '').startswith('MoGrade-CLI/'))
                self.assertEqual(request.get_header('Authorization'), 'Bearer ' + self.key)

    def test_cloudflare_rejection_is_distinct_from_expired_key(self):
        for status, body, message in [(403, b'error code: 1010\n', 'Cloudflare.*1010'),
                                      (403, b'Forbidden', 'HTTP 403'), (401, b'{}', '密钥已撤销')]:
            with self.subTest(status=status, body=body):
                self.open.side_effect = HTTPError('https://example.invalid/', status, '', {}, io.BytesIO(body))
                with self.assertRaisesRegex(ValueError, message) as raised:
                    self.api('status?hw=cs61a-hw01', self.key)
                self.assertNotIn(self.key, str(raised.exception))


if __name__ == '__main__':
    unittest.main()
