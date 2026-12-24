"""Probe the public model interface with isolated places. No GUI is needed."""
from types import SimpleNamespace
from mograde_cases import register

case = register(globals(), 'ants')


def line(m, n):
    places = [m.Place('base')]
    for i in range(n):
        places.append(m.Place(f'step{i}', places[-1]))
    return places


def state(food=0):
    return SimpleNamespace(food=food, time=0)


def harvest(m, food, turns):
    s = state(food)
    ant = m.HarvesterAnt()
    assert (ant.food_cost, ant.health, m.ThrowerAnt.food_cost) == (2,1,3)
    for _ in range(turns):
        ant.action(s)
    assert s.food == food + turns


def links(m, n):
    places = line(m,n)
    for i in range(n):
        assert places[i].entrance is places[i+1] and places[i+1].exit is places[i]
    assert places[-1].entrance is None and places[0].exit is None


def target(m, distance, kind):
    places = line(m,distance+3)
    ant = getattr(m,kind)()
    places[0].add_insect(ant)
    bee = m.Bee(5)
    places[distance].add_insect(bee)
    places[-1].is_hive = True
    places[-1].add_insect(m.Bee(3))
    hit = {'ThrowerAnt':True, 'ShortThrower':distance<=3, 'LongThrower':distance>=5}[kind]
    assert ant.nearest_bee() is (bee if hit else None)
    ant.action(state())
    assert bee.health == (4 if hit else 5)
    places[distance].remove_insect(bee)
    assert ant.nearest_bee() is None


def fire(m, damage, count):
    tile = m.Place('nest')
    ant = m.FireAnt()
    tile.add_insect(ant)
    bees = [m.Bee(1), *[m.Bee(20) for _ in range(count)]]
    for b in bees:
        tile.add_insect(b)
    ant.reduce_health(damage)
    assert bees[0] not in tile.bees
    assert all(b.health == 20-damage-(3 if damage>=3 else 0) for b in bees[1:])


def wall(m, turns):
    tile = m.Place('gate')
    w,b = m.WallAnt(),m.Bee(7)
    assert (w.food_cost,w.health) == (4,4)
    tile.add_insect(w)
    tile.add_insect(b)
    for _ in range(turns):
        w.action(state())
        b.action(state())
    assert w.health == 4-turns and b.health == 7


def hungry(m, health, wait):
    tile = m.Place('start')
    ant = m.HungryAnt()
    tile.add_insect(ant)
    tile.add_insect(m.Bee(health))
    ant.action(state())
    assert not tile.bees
    other = m.Bee(health)
    tile.add_insect(other)
    for _ in range(wait):
        ant.action(state())
    assert bool(tile.bees) == (wait <= 3)


def contain(m, kind, hp):
    box = m.ContainerAnt(hp)
    other = getattr(m,kind)()
    assert not box.can_contain(m.ContainerAnt(1)) and box.can_contain(other)
    box.store_ant(other)
    assert box.ant_contained is other and not box.can_contain(m.HarvesterAnt())


def place(m, kind, reverse):
    tile = m.Place('gate')
    box = m.ContainerAnt(3)
    child = getattr(m,kind)()
    order = [box,child]
    for ant in reversed(order) if reverse else order:
        tile.add_insect(ant)
    assert tile.ant is box and box.ant_contained is child
    assert child.place is box.place is tile
    tile.remove_insect(box)
    assert tile.ant is child


def protect(m, food):
    tile = m.Place('gate')
    ant = m.ProtectorAnt()
    tile.add_insect(ant)
    tile.add_insect(m.HarvesterAnt())
    s = state(food)
    assert (ant.food_cost,ant.health) == (4,2)
    ant.action(s)
    assert s.food == food+1
    ant.reduce_health(2)
    assert isinstance(tile.ant,m.HarvesterAnt)


def tank(m, count):
    tile = m.Place('gate')
    ant = m.TankAnt()
    assert (ant.food_cost,ant.health) == (6,2)
    tile.add_insect(ant)
    tile.add_insect(m.HarvesterAnt())
    for _ in range(count):
        tile.add_insect(m.Bee(1))
    survivor = m.Bee(4)
    tile.add_insect(survivor)
    s = state()
    ant.action(s)
    assert tile.bees == [survivor] and survivor.health == 3 and s.food == 1


