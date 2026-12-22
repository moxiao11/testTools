"""MoGrade HW0–HW4 · 从课程作业目录运行。仅同步计算结果或公开测试统计。"""
import argparse
import getpass
import hashlib
import json
import os
import re
from pathlib import Path
import runpy
import sys
from types import SimpleNamespace
from urllib.parse import urlsplit

import numpy as np
import requests

PROBLEMS = ("add", "parse_mnist", "softmax_loss", "softmax_regression_epoch",
            "nn_epoch", "softmax_regression_epoch_cpp")
TEST_SHA = "d407526f6100757550b7e32b9762f742225c483a003712d958f7ddecf66a07e7"
VERSION = "hw0-6486205-v1"


def encode(value):
    if isinstance(value, (type, np.dtype)):
        return {"type": repr(value)}
    if isinstance(value, np.ndarray):
        return {"array": value.tolist()}
    if isinstance(value, np.generic):
        return value.item()
    if isinstance(value, (list, tuple)):
        return [encode(x) for x in value]
    if isinstance(value, (float, int)) and not isinstance(value, bool):
        return value
    raise ValueError("结果类型不支持，请检查函数返回值。")


def collect(problems):
    path = Path("tests/test_simple_ml.py")
    if not path.exists() or not Path("src/simple_ml.py").exists():
        raise ValueError("请在包含 src、tests 和 data 的 HW0 根目录运行。")
    if hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != TEST_SHA:
        raise ValueError("测试文件版本不符。此客户端对应 dlsyscourse/hw0 的 6486205 版本。")
    sys.path.insert(0, str(Path("src").resolve()))
    tests = runpy.run_path(str(path))
    results = {}
    for name in problems:
        if name.endswith("_cpp") and name not in tests:
            raise ValueError("请先在 HW0 目录执行 make，确保 C++ 扩展可以导入。")
        values = []
        submit_fn = tests["submit_" + name]
        # 仅替换此次独立加载的测试文件里的接收器，不更改课程包和源文件。
        submit_fn.__globals__["mugrade"] = SimpleNamespace(
            submit=lambda value: values.append(encode(value)))
        submit_fn()
        json.dumps(values, allow_nan=False)
        results[name] = values
    return results


DEFAULT_SERVER = "https://mograde-hw0.mograde-hw0.workers.dev"
FILTERS = {name: name for name in PROBLEMS}
FILTERS["softmax_regression_epoch and not cpp"] = "softmax_regression_epoch"


COURSES = {"hw0": VERSION, "hw1": "hw1-aef53fc-v1", "hw2": "hw2-efd456b-v1",
           "hw3": "hw3-b8e8825-v1", "hw4": "hw4-f12d0b7-v1"}


def dashboard(server, hw, extra=False):
    if extra:
        return f"{server}/?hw={hw}&track=extra"
    return server + ("/" if hw == "hw0" else "/?hw=" + hw)


class PublicChecks:
    """Record a single outcome per parameter, including setup/teardown errors."""

    def __init__(self, hw):
        self.hw = hw
        self.outcomes = {}

    def pytest_runtest_logreport(self, report):
        if report.failed:
            self.outcomes[report.nodeid] = 1
        elif report.skipped:
            optional = self.hw == "hw4" and "No GPU" in str(report.longrepr)
            self.outcomes.setdefault(report.nodeid, 2 if optional else 1)
        elif report.when == "call":
            self.outcomes.setdefault(report.nodeid, 0)

    def counts(self, expected):
        rows = {test: [0, 0, 0] for test in expected}
        for node, outcome in self.outcomes.items():
            test = node.split("::")[-1].split("[")[0]
            rows[test][outcome] += 1
        if any(sum(row) != expected[test] for test, row in rows.items()):
            raise ValueError("未完整运行本题的测试，请检查课程版本和 pytest 配置。")
        return list(rows.values())


def public_args(hw, data, name):
    if hw not in COURSES or data.get("version") != COURSES[hw]:
        raise ValueError("作业版本不匹配，请重新运行安装单元。")
    group = data["groups"].get(name)
    if not group:
        raise ValueError("请用 -k 选择提交项：" + "、".join(data["groups"]))
    file = group["file"]
    if not re.fullmatch(r"test_\w+\.py", file) or not all(
            re.fullmatch(r"test_\w+", test) for test in group["tests"]):
        raise ValueError("无效的测试名称。")
    path = Path("tests", hw, file)
    if not path.is_file():
        raise ValueError(f"请在 {hw} 根目录运行，找不到 {path}。")
    if hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != data["files"][file]:
        raise ValueError(f"测试版本不匹配，请核对 {path} 与课程版本 {COURSES[hw]}。")
    args = ["-q", "--tb=short", "-rs", "--disable-warnings"]
    if "filter" in group:
        if group["filter"] not in ("cpu", "cpu or tiled", "cuda", "forward", "backward"):
            raise ValueError("无法识别测试筛选条件。")
        args.extend(["-k", group["filter"]])
    return args + [f"{path}::{test}" for test in group["tests"]]


