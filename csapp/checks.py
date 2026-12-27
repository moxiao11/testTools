"""Adapters for CS:APP3e self-study graders. Counts are checkpoints, not CMU points."""

import difflib
import filecmp
import re
import statistics
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from runner import Incomplete

CASES = Path(__file__).resolve().parent / "cases"


def require(condition, message):
    if not condition:
        raise Incomplete(message + "。加 --verbose 查看原始输出。")


def datalab(r):
    diagnostics = r.output("./dlc", "-Z", "-o", "graded.c", "bits.c")
    if diagnostics and not r.verbose:
        print(diagnostics.strip()[:1000])
    r.output(
        "gcc", "-m32", "-fwrapv", "-O1", "-o", "btest", "graded.c", "btest.c", "decl.c", "tests.c", "-lm"
    )
    text = r.output("./btest", "-g", timeout=100)
    rows = re.findall(r"^\s*(\d+)\s+(\d+)\s+(\d+)\s+(\w+)$", text, re.MULTILINE)
    expected = [test[4:] for q in r.spec["course"].values() for test in q["tests"]]
    require([row[3] for row in rows] == expected and "Total points:" in text, "btest 报告缺项")
    by_name = {name: a == b and int(b) > 0 and int(errors) == 0 for a, b, errors, name in rows}
    return {k: [by_name[test[4:]] for test in q["tests"]] for k, q in r.questions.items()}


def bomb_results(code, text):
    markers = [
        "Phase 1 defused.",
        "That's number 2.",
        "Halfway there!",
        "So you got that one.",
        "Good work!",
    ]
    flags = [marker in text for marker in markers]
    require(
        code in (0, 8)
        and "Welcome to my" in text
        and flags == sorted(flags, reverse=True)
        and (code != 0 or all(flags)),
        "未得到完整的离线 Bomb Lab 结果",
    )
    return flags + [code == 0]


def bomblab(r):
    code, text = r.run("./bomb", stdin=(r.root / "answers.txt").read_bytes(), strict=False)
    return {"q1": bomb_results(code, text)}


def c_cases(r, qid, case, *args):
    r.output("gcc", "-std=gnu11", "-Wall", "-O1", "-I.", *args, CASES / case, "-o", "check-case")
    values = []
    for i in range(1, len(r.questions[qid]["tests"]) + 1):
        try:
            code, text = r.run("./check-case", i, strict=False, timeout=5)
            values.append(code == 0 and text.strip().endswith("OK"))
        except TimeoutError:
            values.append(False)
            print(f"用例 {i} 超时。")
    return values


def bounds(r):
    return {"q1": c_cases(r, "q1", "bounds.c", "bounds.c")}


def malloclab(r):
    results = {}
    if "q1" in r.questions:
        r.output("make", "-B", "mdriver")
        results["q1"] = []
        for name in ["short1-bal.rep", "short2-bal.rep"]:
            text = r.output("./mdriver", "-a", "-g", "-f", name)
            report = re.search(r"^correct:(0|1)$", text, re.MULTILINE)
            require(report, "mdriver 没有返回正确性结果")
            results["q1"].append(report[1] == "1")
    if "q2" in r.questions:
        results["q2"] = c_cases(r, "q2", "malloc.c", "-m32", "mm.c", "memlib.c")
    return results


def cachelab(r):
    results = {}
    if "q1" in r.questions:
        r.output("make", "-B", "csim")
        text = r.output("./test-csim")
        rows = re.findall(r"^\s*\d+ \([\d,]+\)\s+((?:\d+[ \t]+){6})traces/", text, re.MULTILINE)
        require(len(rows) == 8 and "TEST_CSIM_RESULTS=" in text, "test-csim 报告不完整")
        results["q1"] = [row.split()[:3] == row.split()[3:] for row in rows]
    if "q2" in r.questions:
        r.need("valgrind")
        r.output("make", "-B", "test-trans", "tracegen")
        values = []
        for m, n, limit in [(32, 32, 300), (64, 64, 1300), (61, 67, 2000)]:
            text = r.output("./test-trans", "-M", m, "-N", n)
            report = re.search(r"^TEST_TRANS_RESULTS=([01]):(\d+)$", text, re.MULTILINE)
            require(
                report and "valgrind: " not in text and "Summary for official submission" in text,
                f"{m}×{n} 未得到有效报告，请检查 Valgrind 和 libc6-dbg",
            )
            correct = report[1] == "1"
            misses = int(report[2])
            values.extend([correct, correct and misses <= limit])
            if correct:
                print(f"{m}×{n} 缺失 {misses} 次，满分线 {limit} 次。")
        results["q2"] = values
    return results


