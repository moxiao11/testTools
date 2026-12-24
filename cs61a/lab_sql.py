"""Run student SQL on deterministic in-memory fixtures, without the large course datasets."""
from collections import Counter
from contextlib import closing
from functools import lru_cache
from pathlib import Path
from random import Random
import re
import sqlite3


@lru_cache
def statements(lab):
    text = (Path(__file__).parent / f'{lab}.sql').read_text(encoding='utf8')
    buffer = ''
    statements_list = []
    for line in text.splitlines():
        if line.lstrip().startswith(('.read ', '--')):
            continue
        for char in line+'\n':
            buffer += char
            if char == ';' and sqlite3.complete_statement(buffer):
                statements_list.append(buffer.strip())
                buffer = ''
    if buffer.strip():
        statements_list.append(buffer)
    return statements_list


def rows(lab, inputs, table, expected, ordered=False):
    with closing(sqlite3.connect(':memory:')) as db:
        for name, (schema, data) in inputs.items():
            db.execute(f'CREATE TABLE {name} ({schema})')
            fields = ','.join('?' for _ in schema.split(','))
            db.executemany(f'INSERT INTO {name} VALUES ({fields})', data)
        errors = []
        for sql in statements(lab):
            if re.match(r'(?:create\s+table|insert\s+into)\s+pizzas\b', sql, re.I):
                continue
            try:
                db.execute(sql)
            except sqlite3.Error as exc:
                errors.append(str(exc))
                continue
            if db.execute("SELECT 1 FROM sqlite_master WHERE name=?", (table,)).fetchone():
                result = db.execute('SELECT * FROM '+table).fetchall()
                if ordered:
                    assert result == expected
                else:
                    assert Counter(result) == Counter(expected)
                return
        raise AssertionError(f'找不到 {table}，请检查 SQL。{errors}')


def movies(seed, count):
    rand = Random(seed)
    data = [(f't{i}', f'Film {i:02d}', 1999+(i+seed)%5 if i<5 else 1970+rand.randrange(55),
             [179,180,181,210,195][(seed+i)%5], 'Drama') for i in range(count)]
    rand.shuffle(data)
    return 'tconst TEXT PRIMARY KEY, title TEXT, year INTEGER, runtime INTEGER, genres TEXT', data
