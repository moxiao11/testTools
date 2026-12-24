"""HW09: Replace the input tables in memory and leave the original database files intact."""
from collections import Counter, defaultdict
from contextlib import closing
from itertools import combinations
from pathlib import Path
import random
import sqlite3

from mograde_cases import register

case = register(globals(), 'tables')
BASE = [('toy',24,28),('mini',28,35),('medium',35,45),('standard',45,60)]
CUSTOM = [('xs',0,9),('s',9,20),('m',20,33),('l',33,50),('xl',50,100)]


def run(tables, target, dogs, parents, sizes):
    # Load the original schema and substitute the input rows before executing the queries.
    with closing(sqlite3.connect(':memory:')) as db:
        replaced = False
        errors = []
        for line, sql in tables.statements(Path(__file__).with_name('hw09.sql')):
            try:
                db.execute(sql)
            except sqlite3.Error as error:
                errors.append((line,str(error)))
                continue
            if not replaced and db.execute("SELECT 1 FROM sqlite_master WHERE name='sizes'").fetchone():
                if not db.execute('SELECT 1 FROM sizes').fetchone():
                    continue
                for name, rows, marks in [('dogs',dogs,'?,?,?'),('parents',parents,'?,?'),('sizes',sizes,'?,?,?')]:
                    db.execute('DELETE FROM '+name)
                    db.executemany(f'INSERT INTO {name} VALUES({marks})',rows)
                replaced = True
            if db.execute('SELECT 1 FROM sqlite_master WHERE name=?',(target,)).fetchone():
                assert replaced, '请保留原有三张输入表及数据'
                result = db.execute('SELECT * FROM '+target)
                assert len(result.description) == (1 if target in ('sentences','by_parent_height') else 2)
                return result.fetchall()
        raise AssertionError(f'未找到 {target}，请检查 SQL。{errors}')


def order(tables, dogs, parents, sizes):
    rows = run(tables,'by_parent_height',dogs,parents,sizes)
    heights = {name:h for name,_,h in dogs}
    lookup = {child:heights[p] for p,child in parents}
    names = [row[0] for row in rows]
    assert Counter(names) == Counter(lookup.keys())
    assert [lookup[n] for n in names] == sorted(lookup.values(),reverse=True)


def classified(dogs,sizes):
    return {name:label for name,_,h in dogs for label,low,high in sizes if low<h<=high}


def size(tables,dogs,parents,sizes):
    rows = run(tables,'size_of_dogs',dogs,parents,sizes)
    assert Counter(rows) == Counter(classified(dogs,sizes).items())


def siblings(tables,dogs,parents,sizes):
    rows = run(tables,'sentences',dogs,parents,sizes)
    labels = classified(dogs,sizes)
    families = defaultdict(list)
    for parent,child in parents:
        families[parent].append(child)
    expected = [(f'The two siblings, {a} and {b}, have the same size: {labels[a]}',)
                for children in families.values() for a,b in combinations(sorted(children),2)
                if labels[a]==labels[b]]
    assert Counter(rows)==Counter(expected)


def variance(tables,dogs,parents,sizes):
    rows = run(tables,'low_variance',dogs,parents,sizes)
    groups = defaultdict(list)
    for _,fur,h in dogs:
        groups[fur].append(h)
    expected = []
    for fur,values in groups.items():
        # Use integer products to avoid rounding at the 70% and 130% boundaries.
        if all(7*sum(values)<=10*len(values)*x<=13*sum(values) for x in values):
            expected.append((fur,max(values)-min(values)))
    assert Counter(rows)==Counter(expected)


def dataset(label, heights, edges, sizes=BASE, kinds=('short','long','curly')):
    names = ['zulu','amy','aa','alice','bob','eve','zoe','ben','otto','ada','rex','fido']
    names.extend('pup'+str(i) for i in range(len(heights)))
    dogs = [(names[i],kinds[i%len(kinds)],h) for i,h in enumerate(heights)]
    parents = [(names[a],names[b]) for a,b in edges]
    for q, fn in enumerate((order,size,siblings,variance),1):
        case(q,label,fn,dogs,parents,sizes)


dataset('单只狗 · 没有亲代',[35],[])
dataset('无亲代记录 · 所有体型上界',[28,35,45,60],[])
dataset('只有一对亲子',[28,29],[(0,1)])
dataset('三代同堂 · 兄弟姐妹跨代',[50,31,34,29,30],[(0,1),(0,2),(1,3),(1,4)])
dataset('亲代同高 · 组内顺序不限',[42,42,30,31,35,34],[(1,3),(0,5),(1,4),(0,2)])
dataset('按亲代排序与按子代排序相反',[55,25,26,56],[(1,3),(0,2)])
dataset('五名同胞 · 十种组合',[60,31,32,33,34,35],[(0,i) for i in range(5,0,-1)])
dataset('同胞体型不同',[35,28,29,36,46],[(0,i) for i in range(1,5)])
dataset('两个家庭 · 相同体型不能跨家庭配对',[30]*8,[(0,3),(1,6),(0,4),(1,7),(0,5),(1,2)])
dataset('自定义尺寸名与端点',[9,10,20,21,33,34,50,51,100],[(0,i) for i in range(1,9)],CUSTOM)
dataset('体型区间行顺序反转',[25,28,29,35,36,45,46,60],[(0,2),(0,1),(3,4),(3,5)],BASE[::-1])
for label,values in [('恰好达上下限',[28,52]),('同时越界',[27,53]),('恰好达下限',[28,46,46]),
                     ('恰好达上限',[34,34,52]),('只有下限越界',[25,46,46]),
                     ('只有上限越界',[31,31,52]),('有重复高度的均值',[27,35,36,36]),
                     ('小数均值',[26,31,41]),('零极差',[45]*4),('每组只有一行',[29])]:
    case(4,label,variance,[(f'dog{i}','silky',h) for i,h in enumerate(values)],[],BASE)

rng = random.Random(9109)
for index in range(50):
    n = rng.randint(5,24)
    sizes = BASE if index%2 else CUSTOM
    heights = [rng.randint(sizes[0][1]+1,sizes[-1][2]) for _ in range(n)]
    edges = [(rng.randrange(min(i,index%6+1)),i) for i in range(1,n) if rng.random()<0.85]
    rng.shuffle(edges)
    kinds = ('a','b','c','d','e')[:1+index%5]
    dataset(f'家系 {index+1} · {n} 只狗 · {len(kinds)} 种毛发',heights,edges,sizes,kinds)
