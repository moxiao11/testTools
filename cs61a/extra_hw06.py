"""HW06: Check transactions, game turns and hunger across multiple operations."""
from contextlib import redirect_stdout
from io import StringIO
from mograde_cases import register

case = register(globals(), 'hw06')


def retirement(hw, balance, rate, goal):
    a = hw.Account('Lin')
    a.deposit(balance)
    a.interest = rate
    value = balance
    for years in range(2000):
        if value>=goal:
            break
        value += value*rate
    assert value>=goal
    assert a.time_to_retire(goal) == years
    assert a.balance == balance
    assert a.time_to_retire(goal) == years


for initial in [8,50,120]:
    for rate in [0.02,0.125,0.5,1.0]:
        for multiplier in [0.5,1,1.125,1.5,2.25,6]:
            case(2,f'复利且不改余额 · {initial} × {multiplier} · 利率 {rate}',retirement,initial,rate,initial*multiplier)


def checking(hw, start, amounts):
    account = hw.FreeChecking('An')
    account.deposit(start)
    balance = start
    for i,amount in enumerate(amounts):
        debit = amount + (0 if i<2 else 1)
        if debit > balance:
            want = 'Insufficient funds'
        elif debit > 10:
            want = "Can't withdraw that amount"
        else:
            balance -= debit
            want = balance
        assert account.withdraw(amount)==want
        assert account.balance==balance


for start in [3,5,10,20,50]:
    for amounts in dict.fromkeys([(1,1,1,1),(100,100,1),(11,1,11,2),(2,2,1,3),(1,1,start-2,1),(2,1,1,1,1,1)]):
        case(2,f'提现 · 初始 {start} · {amounts}',checking,start,amounts)


def independent(hw):
    a,b = hw.FreeChecking('A'),hw.FreeChecking('B')
    for account in [a,b]:
        account.deposit(12)
    assert [a.withdraw(1),b.withdraw(1),a.withdraw(1),a.withdraw(1),b.withdraw(1)] == [11,11,10,8,10]


case(2,'两个账户交替提现',independent)


def cards(hw, n, starter, values, wrong):
    game = hw.Cucumber(n)
    moves = []
    messages = []
    turn = [(starter+i)%n for i in range(n)]
    for i,card in enumerate(values):
        if wrong and i%2==0:
            player = (turn[i]+1)%n
            moves.append((player,999))
            messages.append(f'It is not your turn, player {player}\n')
        moves.append((turn[i],card))
    if len(values)==n:
        moves.append((starter,999))
        messages.append(f'The round is over, player {starter}\n')
    out = StringIO()
    with redirect_stdout(out):
        game.play_round(starter,moves)
    assert out.getvalue()==''.join(messages)
    winner = max(range(n),key=lambda i:(values[i],i)) if len(values)==n else None
    assert game.winners==([] if winner is None else [turn[winner]])


for n in [2,3,4,5,7]:
    for start in sorted({0,1,n-1}):
        for label,values in [('全平局',[2]*n),('先高后低',list(range(n,0,-1))),
                             ('末位反超',list(range(1,n+1))),('未完成',[8]*(n-1)),
                             ('并列最大',[7]+[2]*(n-2)+[7])]:
            if label=='并列最大' and n==2:
                continue
            for wrong in [False,True]:
                case(3,f'{n} 人 · {start} 先手 · {label}'+(' · 插入越序牌' if wrong else ''),cards,n,start,values,wrong)


def rounds(hw):
    g = hw.Cucumber(3)
    g.play_round(1,[(1,7),(2,5),(0,6)])
    g.play_round(0,[(0,2)])
    g.play_round(2,[(2,9),(0,8),(1,4)])
    assert g.winners==[1,2]


case(3,'完整与未完成回合交替',rounds)


def cats(hw, name, level, actions):
    cat = hw.Cat(name,'Mo',level)
    assert (cat.name,cat.owner,cat.fullness,cat.is_hungry)==(name,'Mo',level,False)
    for action in actions:
        out = StringIO()
        message = ''
        with redirect_stdout(out):
            if action=='T':
                cat.talk()
                message = f'{name} says meow!\n'
            elif action=='H':
                cat.get_hungry()
                if level:
                    level -= 1
                else:
                    message = f'{name} is hungry.\n'
            else:
                cat.eat('sea bass')
                if level:
                    message = f'{name} is not hungry.\n'
                else:
                    message = f'{name} ate a sea bass!\n'
                    level = hw.Cat.default_fullness
        assert out.getvalue()==message
        assert cat.fullness==level and cat.is_hungry is (level==0)


for name in ['Milo','小 猫']:
    for level in [1,2,3,5,7]:
        for actions in ['T','EHT','HHH','H'*level+'HEE','H'*level+'EHHHHHET']:
            case(4,f'{name} · 饱腹值 {level} · {actions}',cats,name,level,actions)