def performance_run(r, cwd):
    text = r.output("./driver", "-t", "-g", cwd=cwd, timeout=90)
    row = re.search(r"^bestscores:([\d.]+):([\d.]+):", text, re.MULTILINE)
    require(row, "driver 没有输出性能结果")
    speeds = []
    for title, score in zip(("Rotate", "Smooth"), row.groups()):
        match = re.search(
            r"^" + title + r": Version.*?\nDim[^\n]*\nYour CPEs[ \t]+([0-9. \t]+)$", text, re.MULTILINE
        )
        if float(score) == 0 and match is None:
            speeds.append(None)
        else:
            require(match and len(match[1].split()) == 5, title + " 缺少测量数据")
            values = [float(x) for x in match[1].split()]
            require(min(values) > 0, title + " 的计时无效")
            speeds.append(statistics.geometric_mean(values))
    return speeds


def perflab(r):
    r.output("make", "-B", "driver")
    first = performance_run(r, ".")
    results = {"q1": [x is not None for x in first]}
    if "q2" in r.questions:
        r.output("make", "-B", "driver", cwd="baseline")
        unchanged = filecmp.cmp(r.root / "driver", r.root / "baseline/driver", shallow=False)
        if unchanged or not any(results["q1"]):
            print("当前程序与起始程序相同或尚未通过正确性检查。")
            results["q2"] = [False, False]
        else:
            ratios = [[], []]
            for i in range(3):
                baseline = performance_run(r, "baseline")
                current = performance_run(r, ".") if i else first
                for j, (base, value) in enumerate(zip(baseline, current)):
                    require(base, "起始程序未通过正确性检查")
                    ratios[j].append(base / value if value else 0)
            results["q2"] = []
            for name, runs in zip(("rotate", "smooth"), ratios):
                speed = statistics.median(runs)
                print(f"{name} 相对本机起始实现 {speed:.3f} 倍。")
                results["q2"].append(min(runs) > 0 and speed >= 1.10)
    return results


SAMPLE = [0x00A, 0x0B0, 0xC00]
VARIANT = [17, 19, 23]


def variant_source(source):
    # The handout's operands have disjoint bits. Addition and XOR return the
    # same number there. Reassemble only the temporary copy with overlapping bits.
    replacements = dict(zip(SAMPLE, VARIANT))

    def change(match):
        value = match[2]
        number = int(value, 16 if value.lower().startswith("0x") else 10)
        if number not in replacements:
            return match[0]
        return match[1] + hex(replacements.pop(number))

    updated = re.sub(
        r"^(\s*(?:\w+:\s*)?\.quad[ \t]+)(0[xX][\da-fA-F]+|\d+)\b", change, source, flags=re.MULTILINE
    )
    return None if replacements else updated


def asm_passed(name, listing, text, inputs):
    # Inputs and destination label follow the examples in Part A of the handout.
    if "Status 'HLT'" not in text:
        return False
    changes = re.findall(r"^(%rax|0x[\da-f]+):\s+0x[\da-f]+\s+(0x[\da-f]+)", text, re.MULTILINE)
    answer = inputs[0] ^ inputs[1] ^ inputs[2] if name == "copy" else sum(inputs)
    if int(dict(changes).get("%rax", "0"), 16) != answer:
        return False
    if name != "copy":
        return True
    address = re.search(r"^(0x[\da-f]+):[^\n|]*\|\s*dest\s*:", listing, re.MULTILINE)
    if not address:
        return False
    start = int(address[1], 16)
    memory = {int(k, 16): int(v, 16) for k, v in changes if k.startswith("0x")}
    return [memory.get(start + 8 * i) for i in range(3)] == inputs


