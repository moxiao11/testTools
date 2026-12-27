"""Read Berkeley's public reports. Local-only checks are marked separately in the catalog."""

import ctypes
import re
import shutil
import sys
from pathlib import Path

from runner import Incomplete


def require(ok, message):
    if not ok:
        raise Incomplete(message + "，请加 --verbose 查看原始输出。")


def source(r, *names):
    for name in names:
        if not (r.root / name).is_file():
            raise Incomplete(f"缺少 {name}，请运行 python3 mograde.py setup。")


def compile_c(r, name, *files, flags=()):
    source(r, *files)
    rc, text = r.run("gcc", "-g", "-O0", "-Wall", *flags, *files, "-o", name)
    if rc:
        raise Incomplete("编译失败。\n" + text[-530:].strip())


def memory(r, *args):
    r.need("valgrind")
    rc, text = r.run(
        "valgrind", "--leak-check=full", "--track-origins=yes", "--error-exitcode=97", *args
    )
    summary = re.search(r"ERROR SUMMARY: ([0-9,]+) errors", text)
    require(summary, "Valgrind 未生成报告，请检查 libc6-dbg")
    return rc == 0 and summary[1] == "0" and "in use at exit: 0 bytes in 0 blocks" in text, text


def lab00(r):
    source(r, "code.py")
    _, text = r.run(sys.executable, "code.py", required=True, timeout=8)
    outputs = [line.strip() for line in text.splitlines() if line.strip()]
    groups = {"fizz": [], "buzz": [], "fizzbuzz": []}
    invalid = []
    for line in outputs:
        match = re.fullmatch(r"(\d+):\s*(fizzbuzz|fizz|buzz)", line)
        if match:
            groups[match[2]].append(int(match[1]))
        else:
            invalid.append(line)
    return {
        "q1": [
            groups["fizz"] == [3, 6, 9, 12, 18],
            groups["buzz"] == [5, 10],
            groups["fizzbuzz"] == [15],
            not invalid
            and len(outputs) == 8
            and [int(x.split(":")[0]) for x in outputs] == [3, 5, 6, 9, 10, 12, 15, 18],
        ]
    }


def lab01(r):
    r.need("gcc")
    files = [
        "ex1_hello.c",
        "ex2_pointers_and_functions.c",
        "ex3_arrays.c",
        "ex4_pointer_arithmetic.c",
        "ex5_strings.c",
        "ex6_structs.c",
    ]

    class Student(ctypes.Structure):
        _fields_ = [("id", ctypes.c_int), ("name", ctypes.c_char_p)]

    results = []
    for i, f in enumerate(files, 1):
        source(r, f)
        if "______" in re.sub(r"/\*.*?\*/|//[^\n]*", "", (r.root / f).read_text(), flags=re.DOTALL):
            results.append(False)
            continue
        compile_c(r, "program", f)
        rc, text = r.run("./program", timeout=6)
        addresses = [int(v, 16) for v in re.findall(r"0x[\da-f]+", text, re.IGNORECASE)]
        if i == 1:
            ok = text.strip() == "Hello 61C"
        elif i == 2:
            ok = text.splitlines() == ["add_one: 5", "add_one_pointer: 6", "add_one_double_ptr: 7"]
        elif i in (3, 4):
            ok = (
                len(addresses) == 2
                and addresses[1] - addresses[0] == (2 if i == 3 else 4)
                and "value at index 2: 10" in text.splitlines()
            )
        elif i == 5:
            ok = (
                len(addresses) == 2
                and addresses[1] - addresses[0] == 2
                and all(
                    s in text.splitlines()
                    for s in [
                        "prints hello: hello",
                        "length of hello: 5",
                        "prints world: world",
                        "prints hello world: hello world",
                    ]
                )
            )
        else:
            ok = text.splitlines() == [
                f"Size of a struct Student: {ctypes.sizeof(Student)} bytes",
                "Student's ID: 5",
            ]
        results.append(rc == 0 and ok)
    return {"q1": results}


def vector(text):
    pairs = re.findall(r"^(-?\d+) = (-?\d+)$", text, re.MULTILINE)
    return (
        "0 0 0" in text
        and "Test complete." in text
        and len(pairs) == 10
        and all(a == b for a, b in pairs)
    )


