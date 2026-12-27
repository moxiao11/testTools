"""Build both RISC-V catalogs from the pinned upstream grading entry points.

Run with --archives DIR where DIR holds the verified archives in pins.json.
The blog release script has a --fetch option to populate this cache.
"""

import argparse
import ast
import hashlib
import json
import re
import tarfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
PINS = json.loads((BASE / "pins.json").read_text())
LABS = {
    "util": (
        "Unix 实用程序",
        [
            ("sleep", "缺少参数|按时返回|调用内核休眠"),
            ("pingpong", "父子进程双向传递"),
            ("primes", "用管道筛出素数"),
            ("find", "当前目录|递归子目录"),
            ("xargs", "按行追加参数"),
        ],
    ),
    "syscall": (
        "系统调用",
        [
            ("trace", "只跟踪 read|跟踪全部调用|空掩码|子进程继承"),
            ("sysinfo", "空闲内存与进程数"),
        ],
    ),
    "pgtbl": (
        "页表",
        [
            ("用户页表", "快速读取进程号|查询访问位|页表打印"),
            ("书面题与回归", "答案文件格式|用户程序回归"),
        ],
    ),
    "traps": (
        "陷阱与定时回调",
        [
            ("调用栈", "答案文件格式|内核调用栈"),
            ("定时回调", "触发回调|恢复现场|避免回调重入"),
            ("回归", "用户程序回归"),
        ],
    ),
    "cow": (
        "写时复制",
        [
            ("写时复制", "大块内存|多进程写入|内核写回"),
            ("回归", "内核读取用户数据|内核写入用户页|用户程序回归"),
        ],
    ),
    "thread": (
        "多线程",
        [
            ("用户级线程", "轮流调度|答案文件格式"),
            ("并发哈希表", "没有丢键|并行性能"),
            ("屏障", "多轮同步"),
        ],
    ),
    "net": ("网卡驱动", [("E1000", "收发数据|单进程收发|多进程收发|DNS 解析")]),
    "lock": (
        "锁与并行",
        [
            ("内存分配器", "锁竞争|内存使用|大规模分配"),
            ("块缓存", "不同块并行|重复读写"),
            ("回归", "用户程序回归"),
        ],
    ),
    "fs": (
        "文件系统",
        [
            ("大文件", "二级间接块"),
            ("符号链接", "链接跟随与环路|并发创建和删除"),
            ("回归", "用户程序回归"),
        ],
    ),
    "mmap": (
        "内存映射文件",
        [
            ("映射与读写", "读取文件|私有映射|只读保护|共享写回|修改页"),
            ("解除映射与继承", "未映射区|两个文件|子进程继承"),
            ("回归", "用户程序回归"),
        ],
    ),
}

BERKELEY_LABS = [
    ("Git 与开发环境", [("合并两个版本", "3 的倍数|5 的倍数|15 的倍数|其他整数", True)]),
    ("C 语言基础", [("程序输出", "Hello 61C|两级指针|字节数组|指针步长|字符串|结构体", True)]),
    (
        "调试 C 程序",
        [
            ("调试与内存", "原课断言|向量读写|向量内存检查|二级指针内存检查"),
            ("编译诊断", "课程名称与编号", True),
        ],
    ),
    (
        "RISC-V 与 Venus",
        [
            ("Memcheck", "无非法访问和泄漏"),
            ("查表函数", "f(−3)|f(−2)|f(−1)|f(0)|f(1)|f(2)|f(3)"),
            ("阶乘选做", "0!|3!|7!|8!", True),
        ],
    ),
    ("调用约定", [("保存寄存器", "函数结果与调用约定|递归调用与 s 寄存器|递归调用与临时寄存器")]),
    ("组合逻辑与时序电路", [("电路", "子电路|累加器|循环右移")]),
    ("处理器与流水线", [("电路", "立即数生成|无符号比较|流水线|电路调试")]),
    ("SIMD 与 OpenMP", [("向量化", "SIMD 与展开版本"), ("线程并行", "三种并行点积")]),
]
HW = [
    ("数的表示", "补码|符号扩展|无符号溢出|取反加一|可表示范围"),
    ("C 语言", "指针步长|数组下标|字符串长度|终止符|结构体对齐"),
    ("内存与浮点数", "分配空间|地址偏移|符号位|阶码|尾数"),
    ("RISC-V 指令", "立即数|加载偏移|逻辑右移|算术右移|跳转链接"),
    ("程序装载与同步电路", "指令体积|分支偏移|组合逻辑|最短周期|最高频率"),
    ("单周期数据通路", "目的寄存器|操作数|写回|存储地址|关键路径"),
    ("五级流水线", "填充与排空|转发|加载使用|控制冒险|平均 CPI"),
    ("性能与缓存", "块内偏移|组索引|标记|缺失次数|平均访问时间"),
    ("并行计算", "向量宽度|余数处理|理想加速|并行上限|归约层数"),
    ("虚拟内存", "页内偏移|虚拟页号|物理地址|页表大小|TLB 覆盖范围"),
]
P4 = [
    "tiny",
    "small",
    "large",
    "ag_random",
    "ag_increasing",
    "ag_decreasing",
    "ag_big_and_small",
    "ag_edge_1d",
    "ag_edge_1d_matrix_b",
    "ag_edge_1x1",
    "ag_edge_1x1_matrix_b",
]


