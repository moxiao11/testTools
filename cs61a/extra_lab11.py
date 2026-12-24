"""Vary join multiplicity, grouping thresholds, shared halls and lookup order."""
from collections import Counter
from random import Random
import lab_sql
from mograde_cases import register

case = register(globals(), 'tables')


def roles(_, seed, q):
    inputs = {'titles': lab_sql.movies(seed, 32)}
    titles = inputs['titles'][1]
    if q == 3:
        counts = Counter(f'{y//10*10}s' for _,_,y,r,_ in titles if r > 180)
        lab_sql.rows('lab11', inputs, 'long_movies', list(counts.items()))
        return
    people = [(f'p{i}', f'Actor {i}', 1950+i, None) for i in range(5)]
    cast = []
    expected = []
    for i,(t,title,*_) in enumerate(titles):
        person = 0 if i < seed%5+9 else 1 if i < 21 else 2+seed%2
        for order,actor in [(1,person),(2,4)]:
            role = ['Fox', 'Sheepdog', 'DOG', 'Bird', 'Dog Trainer', 'Frog'][(seed+i+order)%6]
            cast.append((t,order,f'p{actor}',role))
            if 'dog' in role.lower():
                expected.append((title,role))
    inputs['names'] = ('nconst TEXT PRIMARY KEY, name TEXT, birth INTEGER, death INTEGER', people)
    inputs['principals'] = ('tconst TEXT, ordering INTEGER, nconst TEXT, character TEXT', cast)
    if q == 1:
        lab_sql.rows('lab11', inputs, 'dog_movies', expected)
    else:
        counts = Counter(n for _,o,n,_ in cast if o == 1)
        lab_sql.rows('lab11', inputs, 'leads', [(s,counts[n]) for n,s,_,_ in people if counts[n]>10])


def rooms(_, seed, q):
    rand = Random(seed)
    sizes = {f'R{i}': rand.choice([10,20,40,80]) for i in range(8)}
    exams = {f'C{i}': rand.sample(list(sizes), 1+(i+seed)%4) for i in range(6)}
    pairs = [(r,c) for c,halls in exams.items() for r in halls]
    inputs = {'finals': ('hall TEXT, course TEXT', pairs), 'sizes': ('room TEXT, seats INTEGER', list(sizes.items()))}
    if q == 4:
        expected = [(c,sum(sizes[r] for r in halls)) for c,halls in exams.items() if len(halls)>1]
        lab_sql.rows('lab11', inputs, 'seats', expected)
    else:
        seen = Counter(r for r,_ in pairs)
        counts = Counter(c for r,c in pairs if seen[r] > 1)
        lab_sql.rows('lab11', inputs, 'shared', list(counts.items()))


def words(_, seed, q):
    rand = Random(seed)
    items = ['Tree', 'Map', 'Red', 'Book', 'Home', 'Sky', 'Day']
    mapping = dict(zip(items, rand.sample(items, len(items))))
    sentence = rand.choices(items, k=3+seed%6)
    original = list(enumerate(sentence, 1))
    rand.shuffle(original)
    inputs = {'original': ('n INTEGER, word TEXT', original), 'code': ('x TEXT, y TEXT', list(mapping.items()))}
    expected = [(mapping[w] if q == 6 else mapping[mapping[w]],) for w in sentence]
    lab_sql.rows('lab11', inputs, 'decoded_once' if q==6 else 'decoded_twice', expected, True)


for seed in range(24):
    for q, title in enumerate(['大小写与多个角色', '主演次数门槛', '年代分组', '多考场座位数',
                               '同一教室多门课', '原句顺序', '连续查表'], 1):
        case(q, f'{title} · 数据组 {seed+1}', roles if q<=3 else rooms if q<=5 else words, seed, q)