def lab02(r):
    r.need("gcc")
    results = {}
    if "q1" in r.selected:
        compile_c(r, "validation", "pwd_checker.c", "test_pwd_checker.c")
        rc, out = r.run("./validation")
        check = rc == 0 and "You have passed all of the test cases!" in out
        source(r, "ex7_vector.c")
        # An explanatory comment left above working code must not block grading.
        contents = (r.root / "ex7_vector.c").read_text()
        blank = re.sub(r"/\*.*?\*/|//[^\n]*", "", contents, flags=re.DOTALL)
        if "/* YOUR CODE HERE */" in contents and re.search(
            r"=\s*;|\bif\s*\(\s*\)|^\s*=\s*0;", blank, re.MULTILINE
        ):
            print("ex7_vector.c 仍有未填的占位符，向量两项尚未完成。")
            rc, out, clean, v = 1, "", False, ""
        else:
            compile_c(r, "vector", "ex7_vector.c", "ex7_test_vector.c")
            rc, out = r.run("./vector")
            clean, v = memory(r, "./vector")
        compile_c(r, "pointers", "ex8_double_pointers.c")
        leak, p = memory(r, "./pointers")
        results["q1"] = [
            check,
            rc == 0 and vector(out),
            clean and vector(v),
            leak and "Student 1's ID: 5" in p and "Student 2's ID: 6" in p,
        ]
    if "q2" in r.selected:
        file = "ex1_compiler_warnings.c"
        source(r, file)
        rc, warnings = r.run("gcc", "-Wall", "-Wextra", file, "-o", "course")
        require(rc == 0, "编译失败")
        rc, text = r.run("./course")
        results["q2"] = [
            rc == 0
            and "warning:" not in warnings
            and text.strip() == "Welcome to CS161: Computer Security!"
        ]
    return results


def venus(r, name, *options):
    r.need("java")
    source(r, name)
    rc, text = r.run("java", "-jar", "../tools/venus.jar", "-ms", "200000", *options, name, timeout=75)
    require(
        "UnsupportedClassVersionError" not in text and "Unable to access jarfile" not in text,
        "无法启动 Venus，请检查 Java 和工具版本",
    )
    return rc, text.strip()


def lab03(r):
    result = {}
    if "q1" in r.selected:
        rc, text = venus(r, "ex3_memcheck.s", "-mc")
        result["q1"] = [
            rc == 0
            and "Exited with error code 0" in text
            and not re.search(
                r"Invalid|error code [^0]|[1-9]\d* bytes in|error!|uninitialized", text, re.IGNORECASE
            )
        ]
    if "q2" in r.selected:
        rc, out = venus(r, "ex4_discrete_fn_tester.s")
        cases = re.findall(r"f\((-?\d+)\) should be (-?\d+), and it is: (-?\d+)", out)
        require(rc == 0 and [int(n) for n, _, _ in cases] == list(range(-3, 4)), "查表测试未完整运行")
        result["q2"] = [a == b for _, a, b in cases]
    if "q3" in r.selected:
        path = r.root / "ex5_factorial.s"
        template = path.read_text()
        result["q3"] = []
        for n, expected in [(0, 1), (3, 6), (7, 5040), (8, 40320)]:
            data, count = re.subn(r"(?m)^n:\s*\.word\s+\d+", f"n: .word {n}", template)
            require(count == 1, "无法确定阶乘测试输入")
            path.write_text(data)
            rc, out = venus(r, path.name)
            result["q3"].append(rc == 0 and out == str(expected))
    return result


def lab04(r):
    rc, text = venus(r, "ex1.s", "-cc")
    results = [rc == 0 and "Tests passed." in text and "Found 0 warnings!" in text]
    for name in ("ex2.s", "ex3.s"):
        rc, out = venus(r, name)
        results.append(rc == 0 and out.splitlines() == ["1024", "Exited with error code 0"])
    return {"q1": results}


def logic(r):
    r.need("java")
    source(r, "test.py")
    _, out = r.run(sys.executable, "test.py", required=True)
    rows = re.findall(r"^(PASSED|FAILED) test: Exercise (\d+): (.*)$", out, re.MULTILINE)
    expected = [2, 3, 4] if r.folder == "lab05" else [1, 2, 4, 5]
    require([int(i) for _, i, _ in rows] == expected, "电路测试报告不完整")
    require(
        all(status == "PASSED" or "Did not match expected output" in line for status, _, line in rows),
        "Logisim 没有生成有效的电路输出",
    )
    flags = [status == "PASSED" for status, _, _ in rows]
    require(f"Passed {sum(flags)}/{len(flags)} tests" in out, "电路测试汇总不一致")
    return {"q1": flags}