def water(m, kind):
    tile = m.Water('lake')
    bee = m.Bee(4)
    tile.add_insect(bee)
    ant = getattr(m,kind)()
    tile.add_insect(ant)
    assert bee.place is tile
    assert ant.health <= 0 and tile.ant is None


def scuba(m, distance):
    places = [m.Water('lake')]
    for i in range(distance):
        places.append(m.Place(str(i),places[-1]))
    bee, ant = m.Bee(5), m.ScubaThrower()
    places[-1].add_insect(bee)
    places[0].add_insect(ant)
    assert places[0].ant is ant and (ant.health,ant.food_cost)==(1,6)
    ant.action(state())
    assert bee.health == 4


def boost(m, distance):
    cells = line(m,distance+2)
    behind, queen, front = m.ThrowerAnt(), m.QueenAnt(), m.ThrowerAnt()
    cells[1].add_insect(behind)
    cells[distance+1].add_insect(queen)
    cells[-1].add_insect(front)
    for _ in range(2):
        queen.action(state())
        assert behind.damage == 2 and front.damage == 1


def slow(m, start):
    cells = line(m,10)
    bee = m.Bee(7)
    cells[-1].add_insect(bee)
    m.SlowThrower().throw_at(bee)
    clock = state()
    i = 10
    for t in range(start, start+7):
        clock.time = t
        bee.action(clock)
        i -= int(t%2==0 or t>=start+5)
        assert bee.place is cells[i]


def scare(m, start):
    cells = line(m,start+4)
    bee = m.Bee(7)
    cells[start].add_insect(bee)
    m.ScaryThrower().throw_at(bee)
    clock = state()
    for clock.time,d in enumerate([1,2,1,0]):
        bee.action(clock)
        assert bee.place is cells[start+d]


def ninja(m, count):
    cells = line(m,1)
    ant = m.NinjaAnt()
    cells[1].add_insect(ant)
    bees = [m.Bee(2) for _ in range(count)]
    for b in bees:
        cells[1].add_insect(b)
    ant.action(state())
    for b in bees:
        assert b.health == 1 and not b.blocked()
        b.action(state())
        assert b.place is cells[0]


def laser(m, distance, hits):
    ant = m.LaserAnt()
    ant.insects_shot = hits
    assert ant.calculate_damage(distance) == max(0,2-distance/4-hits/16)


for n in range(1,11):
    case(1, f'采集 {n} 轮 · 起始食物 {2*n}', harvest, 2*n, n)
    case(2, f'双向连接 · 长度 {n}', links, n)
    case(3, f'目标距离 {n-1} · 排除蜂巢', target, n-1, 'ThrowerAnt')
    for kind in ('ShortThrower','LongThrower'):
        case(4, f'{kind} · 距离 {n-1}', target, n-1, kind)
    for damage in (1,2,3):
        case(5, f'同处 {n+1} 只蜜蜂 · 受到 {damage} 点伤害', fire, damage, n)
    for wait in (1,3,4):
        case(7, f'生命值 {n} · 冷却 {wait} 轮', hungry, n, wait)
    case('8c', f'代为行动与移除 · 食物 {n}', protect, n)
    case(9, f'群体伤害 · 清除 {n} 只', tank, n)
    case(11, f'水中投掷 · 距离 {n-1}', scuba, n-1)
    case(12, f'只加成一次 · 距离 {n}', boost, n)
    case('ec3', f'伤害与通行 · {n} 只蜜蜂', ninja, n)
    for hits in (0,1,8,16,32):
        case('ec4', f'距离 {n-1} · 已击中 {hits} 次', laser, n-1, hits)
for n in range(1,5):
    case(6, f'承受 {n} 次攻击', wall, n)
    case('ec1', f'从第 {n} 轮开始减速', slow, n)
    case('ec2', f'后退两次再前进 · 起点 {n}', scare, n)
for kind in ('HarvesterAnt','ThrowerAnt','LongThrower','ShortThrower','FireAnt'):
    for hp in (1,2,4):
        case('8a', f'容器容量 · {kind} · 生命值 {hp}', contain, kind, hp)
    for reverse in (False,True):
        case('8b', f'{kind} · 容器后放' if reverse else f'{kind} · 容器先放', place, kind, reverse)
    if kind != 'FireAnt':
        case(10, f'落水与移除 · {kind}', water, kind)
