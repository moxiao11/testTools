"""Check text boundaries, distance limits, progress reports and ties."""
from copy import deepcopy
from itertools import product, accumulate
from math import isclose
from mograde_cases import register

case = register(globals(), 'cats')


def choose(m, n, k):
    passages = ['ok' + str(i) if i%2 else 'skip' for i in range(n)]
    assert m.pick(passages, lambda x:x.startswith('ok'), k) == (passages[2*k+1] if 2*k+1<n else '')


def topic(m, word, sentence, expected):
    assert m.about([word, 'ocean'])(sentence) == expected


def accuracy(m, typed, source):
    a,b = typed.split(), source.split()
    expected = 100*sum(x==y for x,y in zip(a,b))/len(a) if a else (0 if b else 100)
    assert isclose(m.accuracy(typed,source), expected)


def speed(m, typed, elapsed):
    assert isclose(m.wpm(typed,elapsed), len(typed)*12/elapsed)


def replace(m, word, options, limit):
    def diff(a,b,bound):
        return sum(x!=y for x,y in zip(a,b)) + abs(len(a)-len(b))
    best = min(options,key=lambda s:diff(word,s,limit))
    assert m.autocorrect(word, options[:], diff, limit) == (best if diff(word,best,limit)<=limit else word)


def distance(m, fn, a, b, limit, expected):
    value = getattr(m,fn)(a,b,limit)
    if expected <= limit:
        assert value == expected
    else:
        assert value > limit


def progress(m, n, correct):
    source = list('abcdefghij')[:n]
    typed = source[:correct] + (['X'] + source[correct+1:] if correct<n else [])
    calls = []
    assert isclose(m.report_progress(typed,source,7,calls.append), correct/n)
    assert calls == [{'id':7,'progress':correct/n}]


def timing(m, players, n, fastest):
    words = list('abcdefg')[:n]
    times = [[(j+2*i)%3+1 for j in range(n)] for i in range(players)]
    table = dict(words=words,times=times)
    if fastest:
        expected = [[] for _ in times]
        for word,column in zip(words,zip(*times)):
            expected[column.index(min(column))].append(word)
        data = deepcopy(table)
        assert m.fastest_words(data) == expected
        assert data == table
    else:
        stamps = [list(accumulate(row,initial=10+2*i)) for i,row in enumerate(times)]
        assert m.time_per_word(words,stamps) == table


def memo(m, n, bound):
    calls = []
    def diff(a,b,k):
        calls.append((a,b,k))
        return min(abs(len(a)-len(b)),k+1)
    fn = m.memo_diff(diff)
    a,b = 'x'*n,'q'
    first = fn(a,b,bound)
    assert first == min(n-1,bound+1)
    assert fn(a,b,bound-1) == first
    assert len(calls) == 1
    assert fn(a,b,bound+1) == min(n-1,bound+2)
    assert len(calls) == 2


for n in range(1,9):
    for k in range(4):
        case(1,f'候选 {n} 段 · 下标 {k}',choose,n,k)
for word in ('owl','sun','green','red','tree'):
    for template,ok in [('A {}!',True), ('({}), yes',True), ('{}s',False), ('my{}',False), ('{}s, ocean!',True)]:
        text = template.format(word.upper())
        case(2,f'完整单词 {word} · {text}',topic,word,text,ok)
for a,b in product(['','A','a','A b',' A  b ','a b! c'],['','A','a','A b','a b c']):
    case(3,f'逐词对齐 · {a!r} 和 {b!r}',accuracy,a,b)
for text,t in product(['','a','Hello!','a b c','  a  '],[0.5,1,12,30,60]):
    case(4,f'计入空格 · {text!r} · {t} 秒',speed,text,t)
for word,limit in product(['hat','mat','cat','dots','zebra','boat'],range(4)):
    case(5,f'阈值与并列 · {word} · 上限 {limit}',replace,word,['bat','cat','hot','dot'],limit)
for a,b,edits in [('','',0),('a','',1),('','abc',3),('bird','bird',0),('cat','bat',1),
                  ('kit','kitten',3),('cars','car',1),('cat','scat',1),('ab','ba',2),
                  ('sand','and',1),('abc','bcd',2),('toe','tea',2),('book','back',2)]:
    subs = abs(len(a)-len(b))+sum(x!=y for x,y in zip(a,b))
    for bound in (0,1,2,4):
        for q,fn,expected in [(6,'furry_fixes',subs),(7,'minimum_mewtations',edits)]:
            case(q,f'{a!r} → {b!r} · 上限 {bound}',distance,fn,a,b,bound,expected)
for n in range(1,8):
    for correct in range(n+1):
        case(8,f'正确前缀 {correct}/{n} · 上报一次',progress,n,correct)
    for players in (1,2,3,4):
        for q in (9,10):
            case(q,f'{players} 位玩家 · {n} 个单词',timing,players,n,q==10)
    for bound in (1,2,4):
        case('ec',f'缓存复用与更新 · 长度 {n} · 上限 {bound}',memo,n,bound)
