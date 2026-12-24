"""HW03: Check recursion using strings, dynamic programming, enumeration and replay."""
from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations, permutations, pairwise
import math
import re
from mograde_cases import register

case = register(globals(), 'hw03')


def count(hw, n):
    assert hw.num_eights(n) == str(n).count('8')


def distance(hw, n):
    assert hw.digit_distance(n) == sum(abs(a-b) for a,b in pairwise(map(int,str(n))))


for n in [*range(1, 11), 18, 80, 88, 89, 98, 101, 108, 180, 188, 801, 810, 818, 888, 898,
          1090, 9090, 80808, 800008, 998899, 88810088, 1234567890, 9876543210, 12344321,
          10**25, 10**30-1, int('81'*25), int('88800'*10), int('8'*75)]:
    case(1, f'数位计数 · {n}', count, n)
    case(2, f'相邻距离 · {n}', distance, n)


def interleaved(hw, n, odd, even):
    expected = sum(map(odd,range(1,n+1,2))) + sum(map(even,range(2,n+1,2)))
    assert hw.interleaved_sum(n, odd, even) == expected


for label, odd, even in [('仅奇数', lambda x:x,lambda x:0), ('仅偶数',lambda x:0,lambda x:x),
                         ('交替正负',lambda x:x*x,lambda x:-x*x), ('平移',lambda x:x+4,lambda x:x-6),
                         ('常数',lambda x:11,lambda x:7), ('同函数',abs,abs)]:
    for n in [1,2,3,4,7,12,21,32,75,100]:
        case(3, f'{label} · n={n}', interleaved, n, odd, even)


def change(hw, n):
    assert hw.count_coins(n) == ways[n]


ways = [1]+[0]*220
for coin in (1,5,10,25):
    for n in range(coin,len(ways)):
        ways[n] += ways[n-coin]
for n in [*range(1,36),39,40,46,49,50,51,60,74,75,76,95,99,101,119,125,149,150,175,199,210,220]:
    case(4, f'硬币组合 · {n} 美分', change, n)


def subsequence(hw, n, t):
    digits = str(n)
    candidates = combinations(digits, min(t,len(digits)))
    assert hw.max_subseq(n,t) == int(''.join(max(candidates)) or '0')


for n in [7,10,101,998,9876,1203,9001,90909,123456,876529,555555,7140230,32018641,1029384756]:
    for t in range(len(str(n))+2):
        case(5, f'保留顺序 · {n} 至多 {t} 位', subsequence, n, t)


def hanoi(hw, n, start, end):
    output = StringIO()
    with redirect_stdout(output):
        hw.move_stack(n,start,end)
    rods = {i:[] for i in (1,2,3)}
    rods[start] = list(range(n,0,-1))
    for line in output.getvalue().splitlines():
        match = re.fullmatch(r'Move the top disk from rod ([123]) to rod ([123])', line)
        assert match, line
        src,dst = map(int,match.groups())
        assert src!=dst and rods[src], line
        disk = rods[src].pop()
        assert not rods[dst] or rods[dst][-1]>disk, line
        rods[dst].append(disk)
    assert rods[end] == list(range(n,0,-1))


for start,end in permutations([1,2,3],2):
    for n in range(1,7):
        case(6, f'移动合法性 · {n} 盘 · {start} → {end}', hanoi, n, start, end)


def factorial(hw, n):
    f = hw.make_anonymous_factorial()
    assert f(n) == math.factorial(n)
    assert f(1) == 1


for n in [*range(1,16),20,30,42,64,80]:
    case(7, f'匿名阶乘 · n={n}', factorial, n)
