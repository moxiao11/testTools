"""MoGrade HW0 · 从课程作业目录运行。只向指定的自测站点提交计算结果。"""
import argparse
import getpass
import hashlib
import json
import os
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("problem", choices=(*PROBLEMS, "all"))
    parser.add_argument("--server", required=True, help="MoGrade 站点根地址")
    args = parser.parse_args()
    url = urlsplit(args.server)
    local = url.scheme == "http" and url.hostname in ("localhost", "127.0.0.1", "::1")
    if (not url.hostname or url.username is not None or url.query or url.fragment
            or url.path not in ("", "/") or (url.scheme != "https" and not local)):
        parser.error("请输入 HTTPS 站点根地址。本机调试可以使用 HTTP。")
    problems = PROBLEMS if args.problem == "all" else [args.problem]
    results = collect(problems)
    key = os.getenv("MOGRADE_TOKEN") or getpass.getpass("粘贴 MoGrade 提交密钥（输入隐藏） ")
    failed = False
    for name, values in results.items():
        response = requests.post(args.server.rstrip("/") + "/api/submit",
                                 headers={"Authorization": "Bearer " + key.strip()},
                                 json={"version": VERSION, "problem": name, "values": values},
                                 timeout=25, allow_redirects=False)
        if response.status_code != 200:
            try:
                reason = response.json()["error"]
            except (KeyError, ValueError):
                reason = "请检查服务地址和网络"
            raise ValueError(f"提交失败 ({response.status_code}) {reason}")
        result = response.json()
        print(f"{name}  {result['passed']}/{result['total']} 项通过")
        for i, ok in enumerate(result["checks"], 1):
            if not ok:
                print(f"  × 第 {i} 项未通过")
                failed = True
    return int(failed)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, ImportError, FileNotFoundError, requests.RequestException) as exc:
        sys.exit(str(exc))
