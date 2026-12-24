"""Compare known tree shapes, root-to-leaf paths and recursive balance."""
from mograde_cases import register

case = register(globals(), 'lab05')


def sprout(m, n, leaves):
    T = m.Tree
    src = T(n, [T(2), T(3, [T(n)])])
    branch = lambda x: T(x, [T(a) for a in leaves])
    assert m.sprout_leaves(src, leaves[:]) == T(n, [branch(2), T(3, [branch(n)])])


def path(m, n, total):
    T = m.Tree
    src = T(n, [T(2), T(3, [T(n), T(7)])])
    assert m.pathsum(src, total) == (total in {n+2, n+3+n, n+10})


def prune(m, n, vals):
    T = m.Tree
    src = T(n, [T(n), T(3, [T(n), T(7)])])
    keep = lambda xs: [T(x) for x in xs if x not in vals]
    assert m.prune_leaves(src, vals) == T(n, keep([n])+[T(3, keep([n,7]))])


def single(m, n):
    assert m.prune_leaves(m.Tree(n), (n,)) is None


def balance(m, n, offset):
    T = m.Tree
    src = T(1, [T(2*n+3), T(3, [T(n+offset), T(n-offset)])])
    assert m.sum_tree(src) == 4*n+7
    assert m.balanced(src) == (offset == 0)
    assert not m.balanced(T(n, [T(n), T(n+1)]))


for n in range(1, 11):
    for leaves in ([1], [1, 1], [2, 4, 3]):
        case(1, f'深浅不同的叶子 · 根 {n} · 新标签 {leaves}', sprout, n, leaves)
    for target in sorted({n, n+1, n+2, n+3, n+10, 2*n+3, 2*n+4}):
        case(2, f'路径必须到叶子 · 根 {n} · 目标 {target}', path, n, target)
    for vals in ((3,), (7,), (n,3,7), (99,)):
        case(3, f'只剪一轮 · 根 {n} · 删除 {vals}', prune, n, vals)
    case(3, f'剪掉唯一的叶子 · {n}', single, n)
    for d in (0, 1, 2):
        case(4, f'分支和相同 · 子树标签 {n+d} 和 {n-d}', balance, n, d)
