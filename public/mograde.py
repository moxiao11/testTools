"""MoGrade HW0 · 从课程作业目录运行。只向指定的自测站点提交计算结果。"""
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


def site(url):
    parsed = urlsplit(url)
    local = parsed.scheme == "http" and parsed.hostname in ("localhost", "127.0.0.1", "::1")
    if (not parsed.hostname or parsed.username is not None or parsed.query or parsed.fragment
            or parsed.path not in ("", "/") or (parsed.scheme != "https" and not local)):
        raise ValueError("请输入 HTTPS 站点根地址。本机调试可以使用 HTTP。")
    return url.rstrip("/")


def api(server, key, body=None):
    if not re.fullmatch(r"mg_[a-f0-9]{64}", key):
        raise ValueError("请输入本站生成的 MoGrade 密钥，请勿使用课程密钥。")
    path = "/api/status" if body is None else "/api/submit"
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


def report(server, key, brief=False):
    data = api(server, key)
    if data.get("version") != VERSION:
        raise ValueError("作业版本不匹配，请重新运行安装单元。")
    best = {r["problem"]: r["best"] for r in data["scores"]}
    total = data["problems"]
    done = sum(best.get(p) == total[p] for p in PROBLEMS)
    print(f"MoGrade · HW0    {done}/{len(PROBLEMS)} 题通过    "
          f"{sum(best.values())}/{sum(total.values())} 个检查点")
    if not brief:
        for index, name in enumerate(PROBLEMS, 1):
            print(f"  Q{index}  {name:<30} {best.get(name, '–')}/{total[name]}")
        print(f"成绩页  {server}/")


def logout():
    """仅清除这个运行时的连接。网页端可撤销提交密钥。"""
    os.environ.pop("MOGRADE_TOKEN", None)
    os.environ.pop("MOGRADE_SERVER", None)


def login(server=DEFAULT_SERVER):
    """在笔记本中输入一次，供随后独立运行的提交单元使用。"""
    server = site(server)
    logout()
    print(f"请从 {server}/#key 获取 MoGrade 提交密钥。")
    key = getpass.getpass("MoGrade 密钥（输入隐藏） ").strip()
    try:
        report(server, key, brief=True)
    except (ValueError, requests.RequestException) as exc:
        print(f"未连接。{exc}")
        return
    os.environ["MOGRADE_SERVER"] = server
    os.environ["MOGRADE_TOKEN"] = key
    print("已连接。现在可以运行各题的提交单元。")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("submit", "status", *PROBLEMS, "all"))
    parser.add_argument("assignment", nargs="?", choices=["hw0"])
    parser.add_argument("-k", choices=FILTERS, help="选择 HW0 题目，省略时提交全部六题")
    parser.add_argument("--server", help="MoGrade 站点根地址")
    args = parser.parse_args()
    # 保留初版的单文件命令，例如 python mograde.py add --server ...
    legacy = args.action not in ("submit", "status")
    if legacy and args.assignment or not legacy and not args.assignment:
        parser.error("请使用 submit hw0 或 status hw0")
    if args.k and args.action != "submit":
        parser.error("-k 仅可用于 submit hw0")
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
        report(server, key)
        return 0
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
