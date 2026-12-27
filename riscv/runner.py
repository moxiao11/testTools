"""Run the public tools on a private temporary copy. A broken run has no score."""

import contextlib
import os
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

from workspace import verified


class Incomplete(ValueError):
    """A complete test report could not be obtained."""


def environment():
    env = os.environ.copy()
    for key in (
        "MAKEFLAGS",
        "MFLAGS",
        "MAKEFILES",
        "BASH_ENV",
        "CDPATH",
        "ENV",
        "GNUMAKEFLAGS",
        "PYTHONHOME",
        "PYTHONPATH",
        "JAVA_TOOL_OPTIONS",
        "JDK_JAVA_OPTIONS",
        "_JAVA_OPTIONS",
    ):
        env.pop(key, None)
    env.update(
        LC_ALL="C",
        LANG="C",
        TERM="dumb",
        NO_COLOR="1",
        PYTHONUNBUFFERED="1",
        PYTHONDONTWRITEBYTECODE="1",
    )
    env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + env["PATH"]
    tools = Path.home() / ".local/share/mograde"
    rv = tools / "xv6-toolchain/usr"
    vg = tools / "csapp-toolchain/usr"
    if (rv / "bin/qemu-system-riscv64").exists() and not shutil.which(
        "qemu-system-riscv64", path=env["PATH"]
    ):
        env["PATH"] += os.pathsep + str(rv / "bin")
        env["LD_LIBRARY_PATH"] = os.pathsep.join(
            filter(None, (env.get("LD_LIBRARY_PATH"), str(rv / "lib/x86_64-linux-gnu")))
        )
    if (vg / "bin/valgrind").exists() and not shutil.which("valgrind", path=env["PATH"]):
        env["PATH"] += os.pathsep + str(vg / "bin")
        env["VALGRIND_LIB"] = str(vg / "libexec/valgrind")
    if (tools / "jdk-25/bin/java").exists() and not shutil.which("java", path=env["PATH"]):
        env["PATH"] += os.pathsep + str(tools / "jdk-25/bin")
    return env


def ignore(directory, names):
    skip = {
        ".git",
        ".idea",
        ".venv",
        "__pycache__",
        ".pytest_cache",
        "node_modules",
        "core",
        "fs.img",
        "packets.pcap",
        "mograde.json",
        "mograde.py",
        "runner.py",
        "workspace.py",
        "checks.py",
        "xv6_grade.py",
    }
    ignored = []
    for name in names:
        path = Path(directory) / name
        mode = path.lstat().st_mode
        if name in skip or name.startswith("xv6.out") or not (stat.S_ISDIR(mode) or stat.S_ISREG(mode)):
            ignored.append(name)
    return ignored


class Runner:
    def __init__(self, spec, path, selected, verbose=False):
        self.spec = spec
        self.folder = spec["id"].split("-", 1)[1]
        self.root = path
        self.selected = {q: spec["course"][q] for q in selected}
        self.verbose = verbose
        self.env = environment()

    def need(self, *programs):
        missing = [p for p in programs if not shutil.which(p, path=self.env["PATH"])]
        if missing:
            raise Incomplete("缺少 " + "、".join(missing) + "，请按课程前言准备工具。")

    def run(self, *cmd, cwd=None, timeout=120, required=False):
        """Capture all reports locally and reap only the processes launched here."""
        directory = cwd or self.root
        with tempfile.TemporaryFile() as output:
            p = subprocess.Popen(
                cmd,
                cwd=directory,
                env=self.env,
                stdin=subprocess.DEVNULL,
                stdout=output,
                stderr=subprocess.STDOUT,
                start_new_session=True,
            )
            try:
                p.wait(timeout=timeout)
            except subprocess.TimeoutExpired:
                raise Incomplete(f"{cmd[0]} 运行超过 {timeout} 秒，请检查死循环或阻塞。") from None
            finally:
                with contextlib.suppress(ProcessLookupError):
                    os.killpg(p.pid, signal.SIGKILL)
                p.wait()
            if output.tell() > 8 * 1024 * 1024:
                raise Incomplete("命令输出超过 8 MiB。")
            output.seek(0)
            text = output.read().decode(errors="replace").replace("\r", "")
        if self.verbose:
            print("$", *cmd, flush=True)
            print(text.rstrip())
        if required and p.returncode:
            raise Incomplete(f"{cmd[0]} 运行失败。\n{text[-420:].strip()}")
        return p.returncode, text


@contextlib.contextmanager
def stage(spec, root, selected, verbose=False):
    is_mit = spec["id"].startswith("6s081-")
    src = root / "xv6" if is_mit else root
    if not src.is_dir() or src.is_symlink():
        raise Incomplete("实验目录未准备好，请先运行 python3 mograde.py setup。")
    with tempfile.TemporaryDirectory(prefix="mograde-") as tmp:
        work = Path(tmp) / ("xv6" if is_mit else root.name)
        shutil.copytree(src, work, ignore=ignore)
        for key in ("venus", "logisim-evolution"):
            pin = spec.get("files", {}).get(key)
            if not pin:
                continue
            if spec["id"].startswith("cs61c-lab"):
                jar = root.parent / "tools" / pin["file"]
                target = work.parent / "tools" / pin["file"]
                if jar.is_file() and not jar.is_symlink() and not jar.parent.is_symlink():
                    target.parent.mkdir(exist_ok=True)
                    shutil.copyfile(jar, target)
            else:
                target = work / "tools" / pin["file"]
            if not target.is_file() or not verified(target.read_bytes(), pin):
                raise Incomplete(f"{pin['file']} 缺失或版本不符，请先运行 python3 mograde.py setup。")
        yield Runner(spec, work, selected, verbose)


def grade(spec, root, selected, verbose=False):
    if spec["id"].startswith("6s081-"):
        from xv6_grade import evaluate
    elif spec["id"].startswith("cs61c-hw"):
        from practice import evaluate
    else:
        from checks import evaluate
    with stage(spec, root, selected, verbose) as runner:
        report = evaluate(runner)
        if set(report) != set(selected) or any(
            len(report[q]) != len(g["tests"]) or any(type(v) is not bool for v in report[q])
            for q, g in runner.selected.items()
        ):
            raise Incomplete("测评报告的题号或检查点数量不符，未保存。")
        return report
