"""Check iterator consumption, infinite prefixes and square decompositions."""
import sys
from itertools import count, islice
from math import isqrt
from mograde_cases import register

case = register(globals(), 'lab07')


def occurrences(m, n, x):
    seq = [i%3 for i in range(n)]
    it = iter(seq + [99, 100])
    assert m.count_occurrences(it, n, x) == seq.count(x)
    assert next(it) == 99


def first_run(m, k, x):
    it = iter([1]*(k-1) + [0] + [x]*k + [8]*k)
    assert m.repeated(it, k) == x
    assert next(it) == 8


def hail(m, n):
    gen = m.hailstone(n)
    for _ in range(48):
        assert next(gen) == n
        n = n//2 if n%2 == 0 else 3*n+1


def merge(m, a, b):
    expected = sorted(set(range(1, 300, a)) | set(range(2, 300, b)))[:32]
    # The untouched starter has a busy loop. Stop a stalled merge on every platform.
    previous = sys.gettrace()
    remaining = 25000

    def guard(frame, event, arg):
        nonlocal remaining
        if frame.f_code is m.merge.__code__ and event == 'line':
            remaining -= 1
            if not remaining:
                raise AssertionError('merge 长时间没有产生足够的结果，请检查循环和 yield。')
        return guard

    try:
        sys.settrace(guard)
        result = list(islice(m.merge(count(1,a), count(2,b)), 32))
    finally:
        sys.settrace(previous)
    assert result == expected


def parts(m, total, k):
    expected = [[] for _ in range(total+1)]
    expected[0] = [[]]
    for i in range(k, isqrt(total)+1):
        sq = i*i
        for n in range(sq, total+1):
            expected[n].extend([sq]+p for p in expected[n-sq])
    result = list(m.squares(total,k))
    assert sorted(result) == sorted(expected[total])


for n in range(1, 13):
    for x in (0, 1, 4):
        case(2, f'只读 {n} 项 · 目标 {x}', occurrences, n, x)
for k in range(2, 9):
    for x in (2, 5, 7):
        case(3, f'首次连续 {k} 个 {x}', first_run, k, x)
for n in range(1, 29):
    case(4, f'前 48 项 · 起点 {n}', hail, n)
    for k in (1, 2, 3):
        case(6, f'平方分拆 · 总和 {n} · 最小项 {k*k}', parts, n, k)
for a in range(1, 7):
    for b in (1, 2, 3, 5, 7):
        case(5, f'去重合并 · 步长 {a} 和 {b}', merge, a, b)
