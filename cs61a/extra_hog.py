"""Use controlled dice, scores and callbacks to isolate Hog edge cases."""
from itertools import cycle, islice
from math import isclose
from mograde_cases import register

case = register(globals(), 'hog')


def rolls(m, values):
    die = iter([*values, 6])
    assert m.roll_dice(len(values), die.__next__) == (1 if 1 in values else sum(values))
    assert next(die) == 6


def brawl(m, a, b, expected):
    assert m.boar_brawl(a,b) == expected


def turn(m, a, b, expected):
    def unused():
        raise AssertionError('选择零骰时不应该掷骰子')
    assert m.take_turn(0, a, b, unused) == expected
    assert m.take_turn(2, a, b, m.make_test_dice(3, 4)) == 7


def update(m, n, factors, after):
    assert m.num_factors(n) == factors
    assert m.sus_points(n) == after
    assert m.sus_update(1, n-1, 22, m.make_test_dice(1)) == after


def finish(m, goal, near):
    calls = []
    def strategy(a, b):
        calls.append((a,b))
        assert len(calls) <= 2
        return 2
    def add(k, a, b, dice):
        return a+k
    start = goal-1 if near else goal-3
    result = m.play(strategy, strategy, add, start, goal-1, goal=goal)
    assert result == ((goal+1, goal-1) if near else (goal-1, goal+1))
    assert calls == ([(start, goal-1)] if near else [(start, goal-1), (goal-1, goal-1)])


def fixed(m, n, score):
    assert m.always_roll(n)(score, 99-score) == n


def detect(m, goal, first):
    assert m.is_always_roll(lambda a,b: 3, goal)
    assert not m.is_always_roll(lambda a,b: int((a,b)==(first,goal-1)), goal)


def means(m, n):
    values = iter(range(2*n))
    fn = m.make_averaged(lambda a,b: a*next(values)+b, n)
    assert isclose(fn(3, 7), 3*(n-1)/2+7)
    assert isclose(fn(1, 3), (3*n-1)/2+3)


def maximum(m, values, repeats):
    # Use whole cycles for every experiment; ties go to the lower roll count.
    totals = []
    for n in range(1,11):
        source = cycle(values)
        trials = [list(islice(source,n)) for _ in range(repeats)]
        totals.append(sum(1 if 1 in row else sum(row) for row in trials))
    assert m.max_scoring_num_rolls(m.make_test_dice(*values), repeats) == totals.index(max(totals))+1


def decision(m, name, a, b, gain, threshold):
    assert getattr(m,name)(a,b,threshold,4) == (0 if gain>=threshold else 4)


def final(m, a, b):
    value = m.final_strategy(a,b)
    assert type(value) is int and 0 <= value <= 10


for n in range(1,11):
    for pos in sorted({-1,0,n//2,n-1}):
        values = [1 if i==pos else 2+i%5 for i in range(n)]
        case(1, f'耗尽本轮骰子 · {values}', rolls, values)
for a,b in [(0,0),(3,6),(30,9),(14,40),(98,82),(41,93),(72,7),(25,99),(89,11),(99,99),
            (5,23),(10,10),(8,35),(13,70),(18,1),(95,77),(7,56),(67,3),(1,90),(42,60)]:
    gain = max(1,3*abs(a%10-b//10))
    case(2, f'比分 {a} 对 {b}', brawl, a, b, gain)
    case(3, f'零骰与两骰 · {a} 对 {b}', turn, a, b, gain)
    score = a+gain
    if sum(score%d==0 for d in range(1,score+1)) in (3,4):
        score = next(v for v in range(score+1, 250) if all(v%d for d in range(2,v)))
    for q, name, change in [(10,'boar_strategy',gain),(11,'sus_strategy',score-a)]:
        for threshold in (change, change+1):
            case(q, f'比分 {a} 对 {b} · 阈值 {threshold}', decision, name, a, b, change, threshold)
    case(12, f'返回值范围 · 比分 {a} 对 {b}', final, a, b)
for n in range(2, 73):
    count = sum(n%i==0 for i in range(1,n+1))
    after = next(x for x in range(n+1,100) if all(x%i for i in range(2,x))) if count in (3,4) else n
    case(4, f'因数个数与更新 · {n}', update, n, count, after)
for goal in range(4,14):
    for near in (True,False):
        case(5, f'目标 {goal} · 玩家 {0 if near else 1} 先达到', finish, goal, near)
    for first in (0,goal-1):
        case(7, f'只有 ({first}, {goal-1}) 改变选择', detect, goal, first)
for n in range(11):
    for s in (0, 49, 99):
        case(6, f'固定 {n} 枚 · 当前 {s} 分', fixed, n, s)
for n in range(1,21):
    case(8, f'连续求两次均值 · 每次 {n} 项', means, n)
for seq in ([1], [2], [5], [1,4], [2,1,6], [6,5,1,4], [1,1,4], [3,4,5,6]):
    for factor in (1, 3, 9):
        steps = factor*len(seq)
        case(9, f'周期 {seq} · {steps} 次', maximum, seq, steps)
