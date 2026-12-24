"""Generate reproducible public checks against the course's Gleam APIs."""
from collections import defaultdict
from itertools import combinations, product
import json
from math import isqrt
from pathlib import Path
from generate_gleam import render


def lists():
    g = defaultdict(list)
    for n in range(4):
        for total in (0,1,2,4,5,8,9,10,13,14,17,21,25,30,38,41,49,50,62,65):
            fits = any(sum(i*i for i in xs)==total for xs in combinations(range(1,isqrt(total)+1),n))
            g[1].append((f'{n} 个不同的平方数 · 和 {total}', f'assert lab08.perfect_fit({total}, {n}) == {fits}'))
    for n in range(21):
        seq = [i%4-1 for i in range(n)]
        for x in (-1, 0, 3):
            keep = [v for v in seq if v!=x]
            g[2].append((f'长度 {n} · 去掉 {x}', f'assert lab08.remove({seq}, {x}) == {keep}'))
        parts = [seq[i:i+2] for i in range(0,n,2)] or [[]]
        if n>2 and n%2:
            parts[-2].extend(parts.pop())
        g[3].append((f'长度 {n} · 最后一组', f'assert lab08.pair_up({seq}) == {parts}'))
    for number in (1,7,10,11,12,88,98,101,123,321,1122,1234,1212,10000,10101,56789,123459,
                   109870,904356,4567890,112233445,123456789,987654321):
        runs = []
        for x in map(int,str(number)):
            if not runs or runs[-1][-1]>=x:
                runs.append([])
            runs[-1].append(x)
        g[4].append((f'相等和下降的位置 · {number}', f'assert lab08.up({number}) == {runs}'))
    return render('import lab08',g)


def rounds():
    g = defaultdict(list)
    hands = ('Rock','Paper','Scissors')
    for a,b in product(hands, repeat=2):
        for n in (1,3,11):
            moves = '['+', '.join([a]*n+[b])+']'
            g[1].append((f'{a} 连出 {n} 次再出 {b}', f'verify({moves})'))
        for n in (2,4,6):
            # Repeated moves make the opponent's random choice deterministic.
            g[2].append((f'点击 {a} 共 {n} 次，再点 {b}',f'clicks({a}, {b}, {n})'))
    for a in hands:
        for n in (2,3,4,6):
            for back in (1,n-1) if n>2 else (1,):
                for q,flag in [(3,'False'),(4,'True')]:
                    g[q].append((f'{a} · {n} 局后回看 {back} 局',f'history({a}, {n}, {back}, {flag})'))
    return render('''import agent.{Rock, Paper, Scissors, Round}
import gleam/list
import lustre/dev/query
import lustre/dev/simulate
import lustre/element
import rps

fn verify(moves) {
  let model = list.fold(moves, rps.init(Nil), fn(m, choice) {
    let next = rps.update(m, rps.UserChose(choice))
    let computer = agent.computer_choice(m.rounds)
    assert next.rounds == [Round(choice, computer), ..m.rounds]
    let wins = case agent.counter(computer) == choice { True -> 1 False -> 0 }
    let losses = case agent.counter(choice) == computer { True -> 1 False -> 0 }
    assert next.your_score == m.your_score + wins
    assert next.computer_score == m.computer_score + losses
    next
  })
  assert rps.update(model, rps.UserClickedReset) == rps.init(Nil)
}

fn button(s) {
  query.element(query.tag("button") |> query.and(query.text(s)))
}

fn play(hand, n) {
  let start = simulate.simple(rps.init, rps.update, rps.view) |> simulate.start(Nil)
  list.fold(list.repeat(Nil, n), start, fn(sim, _) {
    simulate.click(sim, on: button(rps.emoji(hand)))
  })
}

fn clicks(a, b, n) {
  let sim = play(a, n) |> simulate.click(on: button(rps.emoji(b)))
  let model = simulate.model(sim)
  let assert [Round(you, _), ..rest] = model.rounds
  assert you == b
  assert list.map(rest, fn(round) { round.you }) == list.repeat(a, n)
}

fn section(sim, name) {
  let assert Ok(el) = query.find(simulate.view(sim), query.element(query.class(name)))
  element.to_string(el)
}

fn history(hand, n, back, resume) {
  let before = play(hand, n - back)
  let full = list.fold(list.repeat(Nil, back), before, fn(sim, _) {
    simulate.click(sim, on: button(rps.emoji(agent.counter(hand))))
  })
  let past = list.fold(list.repeat(Nil, back), full, fn(sim, _) {
    simulate.click(sim, on: button("Previous round"))
  })
  assert section(past, "hands") == section(before, "hands")
  assert section(past, "scoreboard") == section(full, "scoreboard")
  case resume {
    True -> {
      let resumed = simulate.click(past, on: button("Continue from here"))
      assert simulate.model(resumed).rounds == simulate.model(before).rounds
      assert section(resumed, "scoreboard") == section(before, "scoreboard")
    }
    False -> {
      let latest = list.fold(list.repeat(Nil, back), past, fn(sim, _) {
        simulate.click(sim, on: button("Next round"))
      })
      assert section(latest, "hands") == section(full, "hands")
    }
  }
}''',g)


def interpreter():
    g = defaultdict(list)
    for i in range(20):
        def add(q, label, expr, result, helper=''):
            code = 'fn draw(shape_slider: Int) -> List(Path) {\n'+expr+'\n}\n'+helper
            g[q].append((f'{label} · 输入 {i}',f'probe({i}, {json.dumps(code)}, {result})'))
        add(1,'变量绑定','shape_slider',f'VInt({i})')
        add(2,'嵌套运算',f'abs(0 - abs({i}))',f'VInt({i})')
        add(3,'列表次序',f'[{i}, [{i+1}], {i}]',f'VList([VInt({i}), VList([VInt({i+1})]), VInt({i})])')
        add(4,'局部绑定',f'let first = {i}\nlet other = first + 3\nfirst + other',f'VInt({2*i+3})')
        add(5,'只求值选中的分支',f'case {i} > 9 {{\nTrue -> {i+4}\nFalse -> {i+2}\n}}',
            f'VInt({i+(4 if i>9 else 2)})')
        add(6,'列表首项和尾部',f'case [{i}, {i+1}] {{\n[first, ..rest] -> rest\n_ -> []\n}}',
            f'VList([VInt({i+1})])')
        add(7,'函数形参传递',f'combine({i}, 4)',f'VInt({i*3+4})',
            'fn combine(x: Int, y: Int) -> Int {\n x * 3 + y\n}')
        add(8,'匿名函数捕获局部变量',f'let k = {i}\nlet plus = fn(n) {{ n + k }}\nplus(3)',f'VInt({i+3})')
    return render('''import parser
import evaluator.{VInt, VList}
import builtins

fn probe(slider, source, expected) {
  let assert Ok(program) = parser.parse_program(source, builtins.global_frame())
  assert evaluator.run("draw", [VInt(slider)], program) == Ok(expected)
}''',g)


GENERATORS = {'lab08':lists, 'lab09':rounds, 'animator':interpreter}

if __name__ == '__main__':
    for name, generate in GENERATORS.items():
        source, _ = generate()
        Path(__file__).with_name('extra_'+name+'.gleam').write_text(source,encoding='utf-8')
