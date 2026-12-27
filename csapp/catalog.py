"""Build the worker and the downloadable client's common checkpoint definitions."""

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCES = json.loads((ROOT / "handouts.json").read_text())
CATALOG = {}


def group(title, files, labels, origin="cmu"):
    pairs = [label.split(" ", 1) for label in labels]
    return {
        "title": title,
        "optional": False,
        "selectors": files.split(),
        "tests": [origin + ":" + key for key, _ in pairs],
        "labels": [label for _, label in pairs],
    }


def lab(folder, code, title, lang, *groups, revision=1):
    # Keep results across wording/client updates. Bump revision for changed criteria.
    source = SOURCES.get(folder, {})
    questions = {f"q{i}": q for i, q in enumerate(groups, 1)}
    signature = [revision, source.get("sha256"), [q["tests"] for q in groups]]
    tag = hashlib.sha256(json.dumps(signature).encode()).hexdigest()[:12]
    CATALOG["csapp-" + folder] = dict(
        code=code,
        title=title,
        lang=lang,
        folder=folder,
        course=questions,
        courseVersion=f"csapp-3e-{folder}-{tag}",
        **source,
    )


lab(
    "datalab",
    "Data Lab",
    "整数与浮点数",
    "C",
    group(
        "整数运算",
        "bits.c",
        [
            "bitXor bitXor · 按位异或",
            "tmin tmin · 最小补码整数",
            "isTmax isTmax · 判断最大补码整数",
            "allOddBits allOddBits · 检查奇数位",
            "negate negate · 相反数",
            "isAsciiDigit isAsciiDigit · 数字字符",
            "conditional conditional · 条件选择",
            "isLessOrEqual isLessOrEqual · 有符号比较",
            "logicalNeg logicalNeg · 逻辑非",
            "howManyBits howManyBits · 最少位数",
        ],
    ),
    group(
        "单精度浮点数",
        "bits.c",
        [
            "floatScale2 floatScale2 · 乘二",
            "floatFloat2Int floatFloat2Int · 转整数",
            "floatPower2 floatPower2 · 二的整数次幂",
        ],
    ),
)

lab(
    "bomblab",
    "Bomb Lab",
    "读懂机器代码",
    "x86-64",
    group("离线程序的六个阶段", "answers.txt", [f"phase{i} 第 {i} 阶段" for i in range(1, 7)]),
)

lab(
    "attacklab",
    "Attack Lab",
    "栈与内存安全",
    "x86-64",
    group("个人进度", "", [f"phase{i} 第 {i} 阶段" for i in range(1, 6)], "manual"),
)
CATALOG["csapp-attacklab"]["mode"] = "manual"

lab(
    "bounds",
    "内存安全练习",
    "缓冲区边界",
    "C",
    group(
        "在容量范围内复制字符串",
        "bounds.c",
        [
            "copy 普通字符串",
            "empty 空字符串",
            "exact 刚好容纳结束符",
            "short 容量不足时拒绝写入",
            "zero 容量为零",
            "null 空指针",
            "utf8 按字节计算容量",
            "long 较长输入与边界保护",
        ],
        "local",
    ),
)

# Keep old records addressable under their original IDs and versions.
CATALOG["csapp-bounds"]["mode"] = "archive"

lab(
    "archlab",
    "Architecture Lab",
    "Y86-64 处理器",
    "Y86-64 / HCL",
    group(
        "A · 汇编程序",
        "sim/misc/sum.ys sim/misc/rsum.ys sim/misc/copy.ys",
        ["sum sum · 链表求和", "rsum rsum · 递归求和", "copy copy · 复制与校验"],
        "local",
    ),
    group(
        "B · SEQ 扩展",
        "sim/seq/seq-full.hcl",
        ["seq-samples 标准样例", "seq-op 运算", "seq-j 跳转", "seq-c 组合冒险", "seq-h 数据冒险"],
    ),
    group(
        "C · PIPE 与 ncopy",
        "sim/pipe/ncopy.ys sim/pipe/pipe-full.hcl",
        [
            "pipe-samples 标准样例",
            "pipe-regress PIPE 回归",
            "length ncopy 长度",
            "yis YIS 正确性",
            "psim PSIM 正确性",
            "cpe 平均 CPE 达到满分线",
        ],
    ),
)