def extract(cache, info, name):
    path = cache / info["file"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != info["sha256"]:
        raise ValueError(f"archive mismatch: {path}")
    with tarfile.open(path) as tar:
        key = next(m for m in tar if m.name == name or m.name.partition("/")[2] == name)
        return tar.extractfile(key).read().decode()


def group(title, tests, labels, source="61c", **details):
    if not len(tests) == len(labels) > 0 or len(set(tests)) != len(tests):
        raise ValueError(title)
    return dict(
        title=title,
        optional=source == "local",
        tests=[source + ":" + t for t in tests],
        labels=labels,
        selectors=[title],
        **details,
    )


def basic(rows):
    out = []
    for title, labels, *op in rows:
        labels = labels.split("|")
        out.append(group(title, labels, labels, "local" if op else "61c"))
    return out


def add(out, uid, code, title, lang, groups):
    course = {f"q{i}": row for i, row in enumerate(groups, 1)}
    # UI labels are editable. Bump schema when meanings or grading inputs change.
    slug = uid.split("-", 1)[1]
    if uid.startswith("6s081-"):
        snapshot = PINS["mit"][slug]["commit"]
    elif slug.startswith("hw"):
        snapshot = "practice-1"
    else:
        repo = "proj4" if slug == "lab08" else "lab" if slug.startswith("lab") else slug
        snapshot = PINS["berkeley"][repo]["commit"]
    version = json.dumps(
        [1, uid, snapshot, [[g["tests"], g.get("points")] for g in groups]], ensure_ascii=False
    )
    digest = hashlib.sha256(version.encode()).hexdigest()[:14]
    out[uid] = {
        "code": code,
        "title": title,
        "lang": lang,
        "course": course,
        "courseVersion": f"{uid}-{digest}",
    }


def catalog(cache):
    out = {}
    for i, (lab, (title, groups)) in enumerate(LABS.items(), 1):
        src = extract(cache, PINS["mit"][lab], "grade-lab-" + lab)
        suite = [
            (int(p), t) for p, t in re.findall(r'^@test\((\d+), "([^"]+)"', src, re.MULTILINE) if int(p)
        ]
        parts = []
        for heading, desc in [*groups, ("用时", "time.txt 格式")]:
            labels = desc.split("|")
            selected, suite = suite[: len(labels)], suite[len(labels) :]
            parts.append(
                group(
                    heading,
                    [t for p, t in selected],
                    [f"{label} · {t}" for label, (_, t) in zip(labels, selected)],
                    "mit",
                    points=[p for p, t in selected],
                )
            )
        assert not suite and parts[-1]["tests"] == ["mit:time"]
        add(out, "6s081-" + lab, f"Lab {i:02d}", title, "xv6", parts)
    for i, (title, labels) in enumerate(HW, 1):
        add(out, f"cs61c-hw{i:02d}", f"HW {i:02d}", title, "自测", basic([("课后自测", labels, True)]))
    for i, (title, rows) in enumerate(BERKELEY_LABS):
        lang = ["Git", "C", "C", "RISC-V", "RISC-V", "Logisim", "Logisim", "C"][i]
        add(out, f"cs61c-lab{i:02d}", f"Lab {i:02d}", title, lang, basic(rows))
    labels = [
        "微型",
        "小矩阵",
        "大矩阵",
        "随机",
        "递增",
        "递减",
        "大小混合",
        "一维",
        "一维核",
        "单元素",
        "单元素核",
    ]
    add(
        out,
        "cs61c-lab08",
        "Lab 08",
        "61kaChow 卷积",
        "C",
        [group(task, P4, labels, "local") for task in ["基础卷积", "并行卷积"]],
    )
    src = extract(cache, PINS["berkeley"]["proj1"], "Makefile")
    cases = re.findall(
        r"\b\d\d-[\w-]+",
        "\n".join(
            line for line in src.splitlines() if line.startswith(("SHORTER_TESTS =", "LONGER_TESTS ="))
        ),
    )
    assert len(cases) == 21
    cases += ["22-nonexistent-input-file"]
    add(
        out,
        "cs61c-proj1",
        "Project 1",
        "Snek 贪吃蛇",
        "C",
        [
            group("单元测试", ["unit-tests"], ["任务 1、3 至 6 的完整测试组"]),
            group("内存释放", ["free_game"], ["释放棋盘和蛇的全部内存"]),
            group("集成测试", cases, cases),
        ],
    )
    src = extract(cache, PINS["berkeley"]["proj2"], "unittests.py")
    cases = [
        (c.name, t.name)
        for c in ast.parse(src).body
        if isinstance(c, ast.ClassDef)
        for t in c.body
        if isinstance(t, ast.FunctionDef) and t.name.startswith("test_")
    ]
    parts = []
    for name, classes in [
        ("向量运算", "Abs Relu Argmax Dot"),
        ("矩阵与分类", "Matmul ReadMatrix WriteMatrix Classify Chain"),
    ]:
        names = ["Test" + v for v in classes.split()]
        ids = [c + "." + t for c, t in cases if c in names]
        parts.append(group(name, ids, [v.split(".test_")[-1] for v in ids], classes=names))
    assert len(cases) == sum(len(p["tests"]) for p in parts) == 46
    parts.append(
        group(
            "测试覆盖率",
            ["abs_loss", "squared_loss", "zero_one_loss", "initialize_zero"],
            ["绝对误差", "平方误差", "零一误差", "数组初始化"],
        )
    )
    add(out, "cs61c-proj2", "Project 2", "CS61Classify", "RISC-V", parts)
    archive = PINS["berkeley"]["proj3"]
    extract(cache, archive, "tools/run_test.py")  # Verify the snapshot before enumerating fixtures.
    with tarfile.open(cache / archive["file"]) as tar:
        circuits = sorted(
            m.name.partition("/")[2]
            for m in tar
            if m.isfile()
            and re.fullmatch(r"[^/]+/tests/(?:unit|integration)-[^/]+/[^/]+[.]circ", m.name)
        )
    assert len(circuits) == 41
    parts = []
    for key, heading in [("part_a", "A · 单周期"), ("part_b", "B · 两级流水线")]:
        tests = [
            t
            for t in circuits
            if (t.split("/")[1] in {"unit-alu", "unit-regfile", "integration-addi"}) == (key == "part_a")
        ]
        parts.append(group(heading, tests, [Path(t).stem for t in tests]))
    add(out, "cs61c-proj3", "Project 3", "CS61CPU 处理器", "Logisim", parts)
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--archives", type=Path, required=True)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = catalog(args.archives)
    target = BASE / "catalog.json"
    rendered = json.dumps(result, ensure_ascii=False, indent=2) + "\n"
    if args.check:
        if target.read_text() != rendered:
            raise SystemExit("catalog.json is out of date")
    else:
        target.write_text(rendered, encoding="utf-8")
    for uid, row in result.items():
        print(uid, [(len(g["tests"]), g["optional"]) for g in row["course"].values()])
