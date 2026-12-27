"""Use MIT's make grade, including its dependencies, test names and point values."""

import re
import shlex
import shutil
import socket
import subprocess

from runner import Incomplete, stage


def prepare(r):
    r.need("make", "gcc", "perl", "qemu-system-riscv64", "python3")
    tool = next(
        (
            prefix
            for prefix in ("riscv64-unknown-elf-", "riscv64-linux-gnu-", "riscv64-unknown-linux-gnu-")
            if shutil.which(prefix + "gcc", path=r.env["PATH"])
        ),
        None,
    )
    if not tool:
        raise Incomplete("请安装 RISC-V GCC 和 binutils，见前言。")
    r.need(*(tool + x for x in ("objdump", "objcopy", "ld", "addr2line")))
    make = r.root / "Makefile"
    script = r.root / ("grade-lab-" + r.folder)
    if not make.exists() or not script.is_file() or not (r.root / "gradelib.py").exists():
        raise Incomplete("找不到原课脚本，请先运行 python3 mograde.py setup。")
    # ZIP extractors sometimes drop execute permissions. Only touch the staging copy.
    script.chmod(0o755)
    text = make.read_text()
    text = text.replace("UPSTREAM :=", "UPSTREAM =")
    text = text.replace("tcp::$(GDBPORT)", "tcp:127.0.0.1:$(GDBPORT)")
    text = text.replace("hostfwd=udp::", "hostfwd=udp:127.0.0.1:")
    # The kernel loads directly. Do not require the optional iPXE network boot ROM.
    text = text.replace("-device e1000,netdev=", "-device e1000,romfile=,netdev=")
    _, version = r.run(tool + "gcc", "-dumpversion", required=True)
    if int(version.strip().split(".")[0]) >= 12:
        text += "\nuser/sh.o: CFLAGS += -Wno-error=infinite-recursion\n"
    make.write_text(text)
    args = ["make", "TOOLPREFIX=" + tool, "GDBPORT=" + free_port(socket.SOCK_STREAM)]
    if r.folder == "net":
        receive = free_port(socket.SOCK_DGRAM)
        forward = free_port(socket.SOCK_DGRAM)
        while forward == receive:
            forward = free_port(socket.SOCK_DGRAM)
        args += ["SERVERPORT=" + receive, "FWDPORT=" + forward]
    return args


def free_port(kind):
    with socket.socket(type=kind) as s:
        s.bind(("127.0.0.1", 0))
        return str(s.getsockname()[1])


def assembly(spec, root):
    """Expose the listing required by the first traps exercise, without leaving build products."""
    with stage(spec, root, []) as r:
        args = prepare(r)
        r.run(*args, "user/_call", required=True)
        print((r.root / "user/call.asm").read_text(), end="")
        return 0


def qemu(spec, root):
    with stage(spec, root, []) as r:
        args = prepare(r)
        print("进入 xv6 后按 Ctrl+A，再按 X 退出。临时磁盘不写回。", flush=True)
        return subprocess.call([*args, "qemu"], cwd=r.root, env=r.env)


def parse(r, output, rc):
    if "Traceback (most recent call last)" in output or "Failed to connect to QEMU" in output:
        raise Incomplete("原课脚本未完成，请检查 QEMU 和编译器。\n" + output[-460:].strip())
    checks = {}
    earned = possible = 0
    for q, group in r.selected.items():
        flags = []
        for test, points in zip(group["tests"], group["points"]):
            title = test.removeprefix("mit:")
            matches = re.findall(
                r"(?:^|== )[ \t]*" + re.escape(title) + r": (OK|FAIL)\b", output, re.MULTILINE
            )
            if len(matches) != 1:
                raise Incomplete(
                    f"原课报告中未能唯一识别 {title}。请加 --verbose 核对。\n" + output[-430:].strip()
                )
            flags.append(matches[0] == "OK")
            possible += points
            earned += points if flags[-1] else 0
        checks[q] = flags
    if len(r.selected) == len(r.spec["course"]):
        scores = re.findall(r"^Score: (\d+)/(\d+)\s*$", output, re.MULTILINE)
        if scores != [(str(earned), str(possible))] or (rc == 0) != (earned == possible):
            raise Incomplete("检查点与原课总分不符，报告未保存。")
        print(f"原课 make grade 得分 {earned}/{possible}。")
    elif rc not in (0, 2):
        raise Incomplete("原课测评意外中断。")
    return checks


def evaluate(r):
    args = prepare(r)
    if len(r.selected) != len(r.spec["course"]):
        filters = [t.removeprefix("mit:") for g in r.selected.values() for t in g["tests"]]
        args += ["GRADEFLAGS=" + shlex.join(filters)]
    rc, output = r.run(*args, "grade", timeout=720)
    return parse(r, output, rc)
