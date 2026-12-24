"""Check linked lists by structure, including unchanged inputs."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations, product
from mograde_cases import register

case = register(globals(), 'lab04')


def link(m, items):
    tail = ()
    for value in reversed(items):
        tail = m.Link(value, tail)
    return tail


def change(m, seq, old):
    s = link(m, seq)
    assert m.change(s, old, 8) == link(m, [8 if x == old else x for x in seq])
    assert s == link(m, seq)


def omit(m, seq, i):
    s = link(m, seq)
    assert m.without(s, i) == link(m, seq[:i] + seq[i+1:])
    assert s == link(m, seq)


def alternate(m, seq):
    buf = StringIO()
    with redirect_stdout(buf):
        m.print_every_other(link(m, seq))
    assert buf.getvalue().splitlines() == list(map(str, seq[::2]))


def digits(m, n):
    assert m.store_digits(n) == link(m, list(map(int, str(n))))


def count(m, seq, total):
    possible = product(*(range(total//x+1) for x in seq))
    expected = sum(sum(x*k for x,k in zip(seq, counts)) == total for counts in possible)
    assert m.linked_sum(link(m, seq), total) == expected


def best(m, seq):
    starts = range(len(seq)-1)
    expected = max(sum(seq[i]+seq[i+1] for i in choice)
                   for n in range(len(seq)//2+1) for choice in combinations(starts, n)
                   if all(j-i >= 3 for i,j in zip(choice, choice[1:])))
    assert m.max_pair_sum(link(m, seq)) == expected


for n in range(11):
    for seed in (1, 4):
        if n == 0 and seed == 4:
            continue
        seq = [(i*i+seed)%5+1 for i in range(n)]
        label = str(seq)
        case(2, f'替换但保留原链 · {label}', change, seq, 2)
        for i in sorted({0, n//2, n, n+2}):
            case(3, f'去掉下标 {i} · {label}', omit, seq, i)
        case(4, f'隔项输出 · {label}', alternate, seq)
        if n:
            case(7, f'配对间隔 · {label}', best, seq)
for n in (1, 8, 10, 11, 70, 99, 101, 199, 222, 900, 9009, 9060, 10101, 92000,
          12345, 111111, 9880010, 12234432, 999999999, 10000000001):
    case(5, f'存入数字 · {n}', digits, n)
for seq in ([2], [1, 4], [2, 3, 5], [5, 3, 2]):
    for total in range(1, 12):
        case(6, f'用 {seq} 凑 {total}', count, seq, total)