def public_submit(server, key, hw, name):
    import pytest
    data = api(server, key, hw=hw)
    args = public_args(hw, data, name)
    group = data["groups"][name]
    sys.path[:0] = [str(Path(d).resolve()) for d in (".", "python", "apps")]
    if hw == "hw4":
        os.environ["NEEDLE_BACKEND"] = "nd"
    plugin = PublicChecks(hw)
    print(f"{hw.upper()} · {group['title']} · 课程公开测试", flush=True)
    status = pytest.main(args, plugins=[plugin])
    if status not in (0, 1):
        raise ValueError("未能完成测试，未同步成绩。请先查看上方报错。")
    rows = plugin.counts(group["tests"])
    if group.get("filter") == "cuda" and not any(row[0] for row in rows) and status == 0:
        raise ValueError("CUDA 测试全部跳过，未同步成绩。请切换到 GPU，重新准备环境并编译。")
    result = api(server, key, {"hw": hw, "version": COURSES[hw], "problem": name, "values": rows})
    for test, ok in zip(group["tests"], result["checks"]):
        print(f"  {'✓' if ok else '×'} {test}")
    if any(row[2] for row in rows):
        print("HW4 未启用 GPU，跳过的可选 GPU 用例未计入成绩。")
    print(f"本次通过 {result['passed']}/{result['total']} 个检查点，已同步到 {dashboard(server, hw)}")
    return int(not all(result["checks"]))


def site(url):
    parsed = urlsplit(url)
    local = parsed.scheme == "http" and parsed.hostname in ("localhost", "127.0.0.1", "::1")
    if (not parsed.hostname or parsed.username is not None or parsed.query or parsed.fragment
            or parsed.path not in ("", "/") or (parsed.scheme != "https" and not local)):
        raise ValueError("请输入 HTTPS 站点根地址。本机调试可以使用 HTTP。")
    return url.rstrip("/")


def api(server, key, body=None, hw="hw0", extra=False):
    if not re.fullmatch(r"mg_[a-f0-9]{64}", key):
        raise ValueError("请输入本站生成的 MoGrade 密钥，请勿使用课程密钥。")
    path = "/api/status" if body is None else "/api/submit"
    if body is None and (extra or hw != "hw0"):
        path += "?hw=" + hw + ("&track=extra" if extra else "")
    response = requests.request("GET" if body is None else "POST", server + path,
                                headers={"Authorization": "Bearer " + key},
                                json=body, timeout=25, allow_redirects=False)
    try:
        result = response.json()
    except ValueError:
        raise ValueError("服务器响应异常，请检查网络和站点地址。") from None
    if response.status_code != 200:
        raise ValueError(result.get("error") or f"请求失败 ({response.status_code})")
    return result


def extra_submit(server, key, hw, selector):
    import mograde_extra
    spec = api(server, key, hw=hw, extra=True)
    if spec.get("version") != mograde_extra.VERSIONS[hw]:
        raise ValueError("加测版本不匹配，请重新运行安装单元。")
    groups = mograde_extra.load(hw)
    if selector is not None and selector not in groups:
        raise ValueError("请用 -k 选择加测组：" + "、".join(groups))
    failed = False
    for name, (title, cases) in groups.items():
        if selector is not None and name != selector:
            continue
        if [label for label, _, _ in cases] != spec["groups"].get(name, {}).get("cases"):
            raise ValueError("加测用例不匹配，请重新运行安装单元。")
        print(f"{hw.upper()} · MoGrade 加测 · {title}", flush=True)
        values = mograde_extra.run(cases)
        result = api(server, key, {"hw": hw, "track": "extra", "problem": name,
                                   "version": spec["version"], "values": values})
        for (label, _, _), ok in zip(cases, result["checks"]):
            print(f"  {'✓' if ok else '×'} {label}")
        print(f"本次通过 {result['passed']}/{result['total']}，加测成绩已同步。")
        failed |= not all(result["checks"])
    print("加测成绩页", dashboard(server, hw, True))
    return int(failed)


