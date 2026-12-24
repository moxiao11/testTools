"""Opening times and movie ordering with boundary values and ties."""
from random import Random
import lab_sql
from mograde_cases import register

case = register(globals(), 'tables')


def pizza(_, seed, q):
    data = [(f'Pizza {i:02d}', 8+(seed+i)%9, 19+i%4) for i in range(seed%12+1)]
    Random(seed).shuffle(data)
    inputs = {'pizzas': ('name TEXT, open INTEGER, close INTEGER', data)}
    if q == 1:
        expected = sorted([(s,) for s,h,_ in data if h < 13], reverse=True)
        lab_sql.rows('lab10', inputs, 'opening', expected, True)
    else:
        lab_sql.rows('lab10', inputs, 'study', [(s,14-h) for s,h,_ in data if h < 14])


def film(_, seed, q):
    schema, data = lab_sql.movies(seed, 10+seed%9)
    inputs = {'titles': (schema, data)}
    if q == 3:
        expected = sorted([(s,y) for _,s,y,_,_ in data], key=lambda row:(-row[1],row[0]))[:10]
        lab_sql.rows('lab10', inputs, 'newest', expected, True)
    else:
        # Make running times unique so that an unspecified tie order never affects a score.
        data[:] = [(t,s,y,179+i if i<3 else 220+i,g) for i,(t,s,y,minutes,g) in enumerate(data)]
        expected = sorted([(s,r-180) for _,s,y,r,_ in data if r>180 and y>=2000], key=lambda v:-v[1])
        lab_sql.rows('lab10', inputs, 'long_movies', expected, True)


for seed in range(24):
    for q, label in enumerate(['开店时间与店名倒序', '14 点边界', '同年排序与截断', '年份和时长边界'], 1):
        case(q, f'{label} · 数据组 {seed+1}', pizza if q<3 else film, seed, q)
