"""Offline regression tests for the two RISC-V course packages."""

import contextlib
import hashlib
import importlib.util
import io
import json
import os
import shutil
import struct
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

TOOLS = Path(__file__).resolve().parents[1] / "riscv"
CATALOG = json.loads((TOOLS / "catalog.json").read_text())
# The CS:APP packages also ship a checks.py and runner.py. Keep module paths isolated.
with patch.dict(sys.modules), patch.object(sys, "path", [str(TOOLS), *sys.path]):
    for module in ("checks", "workspace", "runner", "reference", "practice", "xv6_grade"):
        sys.modules.pop(module, None)
    import checks
    import practice
    import reference
    import workspace
    import xv6_grade
    from runner import Incomplete, Runner, stage


def fixture(name, content=b"original", kind=tarfile.REGTYPE):
    data = io.BytesIO()
    with tarfile.open(fileobj=data, mode="w:gz") as tar:
        info = tarfile.TarInfo(name)
        info.mode = 0o7777
        info.type = kind
        info.size = len(content)
        tar.addfile(info, io.BytesIO(content))
    return data.getvalue()


def spec(uid):
    return {"id": uid, **CATALOG[uid]}


class ClientTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def test_setup_keeps_existing_files_and_checks_pin_before_writing(self):
        data = fixture("grade-lab-util")
        name = "util.tar.gz"
        item = spec("6s081-util")
        item["files"] = {"starter": {"file": name, "sha256": hashlib.sha256(data).hexdigest()}}
        (self.root / name).write_bytes(b"broken")
        with self.assertRaises(ValueError):
            workspace.setup(item, self.root)
        self.assertFalse((self.root / "xv6").exists())
        (self.root / name).write_bytes(data)
        with contextlib.redirect_stdout(io.StringIO()):
            workspace.setup(item, self.root)
            file = self.root / "xv6/grade-lab-util"
            self.assertEqual(file.read_bytes(), b"original")
            self.assertEqual(file.stat().st_mode & 0o7777, 0o755)
            file.write_bytes(b"mine")
            workspace.setup(item, self.root)
            self.assertEqual(file.read_bytes(), b"mine")
            workspace.setup(spec("cs61c-hw02"), self.root)
            answers = self.root / "answers.txt"
            self.assertEqual(answers.read_bytes(), b"?\n" * 5)
            answers.write_text("1\n" * 5)
            workspace.setup(spec("cs61c-hw02"), self.root)
            self.assertEqual(answers.read_text(), "1\n" * 5)

    def test_source_boundaries_and_links(self):
        self.assertEqual(
            list(workspace.members(fixture("repo/lab03/a.s"), "lab03", True)),
            [(Path("a.s"), b"original", True)],
        )
        self.assertEqual(list(workspace.members(fixture("repo/lab031/a.s"), "lab03", True)), [])
        for path in ("/root", "../source", "repo/../escape", ".git/config", r"root\file"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                list(workspace.members(fixture(path)))
        for kind in (tarfile.SYMTYPE, tarfile.LNKTYPE, tarfile.FIFOTYPE):
            with self.assertRaises(ValueError):
                list(workspace.members(fixture("xv6", kind=kind)))
        (self.root / "dir").symlink_to(self.root, target_is_directory=True)
        with self.assertRaises(ValueError):
            workspace.add(self.root, Path("dir/pass"), b"data")
        self.assertFalse((self.root / "pass").exists())

    def test_temp_copy_does_not_modify_sources_or_follow_symlinks(self):
        file = self.root / "code.py"
        file.write_text("original")
        (self.root / "alias").symlink_to(file)
        with stage(spec("cs61c-lab00"), self.root, ["q1"]) as runner:
            self.assertFalse((runner.root / "alias").exists())
            (runner.root / "code.py").write_text("changed")
        self.assertFalse(runner.root.exists())
        self.assertEqual(file.read_text(), "original")

    def test_fifty_practice_answers_and_fraction_parsing(self):
        values = [
            "0b11011010 0xff9a 52 0xcb -2048",
            "0x101c 16 2 6 12",
            "252 152 1 129 0x500000",
            "-7 24 0x10000002 -268435454 0x244",
            "148 22 1 400 2500",
            "12 5 0 0x4014 630",
            "24 0 1 2 27/20",
            "6 7 19 5 4",
            "8 7 2.5 5 5",
            "12 0x12345 0x37abc 4194304 128",
        ]
        answers = self.root / "answers.txt"
        for n, row in enumerate(values, 1):
            runner = SimpleNamespace(root=self.root, folder=f"hw{n:02d}")
            answers.write_text("\n".join(row.split()) + "\n")
            self.assertEqual(practice.evaluate(runner), {"q1": [True] * 5}, runner.folder)
        answers.write_text("12\n0\n?\n4194304\n128\n")
        self.assertEqual(practice.evaluate(runner), {"q1": [True, False, False, True, True]})
        for v in ["\n", "?\n?\n?\n?\n1/0\n", "1+2\n?\n?\n?\n?\n"]:
            answers.write_text(v)
            with self.assertRaises(ValueError):
                practice.evaluate(runner)

    def test_practice_cli_exit_codes_and_course_isolation(self):
        for name in ("mograde", "workspace", "runner", "practice"):
            shutil.copy(TOOLS / (name + ".py"), self.root)
        (self.root / "mograde.json").write_text(json.dumps(spec("cs61c-hw05")))

        def run(*args):
            return subprocess.run(
                [sys.executable, "-B", "mograde.py", *args],
                cwd=self.root,
                capture_output=True,
                text=True,
                check=False,
                env={**os.environ, "HOME": str(self.root)},
                timeout=10,
            )

        self.assertEqual(run("setup").returncode, 0)
        self.assertEqual(run("test").returncode, 1)
        (self.root / "answers.txt").write_text("148\n22\n1\n400\n2500\n")
        result = run("test", "1", "--verbose")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("5/5", result.stdout)
        self.assertEqual(run("test", "2").returncode, 2)
        self.assertEqual(run("submit").returncode, 2)
        key = self.root / ".config/mograde/cs61c"
        key.parent.mkdir(parents=True)
        key.write_text("mo_" + "a" * 64)
        key.chmod(0o600)
        bad = run("status")
        self.assertEqual(bad.returncode, 2)
        self.assertIn("请使用 CS 61C 密钥", bad.stderr)
        self.assertNotIn(key.read_text(), bad.stderr + bad.stdout)

    def test_mit_reports_reconcile_original_points(self):
        for uid, row in CATALOG.items():
            if not uid.startswith("6s081-"):
                continue
            runner = Runner(spec(uid), self.root, list(row["course"]))
            cases = [
                (test[4:], value)
                for group in runner.selected.values()
                for test, value in zip(group["tests"], group["points"])
            ]
            maximum = sum(p for _, p in cases)
            report = (
                "\n".join(name + ": OK (1.0s)" for name, _ in cases) + f"\nScore: {maximum}/{maximum}\n"
            )
            with contextlib.redirect_stdout(io.StringIO()):
                result = xv6_grade.parse(runner, report, 0)
            self.assertTrue(all(all(flags) for flags in result.values()))
            for wrong in [
                report.replace(": OK", ": FAIL", 1),
                report.split("\n", 1)[1],
                report + report,
                report + "Traceback (most recent call last)",
                report.split("Score:")[0],
            ]:
                with self.assertRaises(Incomplete):
                    xv6_grade.parse(runner, wrong, 0)

    def test_mit_selection_excludes_parent_and_other_credit(self):
        runner = Runner(spec("6s081-util"), self.root, ["q2"])
        report = "== Test pingpong == pingpong: FAIL (4.2s)\ntime: OK\n"
        self.assertEqual(xv6_grade.parse(runner, report, 2), {"q2": [False]})
        with self.assertRaises(Incomplete):
            xv6_grade.parse(runner, "Failed to connect to QEMU\n" + report, 2)

    def test_berkeley_output_must_be_complete(self):
        files = ["tests/first.circ", "tests/second.circ"]
        out = "FAIL: tests/second.circ Did not match expected output\nPASS: tests/first.circ\nPassed 1/2 tests"
        self.assertEqual(checks.circuits(out, files), [True, False])
        for wrong in [
            out.replace("1/2", "2/2"),
            out.split("\n", 1)[1],
            out.replace("Did not match expected output", "timeout"),
        ]:
            with self.assertRaises(Incomplete):
                checks.circuits(wrong, files)
        ids = ["TestLoss.test_one", "TestLoss.test_two"]
        report = "test_two (__main__.TestLoss.test_two) ... FAIL\ntest_one (__main__.TestLoss.test_one) ... ok\nRan 2 tests in 0.1s"
        self.assertEqual(checks.unit_flags(report, ids), [True, False])
        with self.assertRaises(Incomplete):
            checks.unit_flags(report.replace("FAIL", "ERROR"), ids)
        with self.assertRaises(Incomplete):
            checks.unit_flags(report.replace("Ran 2", "Ran 3"), ids)

    def test_c_and_assembly_positive_and_negative_signals(self):
        self.assertTrue(
            checks.memory(
                SimpleNamespace(
                    need=lambda *_: None,
                    run=lambda *_: (0, "in use at exit: 0 bytes in 0 blocks\nERROR SUMMARY: 0 errors"),
                ),
                "program",
            )[0]
        )
        with self.assertRaises(Incomplete):
            checks.memory(SimpleNamespace(need=lambda *_: None, run=lambda *_: (0, "")), "program")
        good = "0 0 0\n" + "\n".join(f"{i} = {i}" for i in range(10)) + "\nTest complete."
        self.assertTrue(checks.vector(good))
        self.assertFalse(checks.vector(good.replace("1 = 1", "1 = 2")))
        with patch.object(
            checks,
            "venus",
            side_effect=[
                (0, "Tests passed.\nFound 0 warnings!"),
                (0, "1024\nExited with error code 0"),
                (0, "1024\nExited with error code 1"),
            ],
        ):
            self.assertEqual(checks.lab04(None), {"q1": [True, True, False]})
        for text, ok in [
            ("Exited with error code 0", True),
            ("", False),
            ("Invalid write", False),
            ("Exited with error code 0\n[memcheck] In use at exit: 40 bytes in 1 blocks", False),
        ]:
            with patch.object(checks, "venus", return_value=(0, text)):
                self.assertEqual(checks.lab03(SimpleNamespace(selected={"q1"})), {"q1": [ok]})

    @unittest.skipUnless(importlib.util.find_spec("numpy"), "Lab 08 needs NumPy")
    def test_lab08_reference_is_convolution_with_32_bit_overflow(self):
        a, b, dest = [self.root / x for x in ["a.bin", "b.bin", "ref.bin"]]
        a.write_bytes(struct.pack("<II6i", 2, 3, 1, -2, 3, 4, 5, 6))
        b.write_bytes(struct.pack("<II4i", 2, 2, 1, 2, 3, 4))
        reference.reference(a, b, dest)
        self.assertEqual(struct.unpack("<II2i", dest.read_bytes()), (1, 2, 11, 17))
        a.write_bytes(struct.pack("<IIi", 1, 1, 2**31 - 1))
        b.write_bytes(struct.pack("<IIi", 1, 1, 2))
        reference.reference(a, b, dest)
        self.assertEqual(struct.unpack("<IIi", dest.read_bytes()), (1, 1, -2))


if __name__ == "__main__":
    unittest.main()