def architecture_suite(r, kind):
    binary = "ssim" if kind == "seq" else "psim"
    r.output(
        "make",
        "-B",
        "VERSION=full",
        "GUIMODE=",
        "TKLIBS=",
        "TKINC=",
        "CFLAGS=-O2 -fcommon",
        binary,
        cwd="sim/" + kind,
    )
    text = r.output("make", "test" + binary, cwd="sim/y86-code")
    sample = re.findall(r"ISA Check (Succeeds|Fails)", text)
    require(len(sample) == 16, kind + " 样例没有运行完毕")
    print(f"{kind.upper()} 标准样例 {sample.count('Succeeds')}/{len(sample)}")
    text = r.output(
        "make",
        "SIM=../" + kind + "/" + binary,
        "TFLAGS=-i" if kind == "seq" else "TFLAGS=",
        cwd="sim/ptest",
        timeout=180,
    )
    rows = re.findall(r"(?:All (\d+) ISA Checks Succeed|(\d+)/(\d+) ISA Checks Failed)", text)
    require(len(rows) == 4, kind + " 回归报告不完整")
    checks = []
    for name, (ok, bad, total) in zip(("optest", "jtest", "ctest", "htest"), rows):
        count = int(ok or total)
        require(count > 0, "缺少回归用例")
        checks.append(bool(ok))
        print(f"{name} {count - int(bad or 0)}/{count}")
    return [all(x == "Succeeds" for x in sample), *checks]


def archlab(r):
    r.need("flex", "bison", "perl")
    r.output("make", "-B", "CFLAGS=-O2 -fcommon", "LCFLAGS=-O1 -fcommon", cwd="sim/misc")
    results = {}
    if "q1" in r.questions:
        values = []
        for name in ("sum", "rsum", "copy"):
            if not (r.root / "sim/misc" / (name + ".ys")).is_file():
                print(f"待编写 sim/misc/{name}.ys")
                values.append(False)
                continue
            original = (r.root / "sim/misc" / (name + ".ys")).read_text(encoding="utf-8")
            other = variant_source(original)
            if other is None:
                print(name + ".ys 请按原题用 .quad 写出三个示例值。")
                values.append(False)
                continue
            (r.root / "sim/misc/check.ys").write_text(other, encoding="utf-8")
            passes = []
            for filename, inputs in ((name, SAMPLE), ("check", VARIANT)):
                r.output("./yas", filename + ".ys", cwd="sim/misc")
                listing = (r.root / "sim/misc" / (filename + ".yo")).read_text(errors="replace")
                text = r.output("./yis", filename + ".yo", cwd="sim/misc")
                passes.append(asm_passed(name, listing, text, inputs))
            print(f"{name} 模拟结果 {sum(passes)}/2")
            values.append(all(passes))
        results["q1"] = values
    if "q2" in r.questions:
        results["q2"] = architecture_suite(r, "seq")
    if "q3" in r.questions:
        sample, *regression = architecture_suite(r, "pipe")
        r.output("../misc/yas", "ncopy.ys", cwd="sim/pipe")
        length = r.output("./check-len.pl", "ncopy.yo", cwd="sim/pipe")
        size = re.search(r"ncopy length = (\d+) bytes", length)
        require(size, "请检查 ncopy 和 End 标签")
        flags = [sample, all(regression), int(size[1]) <= 1000]
        for suffix in ([], ["-p"]):
            text = r.output("./correctness.pl", *suffix, cwd="sim/pipe", timeout=120)
            passed = re.search(r"(\d+)/68 pass correctness test", text)
            require(passed, "ncopy 正确性报告缺失")
            print(("PSIM" if suffix else "YIS") + " 正确性 " + passed[1] + "/68")
            flags.append(passed[1] == "68")
        if all(flags):
            text = r.output("./benchmark.pl", cwd="sim/pipe", timeout=90)
            cpe = re.search(r"Average CPE\s+([\d.]+)", text)
            score = re.search(r"Score\s+([\d.]+)/60\.0", text)
            require(cpe and score and float(cpe[1]) > 0, "没有有效的 CPE 数据")
            print("平均 CPE " + cpe[1])
            flags.append(float(score[1]) == 60 and float(cpe[1]) <= 7.5)
        else:
            flags.append(False)
        results["q3"] = flags
    return results