shapes = [(32, 32, 300), (64, 64, 1300), (61, 67, 2000)]
lab(
    "cachelab",
    "Cache Lab",
    "缓存模拟与矩阵转置",
    "C",
    group(
        "A · LRU 缓存模拟器",
        "csim.c",
        [
            f"trace{i} {name}.trace · ({args})"
            for i, (name, args) in enumerate(
                [
                    ("yi2", "1,1,1"),
                    ("yi", "4,2,4"),
                    ("dave", "2,1,4"),
                    ("trans", "2,1,3"),
                    ("trans", "2,2,3"),
                    ("trans", "2,4,3"),
                    ("trans", "5,1,5"),
                    ("long", "5,1,5"),
                ],
                1,
            )
        ],
    ),
    group(
        "B · 矩阵转置",
        "trans.c",
        [
            test
            for m, n, limit in shapes
            for test in (f"correct{m} {m} × {n} · 正确性", f"misses{m} {m} × {n} · 缺失次数 ≤ {limit}")
        ],
    ),
)

lab(
    "perflab",
    "Performance Lab",
    "图像旋转与平滑",
    "C",
    group("图像结果", "kernels.c", ["rotate rotate · 逆时针旋转", "smooth smooth · 邻域平均"]),
    group(
        "旧版 · 本机提速记录",
        "kernels.c",
        ["rotate-speed rotate · 至少快 10%", "smooth-speed smooth · 至少快 10%"],
        "local",
    ),
)

traces = [
    "读到 EOF 后退出",
    "quit",
    "前台作业",
    "后台作业",
    "jobs",
    "转发 SIGINT",
    "只中断前台作业",
    "只暂停前台作业",
    "bg",
    "fg",
    "中断整个前台进程组",
    "暂停整个前台进程组",
    "恢复整个进程组",
    "错误处理",
    "综合场景",
    "其他进程发来的信号",
]
lab(
    "shlab",
    "Shell Lab",
    "作业控制与信号",
    "C",
    *[
        group(title, "tsh.c", [f"trace{i:02} trace{i:02} · {traces[i - 1]}" for i in range(a, b + 1)])
        for title, a, b in [
            ("启动与内建命令", 1, 5),
            ("信号与切换作业", 6, 10),
            ("进程组与错误处理", 11, 16),
        ]
    ],
)

lab(
    "malloclab",
    "Malloc Lab",
    "动态内存分配",
    "C",
    group("公开请求序列", "mm.c", ["short1 short1-bal.rep", "short2 short2-bal.rep"]),
    group(
        "分配器边界检查",
        "mm.c",
        [
            "layout 对齐与互不重叠",
            "reuse 反复分配和释放",
            "grow 扩容保留数据",
            "shrink 缩容保留数据",
            "null 空指针重新分配",
            "zero 缩到零并释放",
            "merge 相邻空闲块复用",
            "mixed 交错分配与释放",
        ],
        "local",
    ),
)

lab(
    "proxylab",
    "Proxy Lab",
    "HTTP 代理",
    "C",
    group(
        "A · 转发请求",
        "proxy.c",
        [
            f"file{i} {name}"
            for i, name in enumerate(["home.html", "csapp.c", "tiny.c", "godzilla.jpg", "tiny"], 1)
        ],
    ),
    group("B · 并发处理", "proxy.c", ["concurrency 慢连接期间仍可处理请求"]),
    group("C · 缓存", "proxy.c", ["cache 源站关闭后命中缓存"]),
)

# Supplemental checks never change the primary public-test totals. The old
# perflab q2 is retained only for earlier clients and their historical records.
CATALOG["csapp-archlab"]["course"]["q1"]["optional"] = True
CATALOG["csapp-malloclab"]["course"]["q2"]["optional"] = True
CATALOG["csapp-perflab"]["course"]["q2"].update(optional=True, archived=True)


if __name__ == "__main__":
    dest = ROOT / "catalog.json"
    text = json.dumps(CATALOG, ensure_ascii=False, indent=2) + "\n"
    if "--check" in sys.argv:
        if dest.read_text(encoding="utf-8") != text:
            sys.exit("请运行 python3 csapp/catalog.py 更新清单")
    else:
        dest.write_text(text, encoding="utf-8")