def lab07(r):
    r.need("make", "gcc")
    source(r, "Makefile")
    result = {}
    for q in r.selected:
        target = "ex" + q[1:]
        r.run("make", "-B", target, required=True)
        rc, out = r.run("./" + target, timeout=300)
        if q == "q1":
            require("Test Failed!" in out or "All tests Passed!" in out, "SIMD 测评未结束")
            passed = "All tests Passed!" in out
        else:
            require(
                "Naive:" in out
                and any(t in out for t in ("does not match", "didn't achieve", "All dotp tests passed")),
                "OpenMP 测评未结束",
            )
            passed = "All dotp tests passed" in out
        for msg in out.splitlines():
            if any(s in msg for s in ("Failed!", "does not match", "didn't achieve")):
                print(msg)
        result[q] = [rc == 0 and passed]
    return result


def proj1(r):
    r.need("make", "gcc", "bash", "diff")
    source(r, "Makefile", "src/unit_tests.c", "src/game.c", "src/snake.c")
    result = {}
    r.run("make", "clean", required=True)
    if {"q1", "q2"} & r.selected.keys():
        r.run("make", "unit-tests", required=True)
        rc, out = r.run("./unit-tests")
        passed = re.findall(r"^All (\w+) \(Task \d+\) tests passed!", out, re.MULTILINE)
        first = "create_default_game" in passed
        if "q1" in r.selected:
            print(f"原课单元测试依次通过 {len(passed)}/10 组，首个失败处停止。")
            result["q1"] = [rc == 0 and len(passed) == 10]
        if "q2" in r.selected:
            clean, out = memory(r, "./unit-tests", "-m")
            result["q2"] = [first and clean and "Testing free_game" in out]
    if "q3" in r.selected:
        r.run("make", "snake", required=True)
        # Upstream's nonexistent-file test may print Failed and still exit 0.
        _, out = r.run("make", "-k", "run-integration-tests", timeout=180)
        cases = [t.split(":", 1)[1] for t in r.selected["q3"]["tests"]]
        passed = set(re.findall(r"^Passed ([\w-]+)\s*$", out, re.MULTILINE))
        require(
            passed <= set(cases)
            and all(f"tests/{t}-in.snk" in out for t in cases[:-1])
            and re.search(r"^(Passed|Failed) 22-nonexistent-input-file", out, re.MULTILINE),
            "集成测试没有全部执行",
        )
        result["q3"] = [t in passed for t in cases]
    return result


def unit_flags(out, ids):
    rows = re.findall(
        r"^test_\w+ \(__main__\.(Test\w+\.test_\w+)\)(?:[^\n]*?) \.\.\. (ok|FAIL|ERROR)$",
        out,
        re.MULTILINE,
    )
    require(
        len(rows) == len(ids)
        and {t for t, _ in rows} == set(ids)
        and re.search(rf"^Ran {len(ids)} tests? in ", out, re.MULTILINE),
        "单元测试报告不完整",
    )
    require(not any(status == "ERROR" for _, status in rows), "单元测试异常退出")
    values = {t: s == "ok" for t, s in rows}
    return [values[t] for t in ids]


def proj2(r):
    r.need("java", "bash")
    source(r, "test.sh", "unittests.py", "studenttests.py")
    result = {}
    for q, group in r.selected.items():
        names = [t.split(":", 1)[1] for t in group["tests"]]
        if q == "q3":
            rc, out = r.run("bash", "test.sh", "coverage", timeout=250)
            require(re.search(r"^Ran \d+ tests? in ", out, re.MULTILINE), "覆盖率脚本未完成")
            cov = {
                name: int(n) > 0 and n == total
                for name, n, total in re.findall(
                    r"^Coverage for `(\w+)\.s`: (\d+)/(\d+)", out, re.MULTILINE
                )
            }
            failures = set(
                re.findall(r"^(?:ERROR|FAIL): \S+ \(__main__\.Test(\w+)\.", out, re.MULTILINE)
            )
            if rc and not failures:
                raise Incomplete("测试代码有错误，未生成有效覆盖率。")
            if cov:
                print(
                    "原课覆盖率",
                    ", ".join(line for line in out.splitlines() if line.startswith("Coverage for ")),
                )
            result[q] = [bool(cov.get(n)) and n.title().replace("_", "") not in failures for n in names]
        else:
            rc, out = r.run(sys.executable, "unittests.py", "-v", *group["classes"], "--", timeout=480)
            result[q] = unit_flags(out, names)
            require((rc == 0) == all(result[q]), "单元测试汇总不一致")
    return result


