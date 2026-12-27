"""Run a clean self-test in a temporary copy, never in the student's working tree."""

import os
import platform
import shutil
import signal
import subprocess
import tempfile
from pathlib import Path

from setup_csapp import prepare


class Incomplete(ValueError):
    """No reliable report. In particular, never submit a synthetic zero on setup errors."""


def environment():
    env = {k: v for k, v in os.environ.items() if not k.lower().endswith("_proxy")}
    env.update(LC_ALL="C", LANG="C")
    for name in ("MAKEFLAGS", "MFLAGS", "MAKEFILES", "BASH_ENV", "ENV", "CDPATH"):
        env.pop(name, None)
    local = Path.home() / ".local/share/mograde/csapp-toolchain"
    if (local / "bin/gcc").is_file():
        libs = str(local / "usr/lib/x86_64-linux-gnu")
        env.update(
            PATH=f"{local}/bin:{local}/usr/bin:{env['PATH']}",
            BISON_PKGDATADIR=str(local / "usr/share/bison"),
            LIBRARY_PATH=libs,
            LD_LIBRARY_PATH=libs,
            VALGRIND_LIB=str(local / "usr/libexec/valgrind"),
        )
    return env


class Runner:
    def __init__(self, spec, path, selected, verbose=False):
        self.spec, self.root = spec, path
        self.questions = {k: spec["course"][k] for k in selected}
        self.env = environment()
        self.verbose = verbose

    def need(self, *names):
        missing = [name for name in names if not shutil.which(name, path=self.env["PATH"])]
        if missing:
            raise Incomplete("缺少工具 " + "、".join(missing) + "，请按前言准备 Linux 环境。")

    def run(self, *args, cwd=".", timeout=45, strict=True, stdin=b""):
        command = list(map(str, args))
        if self.verbose:
            print("+", " ".join(command), flush=True)
        # No inherited terminal input. A stuck student process must not hold the CLI open.
        with tempfile.TemporaryFile() as output:
            proc = subprocess.Popen(
                command,
                cwd=self.root / cwd,
                env=self.env,
                stdin=subprocess.PIPE,
                stdout=output,
                stderr=subprocess.STDOUT,
                start_new_session=True,
            )
            try:
                proc.communicate(input=stdin, timeout=timeout)
            except (subprocess.TimeoutExpired, KeyboardInterrupt) as exc:
                try:
                    os.killpg(proc.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                proc.wait()
                if isinstance(exc, KeyboardInterrupt):
                    raise
                raise TimeoutError(f"{command[0]} 超时（{timeout} 秒），请检查死循环或阻塞。") from None
            size = output.tell()
            if size > 4 * 1024 * 1024:
                raise Incomplete(f"{command[0]} 输出超过 4 MiB，已停止解析。")
            output.seek(0)
            text = output.read().decode("utf-8", errors="replace").replace("\r", "")
        if self.verbose:
            print(text.rstrip())
        if strict and proc.returncode:
            hint = ""
            if "bits/libc-header-start.h" in text or "cannot find -lgcc" in text:
                hint = "请先安装 gcc-multilib。"
            if "unshare failed" in text:
                hint = "需要支持用户、进程和网络命名空间的 Linux 环境。"
            raise Incomplete(f"{command[0]} 退出码 {proc.returncode}。{hint}\n{text[-1500:].strip()}")
        return proc.returncode, text

    def output(self, *args, **kwargs):
        return self.run(*args, **kwargs)[1]

    def isolate(self, command, **kwargs):
        # Only for trusted command strings composed here, never source or filenames from a user.
        return self.run(
            "unshare",
            "--user",
            "--map-root-user",
            "--net",
            "--pid",
            "--fork",
            "--mount-proc",
            "--kill-child",
            "sh",
            "-ec",
            "ip link set lo up; " + command + "; exit 0",
            **kwargs,
        )

    def install(self, source):
        files = {file for q in self.questions.values() for file in q["selectors"]}
        if self.spec["folder"] == "proxylab":
            files.update(p.name for p in source.iterdir() if p.suffix in (".c", ".h"))
            files.add("Makefile")
        for file in sorted(files):
            src = source / file
            if not src.is_file():
                if file.endswith(".ys") and file.startswith("sim/misc/"):
                    continue
                raise Incomplete(f"找不到 {file}，请确认已运行 python3 mograde.py setup。")
            shutil.copyfile(src, self.root / file)


def grade(spec, source, selected, verbose=False):
    if platform.system() != "Linux" or platform.machine() != "x86_64":
        raise Incomplete("原包工具需要 x86-64 Linux，请在 Linux 或 WSL 2 下运行。")
    import resource

    import checks

    resource.setrlimit(resource.RLIMIT_CORE, (0, resource.getrlimit(resource.RLIMIT_CORE)[1]))
    with tempfile.TemporaryDirectory(prefix="mograde-csapp-") as temp:
        dest = Path(temp)
        prepare(spec, dest)
        runner = Runner(spec, dest, selected, verbose)
        if spec["folder"] == "perflab" and "q2" in selected:
            (dest / "baseline").mkdir()
            prepare(spec, dest / "baseline")
        runner.install(source)
        fn = getattr(checks, spec["folder"])
        report = fn(runner)
        results = {}
        for key, q in runner.questions.items():
            values = report.get(key, [])
            if len(values) != len(q["tests"]) or not all(type(x) is bool for x in values):
                raise Incomplete(f"{key} 的报告不完整，请加 --verbose 检查原始输出。")
            results[key] = values
        return results
