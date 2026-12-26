"""Check the CS 61B client and packaging contract without a login or a network."""
import importlib.util
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

TOOLS = Path(__file__).resolve().parents[1]/'cs61b'


def module(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    loaded = importlib.util.module_from_spec(spec)
    with patch.object(sys, 'path', [str(TOOLS), *sys.path]):
        spec.loader.exec_module(loaded)
    return loaded


class ClientTests(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.catalog = json.loads((TOOLS/'catalog.json').read_text(encoding='utf-8'))
        hw = 'cs61b-hw01'
        (self.root/'mograde.json').write_text(json.dumps({'id': hw, **self.catalog[hw]}))
        path = self.root/'mograde.py'
        path.write_bytes((TOOLS/'mograde.py').read_bytes())
        self.cli = module(path)
        self.cli.KEY = self.root/'key'

    def test_manifest_reproducible(self):
        self.assertEqual(module(TOOLS/'catalog.py').manifest(), self.catalog)

    def test_incomplete_or_changed_reports_are_not_scored(self):
        groups = {'q1': {'tests': ['T#a', 'T#b']}}
        parse = self.cli.parse_results
        self.assertEqual(parse('T#a\ttrue\nT#b\tfalse\n', groups), {'q1': [True, False]})
        for report in ['', 'T#a\ttrue', 'T#b\tfalse\nT#a\ttrue', 'T#a\ttrue\nT#b\t1',
                       'T#a\ttrue\nT#a\ttrue', 'T#a\ttrue\nT#b\ttrue\nT#c\tfalse']:
            with self.subTest(report=report), self.assertRaises(ValueError):
                parse(report, groups)

    def test_other_course_key_never_sent(self):
        with patch('urllib.request.build_opener') as opener, self.assertRaises(ValueError):
            self.cli.api('status', 'ma_'+'0'*64)
        opener.assert_not_called()

    def test_submit_stops_on_version_mismatch_and_compile_failure(self):
        self.cli.KEY.write_text('mb_'+'0'*64)
        self.cli.KEY.chmod(0o600)
        for version in ['outdated', self.cli.SPEC['courseVersion']]:
            with patch.object(sys, 'argv', ['mograde.py', 'submit']), \
                 patch.object(self.cli, 'api', return_value={'version': version}) as api, \
                 patch.object(self.cli, 'check', side_effect=ValueError('编译失败')) as check:
                with self.assertRaises(ValueError):
                    self.cli.main()
                self.assertEqual(check.called, version != 'outdated')
                self.assertEqual(api.call_count, 1)
                self.assertTrue(api.call_args.args[0].startswith('status?'))

    def test_setup_adds_only_missing_files_and_checks_paths(self):
        unpack = module(TOOLS/'setup61b.py').unpack
        archive = self.root/'starter.zip'
        with ZipFile(archive, 'w') as out:
            out.writestr('rev/hw01/src/One.java', 'starter')
            out.writestr('rev/hw02/src/Two.java', 'unrelated')
            out.writestr('rev/unsafe/../outside', 'invalid')
        dest = self.root/'hw01'
        with ZipFile(archive) as src:
            self.assertEqual(unpack(src, 'hw01', dest), 1)
            target = dest/'src/One.java'
            target.write_text('answer')
            self.assertEqual(unpack(src, 'hw01', dest), 0)
            self.assertEqual(target.read_text(), 'answer')
            self.assertFalse((dest/'src/Two.java').exists())
            with self.assertRaises(ValueError):
                unpack(src, 'unsafe', dest)
            self.assertFalse((self.root/'outside').exists())


if __name__ == '__main__':
    unittest.main()