def circuits(out, files):
    rows = re.findall(r"^(PASS|FAIL): (tests/\S+\.circ)([^\n]*)$", out, re.MULTILINE)
    require(
        len(rows) == len(files) and {path for _, path, _ in rows} == set(files), "CPU 测试清单与报告不符"
    )
    require(
        all(code == "PASS" or "Did not match expected output" in reason for code, _, reason in rows),
        "Logisim 运行出错，无法读取电路输出",
    )
    parsed = {path: code == "PASS" for code, path, _ in rows}
    totals = re.findall(r"^Passed (\d+)/(\d+) tests", out, re.MULTILINE)
    require(
        sum(int(n) for n, _ in totals) == sum(parsed.values())
        and sum(int(n) for _, n in totals) == len(files),
        "CPU 各组用例与汇总不符",
    )
    return [parsed[path] for path in files]


def proj3(r):
    r.need("java", "bash")
    source(r, "test.sh", "tools/run_test.py")
    result = {}
    for q, group in r.selected.items():
        args = ["part_a"] if q == "q1" else ["part_b", "-p"]
        _, out = r.run("bash", "test.sh", *args, timeout=480, required=True)
        result[q] = circuits(out, [t.split(":", 1)[1] for t in group["tests"]])
    return result


def lab08(r):
    r.need("make", "gcc", "bash", "diff")
    source(r, "Makefile", "src/io.o", "tools/framework.py", "tools/staff_tests.py")
    python = sys.executable
    rc, _ = r.run(python, "-c", "import numpy, PIL")
    if rc:
        env = Path.home() / ".local/share/mograde/61c-python/bin/python"
        if not env.exists():
            raise Incomplete("选做实验需要 NumPy 和 Pillow，见课程前言。")
        python = str(env)
    cases = [x.split(":", 1)[1] for x in r.spec["course"]["q1"]["tests"]]
    if (r.root / "tests").exists():
        # Only the temporary copy, never a student's cached inputs.
        shutil.rmtree(r.root / "tests")
    r.run("make", "clean", required=True)
    print("正在生成原课的 11 组矩阵输入，缺少 Hive 参考程序时使用本站参考结果。", flush=True)
    r.run(python, "reference.py", *cases, timeout=480, required=True)
    results = {}
    for q in r.selected:
        variant = "naive" if q == "q1" else "optimized"
        r.run("make", "COORDINATOR=naive", "COMPUTE=" + variant, required=True)
        results[q] = []
        for name in cases:
            test = "tests/test_" + name
            files = list((r.root / test).glob("task*/ref.bin"))
            require(files and (r.root / test / "input.txt").is_file(), "参考矩阵未生成")
            for ref in files:
                # Avoid counting a previous implementation's output in the second run.
                ref.with_name("out.bin").unlink(missing_ok=True)
            code, _ = r.run(
                "bash",
                "tools/run_test.sh",
                "./convolve_naive_" + variant,
                test + "/input.txt",
                timeout=360,
            )
            if code in (-4, 132):
                raise Incomplete("本机无法执行此实验需要的 AVX2 指令。")
            rc, report = r.run("bash", "tools/check_output.sh", test)
            summary = re.search(r"^(\d+)/(\d+) tests passed", report, re.MULTILINE)
            require(summary and int(summary[2]) == len(files), "原课比对脚本未完成")
            results[q].append(code == 0 and rc == 0 and summary[1] == summary[2])
    return results


def evaluate(r):
    jobs = {
        "lab00": lab00,
        "lab01": lab01,
        "lab02": lab02,
        "lab03": lab03,
        "lab04": lab04,
        "lab05": logic,
        "lab06": logic,
        "lab07": lab07,
        "lab08": lab08,
        "proj1": proj1,
        "proj2": proj2,
        "proj3": proj3,
    }
    return jobs[r.folder](r)
