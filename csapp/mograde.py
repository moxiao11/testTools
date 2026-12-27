"""CS:APP 第三版自测。在本地运行测试，可将检查结果保存到 MoGrade。"""

import argparse
import getpass
import json
import os
import re
import sys
import tarfile
import tempfile
import urllib.error
import urllib.request
from pathlib import Path

from runner import grade
from setup_csapp import setup

ROOT = Path(__file__).resolve().parent
SITE = "https://mograde-hw0.mograde-hw0.workers.dev"
KEY = Path.home() / ".config/mograde/csapp"
SPEC = json.loads((ROOT / "mograde.json").read_text(encoding="utf-8"))
HW = SPEC["id"]


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def api(route, key, payload=None):
    if not re.fullmatch(r"ms_[0-9a-f]{64}", key):
        raise ValueError("请使用 CS:APP 密钥。")
    # Cloudflare rejects urllib's default User-Agent on workers.dev (error 1010).
    req = urllib.request.Request(
        SITE + "/api/csapp/" + route,
        data=json.dumps(payload).encode() if payload else None,
        headers={
            "Authorization": "Bearer " + key,
            "Content-Type": "application/json",
            "User-Agent": "MoGrade-CLI/1.0 (CSAPP)",
        },
    )
    try:
        with urllib.request.build_opener(NoRedirect).open(req, timeout=20) as res:
            return json.load(res)
    except urllib.error.HTTPError as exc:
        if exc.code == 401:
            raise ValueError("密钥已撤销或失效，运行 python3 mograde.py login 重新登录。") from None
        if exc.code == 403 and b"error code: 1010" in exc.read(256):
            raise ValueError(
                "Cloudflare 拦截了客户端请求（HTTP 403，1010），密钥尚未校验。请更新 mograde.py 后重试。"
            ) from None
        raise ValueError(f"MoGrade 请求失败（HTTP {exc.code}），请检查版本或稍后重试。") from None
    except (urllib.error.URLError, TimeoutError):
        raise ValueError("无法连接 MoGrade，请检查网络连接后重试。") from None


def report(results, verbose=False):
    for q, flags in results.items():
        group = SPEC["course"][q]
        origin = "本站补充" if group["tests"][0].startswith("local:") else "原课公开"
        print(f"{q.upper()} · {group['title']}（{origin}） {sum(flags)}/{len(flags)}")
        for label, ok in zip(group["labels"], flags):
            if verbose or not ok:
                print("  ✓" if ok else "  ×", label)
    print(f"本次通过 {sum(map(sum, results.values()))}/{sum(map(len, results.values()))} 个检查点。")


def status(summary):
    best = {s["problem"]: s["best"] for s in summary["scores"]}
    passed = 0
    total = 0
    for q, group in SPEC["course"].items():
        count = len(group["tests"])
        if not group["optional"]:
            total += count
            passed += best.get(q, 0)
        note = "（单独补测）" if group["optional"] else ""
        print(q.upper(), group["title"] + note, f"{best.get(q, '–')}/{count}")
    label = "旧版独立练习" if SPEC.get("mode") == "archive" else "本实验原课公开检查点"
    print(f"{label} {passed}/{total}")
    if "progress" in summary:
        print(f"整门课原课公开测评 {summary['progress']['passed']}/{summary['progress']['total']} 个检查点。")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        choices=["setup", "login", "logout", "test", "submit", "status"],
        help="setup 准备文件，test 自测，login 登录，submit 重测并保存，status 查进度，logout 移除本地密钥。",
    )
    parser.add_argument("question", nargs="?", help="题号，例如 1 或 q1。默认仅跑原课公开测评。补测需指定对应题号。")
    parser.add_argument("--verbose", action="store_true", help="显示原始输出与所有检查点")
    args = parser.parse_args()
    if args.action not in ("test", "submit") and (args.question or args.verbose):
        parser.error("只有 test 和 submit 可指定题号或 --verbose。")
    groups = SPEC["course"]
    selected = [q for q, group in groups.items() if not group["optional"]]
    if args.question:
        q = args.question.lower()
        if q.isdigit():
            q = "q" + q
        if q not in groups:
            parser.error("可选题号为 " + ", ".join(groups))
        selected = [q]
    page = "?hw=" + HW
    if args.action == "setup":
        setup(SPEC, ROOT)
        return 0
    if args.action == "logout":
        KEY.unlink(missing_ok=True)
        print("已移除本地密钥。要停用所有副本，请在网页撤销。")
        return 0
    if args.action == "login":
        if not sys.stdin.isatty():
            parser.error("请在交互式终端登录，勿在命令参数中填写密钥。")
        print("请在浏览器用 GitHub 登录并生成 CS:APP 密钥。\n" + SITE + "/" + page + "#key")
        key = getpass.getpass("粘贴密钥并回车（输入隐藏） ").strip()
        api("status" + page, key)
        KEY.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode="w", dir=KEY.parent, delete=False) as tmp:
            tmp.write(key)
        os.replace(tmp.name, KEY)
        print("登录成功，CS:APP 全部实验共用此密钥。")
        return 0
    if args.action in ("submit", "status"):
        if not KEY.is_file() or KEY.is_symlink() or KEY.stat().st_mode & 0o077:
            raise ValueError("请先运行 python3 mograde.py login。")
        key = KEY.read_text().strip()
        summary = api("status" + page, key)
        if summary["version"] != SPEC["courseVersion"]:
            raise ValueError("实验版本不一致，请下载最新作业包并保留已写代码。")
        if args.action == "status":
            status(summary)
            print(SITE + "/" + page)
            return 0
    print(SPEC["code"] + " · 正在本机测评…", flush=True)
    results = grade(SPEC, ROOT, selected, args.verbose)
    report(results, args.verbose)
    if not args.question:
        for q, group in groups.items():
            if group["optional"]:
                print(f"单独补测 {group['title']}，运行 python3 mograde.py test {q[1:]}。")
    if args.action == "submit":
        response = api(
            "submit",
            key,
            {"hw": HW, "track": "course", "version": SPEC["courseVersion"], "results": results},
        )
        if response.get("recorded") != len(results):
            raise ValueError("未确认写入，请用 status 核对。")
        print("本次结果已保存到", SITE + "/" + page + "#history")
    return int(not all(all(checks) for checks in results.values()))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, tarfile.TarError) as exc:
        print("操作未完成。" + str(exc), file=sys.stderr)
        sys.exit(2)
