"""MoGrade 自编用例。每项依次写明检查点、延迟执行的作业调用和参考结果。

更新用例时递增对应版本，运行 python3 public/mograde_extra.py > worker/extra.json。
生成基准时只依赖 NumPy，不导入学生代码。
"""
import json
import os
from pathlib import Path
import sys

import numpy as np

VERSIONS = {f"hw{n}": f"hw{n}-extra-v1" for n in range(5)}


def f32(values):
    return np.asarray(values, dtype=np.float32)


def hw0(ml):
    def loss(z, y):
        return ml.softmax_loss(f32(z), np.array(y, dtype=np.uint8))

    def step(x, labels, theta, lr, batch):
        weights = f32(theta)
        ml.softmax_regression_epoch(f32(x), np.array(labels, dtype=np.uint8),
                                    weights, lr=lr, batch=batch)
        return weights

    return {
        "add": ("加法与广播", [
            ("异号小数相加", lambda: ml.add(-2.5, 0.75), -1.75),
            ("向量加标量", lambda: ml.add(f32([-3, 0, 1]), 2), [-1, 2, 3]),
            ("列向量与行向量广播", lambda: ml.add(f32([[1], [-1]]), f32([1, 3, 5])),
             [[2, 4, 6], [0, 2, 4]]),
        ]),
        "softmax_loss": ("Softmax 损失", [
            ("三类得分完全相同", lambda: loss([[0, 0, 0]], [2]), np.log(3)),
            ("整行平移不改变损失", lambda: loss([[2, 1], [-4, -5]], [0, 0]), np.log1p(np.exp(-1))),
            ("按样本取标签并求平均", lambda: loss([[1, 0], [0, 0], [0, 1]], [1, 1, 1]),
             (np.log1p(np.exp(1)) + np.log(2) + np.log1p(np.exp(-1))) / 3),
        ]),
        "softmax_regression_epoch": ("SGD 原地更新", [
            ("单样本更新原权重", lambda: step([[2]], [1], [[0, 0]], 0.5, 1), [[-0.5, 0.5]]),
            ("不足一批时按实际样本数求均值", lambda: step([[1], [2]], [0, 0], [[0, 0]], 0.4, 8),
             [[0.3, -0.3]]),
            ("保留最后一个不完整批次",
             lambda: step([[1, 0], [1, 0], [0, 2]], [0, 1, 1], [[0, 0], [0, 0]], 0.2, 2),
             [[0, 0], [-0.2, 0.2]]),
        ]),
    }


def hw1(ndl):
    def tensor(x):
        return ndl.Tensor(f32(x))

    def topo(mode):
        a, b = tensor([1]), tensor([2])
        shared = a + b
        left, right = shared * a, shared + b
        nodes, roots = {
            "shared": ([a, b, shared, left, right], [left, right]),
            "repeat": ([a, b, shared], [shared, shared]),
            "single": ([a], [a]),
        }[mode]
        order = ndl.autograd.find_topo_sort(roots)
        pos = {id(x): i for i, x in enumerate(order)}
        # Independent branches can have multiple valid topological orders.
        return [len(order), len(pos), int(set(pos) == set(map(id, nodes))),
                int(all(pos[id(y)] < pos[id(x)] for x in order for y in x.inputs))]

    def grad(fn):
        x = tensor([[-2, 0, 3]])
        ndl.summation(fn(x)).backward()
        return x.grad.numpy()

    return {
        "forward": ("张量形状与轴", [
            ("交换首尾两轴", lambda: ndl.transpose(tensor([[[1, 2]], [[3, 4]]]), (0, 2)).numpy(),
             [[[1, 3]], [[2, 4]]]),
            ("沿中间轴求和", lambda: ndl.summation(tensor([[[1, 2], [3, 4]]]), axes=(1,)).numpy(),
             [[4, 6]]),
            ("单列广播到三列", lambda: ndl.broadcast_to(tensor([[2], [-3]]), (2, 3)).numpy(),
             [[2, 2, 2], [-3, -3, -3]]),
        ]),
        "topo_sort": ("计算图拓扑排序", [
            ("单个叶子节点", lambda: topo("single"), [1, 1, 1, 1]),
            ("重复的输出节点只访问一次", lambda: topo("repeat"), [3, 3, 1, 1]),
            ("多个输出共享中间节点", lambda: topo("shared"), [5, 5, 1, 1]),
        ]),
        "compute_gradient": ("反向传播与梯度累加", [
            ("同一个变量作为两个输入", lambda: grad(lambda x: x * x), [[-4, 0, 6]]),
            ("平方项和线性项共用输入", lambda: grad(lambda x: x * x + x), [[-3, 1, 7]]),
            ("广播后梯度沿扩展维度求和", lambda: grad(lambda x: ndl.broadcast_to(x, (4, 3))),
             [[4, 4, 4]]),
        ]),
    }


