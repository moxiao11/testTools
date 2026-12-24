"""Check object identity, class attributes and sequences of machine operations."""
from mograde_cases import register

case = register(globals(), 'lab06')


def insert(m, seq, after):
    original = seq[:]
    expected = [v for x in original for v in ([x,after] if x == 2 else [x])]
    assert m.insert_items(original, 2, after) is original
    assert original == expected


def group(m, seq, k):
    expected = {x%k: [v for v in seq if v%k == x%k] for x in seq}
    assert m.group_by(seq[:], lambda v:v%k) == expected


def mint(m, years, change):
    now, price = m.Mint.present_year, m.Dime.cents
    try:
        mint = m.Mint()
        coin = mint.create(m.Dime)
        m.Mint.present_year += years
        m.Dime.cents += change
        assert mint.create(m.Nickel).year == now
        assert coin.worth() == price + change + max(0, years-50)
        mint.update()
        assert mint.create(m.Nickel).year == now+years
        assert mint.create(m.Nickel).worth() == 5
    finally:
        m.Mint.present_year, m.Dime.cents = now, price


def machine(m, price, change):
    v = m.VendingMachine('tea', price)
    assert v.add_funds(1) == 'Nothing left to vend. Please restock. Here is your $1.'
    assert v.restock(2) == 'Current tea stock: 2'
    assert v.add_funds(1) == 'Current balance: $1'
    assert v.vend() == f'Please add ${price-1} more funds.'
    assert v.add_funds(price-1+change) == f'Current balance: ${price+change}'
    suffix = f' and ${change} change' if change else ''
    assert v.vend() == f'Here is your tea{suffix}.'
    assert v.vend() == f'Please add ${price} more funds.'


for n in range(11):
    seq = ([2,2,1,0,3]*2)[:n]
    for x in (2, 9):
        case(2, f'原地插入 {x} · 长度 {n}', insert, seq, x)
    for k in (1, 2, 3):
        case(3, f'按余数分组 · 模 {k} · 长度 {n}', group, seq, k)
for age in (0, 1, 25, 49, 50, 51, 52, 75, 100, 151):
    for extra in (0, 7):
        case(4, f'币龄 {age} · 面值增加 {extra}', mint, age, extra)
for price in (2, 3, 5, 9, 10, 25, 100):
    for change in (0, 1, 9):
        case(5, f'拆分付款 · 单价 {price} · 找零 {change}', machine, price, change)