def report(server, key, brief=False, hw="hw0", extra=False):
    data = api(server, key, hw=hw, extra=extra)
    if extra:
        from mograde_extra import VERSIONS as versions
    else:
        versions = COURSES
    if hw not in versions or data.get("version") != versions[hw]:
        raise ValueError("作业版本不匹配，请重新运行安装单元。")
    best = {r["problem"]: r["best"] for r in data["scores"]}
    total = data["problems"]
    order = PROBLEMS if hw == "hw0" and not extra else list(total)
    done = sum(best.get(p) == total[p] for p in order)
    print(f"MoGrade · {hw.upper()}{' 加测' if extra else ''}    {done}/{len(order)} 题通过    "
          f"{sum(best.values())}/{sum(total.values())} 个检查点")
    if not brief:
        for index, name in enumerate(order, 1):
            print(f"  Q{index}  {name:<30} {best.get(name, '–')}/{total[name]}")
        print(f"成绩页  {dashboard(server, hw, extra)}")


def logout():
    """仅清除这个运行时的连接。网页端可撤销提交密钥。"""
    os.environ.pop("MOGRADE_TOKEN", None)
    os.environ.pop("MOGRADE_SERVER", None)


def login(server=DEFAULT_SERVER, *, hw="hw0"):
    """在笔记本中输入一次，供随后独立运行的提交单元使用。"""
    server = site(server)
    logout()
    print(f"请从 {dashboard(server, hw)}#key 获取 MoGrade 提交密钥。")
    key = getpass.getpass("MoGrade 密钥（输入隐藏） ").strip()
    try:
        report(server, key, brief=True, hw=hw)
    except (ValueError, requests.RequestException) as exc:
        print(f"未连接。{exc}")
        return
    os.environ["MOGRADE_SERVER"] = server
    os.environ["MOGRADE_TOKEN"] = key
    print("已连接。现在可以运行各题的提交单元。")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("submit", "extra", "status", *PROBLEMS, "all"))
    parser.add_argument("assignment", nargs="?", choices=COURSES)
    parser.add_argument("-k", help="选择提交项，HW0 可省略以提交全部六题")
    parser.add_argument("--extra", action="store_true", help="查询独立加测成绩，配合 status 使用")
    parser.add_argument("--server", help="MoGrade 站点根地址")
    args = parser.parse_args()
    # 保留初版的单文件命令，例如 python mograde.py add --server ...
    legacy = args.action not in ("submit", "extra", "status")
    if legacy and args.assignment or not legacy and not args.assignment:
        parser.error("请指定作业，例如 submit hw1 -k forward 或 status hw1")
    if args.k is not None and args.action not in ("submit", "extra"):
        parser.error("-k 仅可用于 submit 或 extra")
    if args.extra and args.action != "status":
        parser.error("--extra 仅可用于 status，提交加测请使用 extra hwN")
    server = site(args.server or os.getenv("MOGRADE_SERVER", DEFAULT_SERVER))
    # 在导入作业文件之前移除子进程中的凭据。
    key = os.environ.pop("MOGRADE_TOKEN", "").strip()
    if key and os.getenv("MOGRADE_SERVER") and server != site(os.environ["MOGRADE_SERVER"]):
        parser.error("与登录站点不一致，请重新连接。")
    if not key and legacy:
        key = getpass.getpass("粘贴 MoGrade 提交密钥（输入隐藏） ").strip()
    if not key:
        sys.exit("尚未连接 MoGrade，请先运行含 mograde.login() 的单元。")
    if args.action == "status":
        report(server, key, hw=args.assignment, extra=args.extra)
        return 0
    if args.action == "extra":
        return extra_submit(server, key, args.assignment, args.k)
    if not legacy and args.assignment != "hw0":
        return public_submit(server, key, args.assignment, args.k)
    if args.k is not None and args.k not in FILTERS:
        parser.error("无法识别 HW0 题目")
    name = args.action if legacy else FILTERS.get(args.k, "all")
    problems = PROBLEMS if name == "all" else [name]
    failed = False
    for name, values in collect(problems).items():
        result = api(server, key, {"version": VERSION, "problem": name, "values": values})
        print(f"HW0 · Q{PROBLEMS.index(name)+1}  {name}")
        for i, ok in enumerate(result["checks"], 1):
            print(f"  {'✓' if ok else '×'} 第 {i} 项{'通过' if ok else '未通过'}")
        print(f"本次通过 {result['passed']}/{result['total']} 项，成绩已同步。")
        failed |= not all(result["checks"])
    return int(failed)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, ImportError, FileNotFoundError, requests.RequestException) as exc:
        sys.exit(str(exc))