def hw2(ndl):
    def logsum(x, axes):
        return ndl.ops.logsumexp(ndl.Tensor(f32(x)), axes=axes).numpy()

    def flatten(shape):
        x = np.arange(np.prod(shape), dtype=np.float32).reshape(shape)
        return ndl.nn.Flatten()(ndl.Tensor(x)).numpy()

    def image():
        return np.arange(12, dtype=np.float32).reshape(2, 3, 2)

    return {
        "op_logsumexp": ("LogSumExp 数值稳定性", [
            ("大正数不溢出", lambda: logsum([[1000, 1000]], (1,)), [1000 + np.log(2)]),
            ("大负数不下溢", lambda: logsum([[-1000, -1001], [-900, -900]], (1,)),
             [-1000 + np.log1p(np.exp(-1)), -900 + np.log(2)]),
            ("同时归约两个不相邻的轴",
             lambda: logsum([[[0, 0], [2, 2]], [[0, 0], [2, 2]]], (0, 2)),
             [np.log(4), 2 + np.log(4)]),
        ]),
        "nn_flatten": ("Flatten 保留批次维度", [
            ("单样本保留首维", lambda: flatten((1, 2, 2)), [[0, 1, 2, 3]]),
            ("二维输入保持形状", lambda: flatten((2, 2)), [[0, 1], [2, 3]]),
            ("四维输入逐样本展平", lambda: flatten((2, 1, 2, 2)),
             [[0, 1, 2, 3], [4, 5, 6, 7]]),
        ]),
        "transforms": ("图像变换的边界参数", [
            ("翻转概率为 0", lambda: ndl.data.RandomFlipHorizontal(p=0)(image()), image()),
            ("翻转概率为 1，仅反转宽度", lambda: ndl.data.RandomFlipHorizontal(p=1)(image()),
             image()[:, ::-1, :]),
            ("裁剪填充量为 0", lambda: ndl.data.RandomCrop(padding=0)(image()), image()),
        ]),
    }


def hw3(ndl):
    def array(x):
        nd = ndl.backend_ndarray
        return nd.array(f32(x), device=nd.cpu())

    def view(fn):
        original = array([[1, 2, 3], [4, 5, 6]])
        result = fn(original)
        if result._handle is not original._handle:
            raise ValueError("视图应与原数组共用底层存储")
        return result.numpy()

    def product(a, b):
        return (array(a) @ array(b)).numpy()

    return {
        "views": ("视图与内存共享", [
            ("重塑为非方阵", lambda: view(lambda a: a.reshape((3, 2))), [[1, 2], [3, 4], [5, 6]]),
            ("重排维度不复制", lambda: view(lambda a: a.permute((1, 0))), [[1, 4], [2, 5], [3, 6]]),
            ("负下标与跨列切片保留维度", lambda: view(lambda a: a[-1, ::2]), [[4, 6]]),
        ]),
        "reductions": ("CPU 归约", [
            ("全负数取最大值", lambda: array([[-2, -6], [-8, -3]]).max(axis=1).numpy(), [-2, -3]),
            ("列求和并保留维度", lambda: array([[1, 2, 3], [-1, 4, 2]]).sum(axis=0, keepdims=True).numpy(),
             [[0, 6, 5]]),
            ("非连续视图按行求和",
             lambda: array([[1, 2, 3], [4, 5, 6]]).permute((1, 0)).sum(axis=1).numpy(), [5, 7, 9]),
        ]),
        "matmul": ("CPU 矩阵乘法", [
            ("一行乘一列", lambda: product([[2, 0, -1]], [[1], [2], [5]]), [[-3]]),
            ("一列乘一行", lambda: product([[2], [-1]], [[3, 0, 1]]), [[6, 0, 2], [-3, 0, -1]]),
            ("非方阵混合正负数", lambda: product([[1, -2, 3], [0, 1, 4]], [[1, 2], [3, 4], [5, 6]]),
             [[10, 12], [23, 28]]),
        ]),
    }