def normalize_trace(text):
    # ps a includes tools and the terminal itself. Only child state and commands are stable.
    lines = []
    for line in text.splitlines():
        line = line.strip()
        if not line or line.startswith("#") or re.match(r"PID\s+TTY\s+STAT", line):
            continue
        row = re.match(r"^\d+\s+\S+\s+(\S+)\s+\d+:\d+\s+(.+)", line)
        if row:
            if re.search(r"\bmy(?:split|spin|int|stop)\b", row[2]):
                lines.append(row[1][0] + " " + row[2])
            continue
        lines.append(re.sub(r"\(\d+\)", "(PID)", line))
    return lines


def shlab(r):
    r.need("unshare", "ip", "script", "perl", "ps")
    r.output("make", "-B", "all")
    r.isolate("true")

    def compare(name):
        trace = name[4:] + ".txt"
        seconds = sum(map(int, re.findall(r"^SLEEP (\d+)", (r.root / trace).read_text(), re.MULTILINE)))

        def run(binary, strict):
            cmd = f"""script -qefc './sdriver.pl -t {trace} -s ./{binary} -a "-p"' /dev/null"""
            code, text = r.isolate(cmd, timeout=seconds + 10, strict=strict)
            return code, normalize_trace(text)

        _, ref = run("tshref", True)
        try:
            code, student = run("tsh", False)
        except TimeoutError:
            print(trace + " 超时。")
            return False
        if student != ref or code != 0:
            if r.verbose:
                print(trace, *difflib.unified_diff(ref, student, "tshref", "tsh", lineterm=""), sep="\n")
            return False
        return True

    with ThreadPoolExecutor(max_workers=4) as pool:
        return {k: list(pool.map(compare, q["tests"])) for k, q in r.questions.items()}


def proxy_results(text):
    basic = re.findall(
        r"^\s*(Success: Files are identical\.|Failure: Files differ\.)", text, re.MULTILINE
    )
    counts = re.search(r"^basicScore: (\d+)/40$", text, re.MULTILINE)
    concurrency = re.search(r"^concurrencyScore: (0|15)/15$", text, re.MULTILINE)
    cache = re.search(r"^cacheScore: (0|15)/15$", text, re.MULTILINE)
    total = re.search(r"^totalScore: (\d+)/70$", text, re.MULTILINE)
    require(len(basic) == 5 and counts and concurrency and cache and total, "代理测评没有运行完毕")
    files = [item.startswith("Success") for item in basic]
    require(
        int(counts[1]) == 8 * sum(files)
        and int(total[1]) == int(counts[1]) + int(concurrency[1]) + int(cache[1]),
        "代理测评汇总不一致",
    )
    return {"q1": files, "q2": [concurrency[1] == "15"], "q3": [cache[1] == "15"]}


def proxylab(r):
    r.need("unshare", "ip", "netstat", "curl", "bash", "diff")
    r.isolate("true")
    r.output("make", "-B", "proxy")
    r.output("make", "-B", "tiny", cwd="tiny")
    nop = r.root / "nop-server.py"
    nop.write_text(
        nop.read_text()
        .replace("#!/usr/bin/python", "#!/usr/bin/env python3")
        .replace("    continue", "    import time; time.sleep(60)")
    )
    driver = r.root / "driver.sh"
    # Do not use the handout's process-name cleanup. Its children live in a fresh PID
    # and network namespace, with only lo enabled. Never fall back to the host.
    text = re.sub(r"(?m)^killall .+$", "", driver.read_text())
    text = text.replace("curl --max-time", "curl -q --max-time")
    text = text.replace("kill -ALRM $$", 'echo "no-listener $1"; exit 92')
    text = text.replace(
        'wait_for_port_use "${proxy_port}"',
        'if ! kill -0 "$proxy_pid" 2>/dev/null; then echo "early-exit"; exit 92; fi\n'
        'wait_for_port_use "${proxy_port}"',
    )
    driver.write_text(text)
    code, output = r.isolate("bash ./driver.sh", timeout=115, strict=False)
    if code == 92 and re.search(r"Starting proxy on (?:port )?\d+\s+(?:no-listener|early-exit)", output):
        raise Incomplete("代理没有监听端口。请先让 proxy 根据命令行参数启动，再运行测评。")
    require(code == 0, "代理测评启动失败，请检查 Tiny、代理端口和隔离环境")
    return proxy_results(output)
