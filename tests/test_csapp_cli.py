"""Offline contracts for the CS:APP client, grader adapters and handout installer."""

import contextlib
import hashlib
import io
import json
import runpy
import shutil
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parents[1] / "csapp"
with patch.object(sys, "path", [str(TOOLS), *sys.path]):
    import checks
    import setup_csapp
    from catalog import CATALOG
    from runner import Incomplete, Runner


def archive(name, value=b"initial", kind=tarfile.REGTYPE):
    stream = io.BytesIO()
    with tarfile.open(fileobj=stream, mode="w") as tar:
        member = tarfile.TarInfo(name)
        member.type = kind
        member.mode = 0o7777
        member.size = len(value)
        tar.addfile(member, io.BytesIO(value))
    return stream.getvalue()


class ClientTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def test_catalog_and_sources(self):
        self.assertEqual(json.loads((TOOLS / "catalog.json").read_text()), CATALOG)
        self.assertEqual(len({c["courseVersion"] for c in CATALOG.values()}), 10)
        public, local = 0, 0
        for key, item in CATALOG.items():
            self.assertEqual(key, "csapp-" + item["folder"])
            if item.get("mode") == "manual":
                self.assertEqual(key, "csapp-attacklab")
                self.assertEqual(len(item["course"]["q1"]["tests"]), 5)
                self.assertNotIn("url", item)
                self.assertNotIn("sha256", item)
                continue
            if item.get("mode") == "archive":
                self.assertEqual(key, "csapp-bounds")
                continue
            self.assertTrue(item["url"].startswith("https://csapp.cs.cmu.edu/3e/"))
            self.assertRegex(item["sha256"], r"^[a-f0-9]{64}$")
            for group in item["course"].values():
                self.assertTrue(group["selectors"])
                self.assertEqual(len(group["tests"]), len(group["labels"]))
                self.assertEqual(len({n.split(":")[0] for n in group["tests"]}), 1)
                if group.get("archived"):
                    self.assertTrue(group["optional"])
                    continue
                for name in group["tests"]:
                    self.assertEqual(name.startswith("local:"), group["optional"])
                    public += name.startswith("cmu:")
                    local += name.startswith("local:")
        self.assertEqual((public, local), (71, 11))

    def test_cli_runs_public_checks_until_an_explicit_question_is_selected(self):
        cli = self.root / "mograde.py"
        shutil.copyfile(TOOLS / "mograde.py", cli)
        for hw, defaults, extra in [
            ("csapp-malloclab", ["q1"], "q2"),
            ("csapp-archlab", ["q2", "q3"], "q1"),
        ]:
            spec = {"id": hw, **CATALOG[hw]}
            (self.root / "mograde.json").write_text(json.dumps(spec))
            for argv, wanted in [(["test"], defaults), (["test", extra], [extra])]:
                with (
                    patch.object(sys, "argv", ["mograde.py", *argv]),
                    patch("runner.grade") as grade,
                    contextlib.redirect_stdout(io.StringIO()),
                    self.assertRaises(SystemExit) as exit,
                ):
                    grade.return_value = {q: [True] * len(spec["course"][q]["tests"]) for q in wanted}
                    runpy.run_path(str(cli), run_name="__main__")
                self.assertEqual(exit.exception.code, 0)
                self.assertEqual(grade.call_args.args[2], wanted)

    def test_original_performance_metrics_have_no_custom_speed_threshold(self):
        runner = Runner(CATALOG["csapp-perflab"], self.root, ["q1"])
        tables = "".join(
            f"{name}: Version = example\nDim 1 2 3 4 5\nYour CPEs 5 5 5 5 5\n"
            for name in ("Rotate", "Smooth")
        )
        output = io.StringIO()
        with (
            patch.object(runner, "output", side_effect=["", tables + "bestscores:0.9:0.6:\n"]),
            contextlib.redirect_stdout(output),
        ):
            self.assertEqual(checks.perflab(runner), {"q1": [True, True]})
        self.assertIn("0.9 倍", output.getvalue())
        self.assertIn("0.6 倍", output.getvalue())

    def test_safe_extract(self):
        for path in ("/unexpected", "../escape", "ok/../../escape"):
            with self.assertRaises(ValueError):
                setup_csapp.unpack(archive(path), self.root)
        for special in (tarfile.SYMTYPE, tarfile.LNKTYPE, tarfile.FIFOTYPE):
            with self.assertRaises(ValueError):
                setup_csapp.unpack(archive("bad", b"", special), self.root)
        setup_csapp.unpack(archive("datalab-handout/bits.c"), self.root, "datalab-handout")
        self.assertEqual((self.root / "bits.c").stat().st_mode & 0o7777, 0o755)

    def test_pinned_cache_does_not_overwrite(self):
        data = archive("datalab-handout/bits.c")
        spec = dict(CATALOG["csapp-datalab"], sha256=hashlib.sha256(data).hexdigest())
        with (
            patch.dict("os.environ", XDG_CACHE_HOME=str(self.root / "cache")),
            patch("urllib.request.urlopen", return_value=io.BytesIO(data)) as download,
            contextlib.redirect_stdout(io.StringIO()),
        ):
            setup_csapp.setup(spec, self.root)
            target = self.root / "bits.c"
            target.write_text("in progress")
            setup_csapp.setup(spec, self.root)
            self.assertEqual(target.read_text(), "in progress")
            download.assert_called_once()
            (cached,) = (self.root / "cache").rglob("*.tar")
            cached.write_bytes(b"incomplete")
            with self.assertRaisesRegex(ValueError, "原包损坏"):
                setup_csapp.handout(spec)
            target.unlink()
            target.symlink_to(self.root / "outside")
            cached.write_bytes(data)
            with self.assertRaisesRegex(ValueError, "符号链接"):
                setup_csapp.setup(spec, self.root)
            self.assertFalse((self.root / "outside").exists())

    def test_phase_prefix_and_invalid_output(self):
        start = "Welcome to my\n"
        first = start + "Phase 1 defused.\nThat's number 2."
        self.assertEqual(checks.bomb_results(8, first), [True, True] + [False] * 4)
        self.assertEqual(checks.bomb_results(8, start), [False] * 6)
        tail = "Halfway there!\nSo you got that one.\nGood work!"
        self.assertTrue(all(checks.bomb_results(0, first + tail)))
        for code, text in [(0, first), (8, start + tail), (139, start), (8, "")]:
            with self.assertRaises(Incomplete):
                checks.bomb_results(code, text)

    def test_proxy_reports_and_shell_trace(self):
        report = (
            " Success: Files are identical.\n" * 4 + " Failure: Files differ.\n"
            "basicScore: 32/40\nconcurrencyScore: 15/15\ncacheScore: 0/15\ntotalScore: 47/70\n"
        )
        self.assertEqual(
            checks.proxy_results(report), {"q1": [True] * 4 + [False], "q2": [True], "q3": [False]}
        )
        for malformed in ("", report.replace("47", "48"), report.split("cacheScore")[0]):
            with self.assertRaises(Incomplete):
                checks.proxy_results(malformed)
        ps = (
            "# trace12\nJob [1] (312) stopped\n  PID TTY STAT TIME COMMAND\n"
            "  4 pts/1 S+ 0:00 ./tsh -p\n  5 pts/1 T 0:00 ./mysplit 4\n"
        )
        self.assertEqual(checks.normalize_trace(ps), ["Job [1] (PID) stopped", "T ./mysplit 4"])
        self.assertNotEqual(checks.normalize_trace(ps.replace(" T ", " S ")), checks.normalize_trace(ps))

    def test_y86_variant_distinguishes_copy_from_sum(self):
        asm = "src: .quad 0xa\n.quad 176\n.quad 0xC00\n# .quad 0xC00\n"
        variant = checks.variant_source(asm)
        self.assertEqual(variant, "src: .quad 0x11\n.quad 0x13\n.quad 0x17\n# .quad 0xC00\n")
        self.assertIsNone(checks.variant_source(".quad 10"))
        numbers = checks.VARIANT
        xor = numbers[0] ^ numbers[1] ^ numbers[2]
        self.assertNotEqual(xor, sum(numbers))
        listing = "0x018:   | dest:"
        result = f"Status 'HLT'\n%rax: 0x0 {xor:#x}\n"
        self.assertFalse(checks.asm_passed("sum", listing, result, numbers))
        self.assertFalse(checks.asm_passed("copy", listing, result, numbers))
        result += "".join(f"{24 + 8 * i:#x}: 0x0 {v:#x}\n" for i, v in enumerate(numbers))
        self.assertTrue(checks.asm_passed("copy", listing, result, numbers))

    @unittest.skipUnless(shutil.which("gcc"), "requires GCC")
    def test_starter_is_not_accepted_for_reject_only_cases(self):
        shutil.copyfile(TOOLS / "cases/bounds-starter.c", self.root / "bounds.c")
        runner = Runner(CATALOG["csapp-bounds"], self.root, ["q1"])
        self.assertEqual(checks.bounds(runner), {"q1": [False] * 8})

    def test_incomplete_transpose_is_not_a_score(self):
        runner = Runner(CATALOG["csapp-cachelab"], self.root, ["q2"])
        with (
            patch.object(runner, "need"),
            patch.object(runner, "output", return_value="TEST_TRANS_RESULTS=0:0"),
            self.assertRaises(Incomplete),
        ):
            checks.cachelab(runner)

    def test_missing_tools_and_unknown_functions_stop_grading(self):
        runner = Runner(CATALOG["csapp-datalab"], self.root, ["q1"])
        with self.assertRaises(Incomplete):
            runner.need("no-such-tool-11111")
        with (
            patch.object(runner, "output", return_value="0 1 1 mystery\nTotal points: 0/1"),
            self.assertRaises(Incomplete),
            contextlib.redirect_stdout(io.StringIO()),
        ):
            checks.datalab(runner)