def hw4(ndl):
    def array():
        nd = ndl.backend_ndarray
        return nd.array(f32([[1, 2, 3], [4, 5, 6]]), device=nd.cpu())

    def dictionary():
        d = ndl.data.Dictionary()
        ids = [d.add_word(w) for w in ("a", "b", "a", "<eos>", "b")]
        return ids + [len(d)]

    def batches(size):
        return ndl.data.batchify(list(range(size)), 2, device=ndl.cpu(), dtype="float32")

    return {
        "pad": ("非对称零填充", [
            ("零填充量保持原样", lambda: array().pad(((0, 0), (0, 0))).numpy(), [[1, 2, 3], [4, 5, 6]]),
            ("仅填充上方和右侧", lambda: array().pad(((1, 0), (0, 1))).numpy(),
             [[0, 0, 0, 0], [1, 2, 3, 0], [4, 5, 6, 0]]),
            ("左侧填充两列", lambda: array().pad(((0, 0), (2, 0))).numpy(),
             [[0, 0, 1, 2, 3], [0, 0, 4, 5, 6]]),
        ]),
        "flip": ("翻转与偏移量", [
            ("只翻转行", lambda: array().flip((0,)).numpy(), [[4, 5, 6], [1, 2, 3]]),
            ("行列同时翻转", lambda: array().flip((0, 1)).numpy(), [[6, 5, 4], [3, 2, 1]]),
            ("切片后翻转列", lambda: array()[:, 1:].flip((1,)).numpy(), [[3, 2], [6, 5]]),
        ]),
        "ptb": ("词典与序列分批", [
            ("重复词复用编号", dictionary, [0, 1, 0, 2, 1, 3]),
            ("序列按列连续排列", lambda: batches(6), [[0, 3], [1, 4], [2, 5]]),
            ("分批前去掉余数", lambda: batches(9), [[0, 4], [1, 5], [2, 6], [3, 7]]),
        ]),
    }


SUITES = {"hw0": hw0, "hw1": hw1, "hw2": hw2, "hw3": hw3, "hw4": hw4}


def load(hw):
    path = Path("tests/test_simple_ml.py" if hw == "hw0" else f"tests/{hw}")
    if not path.exists():
        raise ValueError(f"请在 {hw.upper()} 作业根目录运行，未找到 {path}。")
    sys.path[:0] = [str(Path(d).resolve()) for d in ("src", "python", "apps")]
    if hw == "hw0":
        import simple_ml as student
    else:
        if hw in ("hw3", "hw4"):
            os.environ["NEEDLE_BACKEND"] = "nd"
        import needle as student
        if hw in ("hw3", "hw4") and not student.backend_ndarray.cpu().enabled():
            raise ValueError("请先执行 make 编译 CPU 后端，再运行加测。")
    return SUITES[hw](student)


def run(cases):
    values = []
    for label, invoke, expected in cases:
        try:
            actual = np.asarray(invoke())
            if actual.dtype.kind not in "iuf" or not np.isfinite(actual).all():
                raise ValueError("返回值须为有限数值")
            if actual.shape != np.shape(expected):
                raise ValueError(f"形状应为 {np.shape(expected)}，实际为 {actual.shape}")
            values.append(actual.astype(float).tolist())
        except Exception as exc:
            reason = "尚未实现" if isinstance(exc, NotImplementedError) else str(exc)[:160]
            print(f"  {label} · {type(exc).__name__} {reason}")
            values.append(None)
    return values


def catalog():
    result = {}
    for hw, factory in SUITES.items():
        groups = {}
        for problem, (title, cases) in factory(None).items():
            groups[problem] = {"title": title, "cases": [
                {"name": name, "expected": np.asarray(expected).tolist()}
                for name, _, expected in cases
            ]}
        result[hw] = {"version": VERSIONS[hw], "groups": groups}
    return result


if __name__ == "__main__":
    print(json.dumps(catalog(), ensure_ascii=False, allow_nan=False, indent=2))
