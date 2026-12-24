"""Build versioned lab and project test groups without importing student code."""
import hashlib
import json
from pathlib import Path
import runpy

from generate_more import GENERATORS

HERE = Path(__file__).resolve().parent


def sources(name, lang):
    if lang == 'Gleam':
        module = 'animator' if name == 'animator-ts' else name
        return {'test/mograde_extra.gleam': HERE / f'extra_{module}.gleam'}
    files = [f'extra_{name}.py', 'mograde_cases.py']
    if lang == 'SQL':
        files.append('lab_sql.py')
    return {name: HERE / name for name in files}


def attach(name, entry):
    lang = entry['lang']
    files = sources(name, lang)
    hashes = {key:hashlib.sha256(path.read_bytes()).hexdigest() for key,path in files.items()}
    if lang == 'Gleam':
        source, cases = GENERATORS['animator' if name=='animator-ts' else name]()
        assert files['test/mograde_extra.gleam'].read_text(encoding='utf8') == source, 'Run generate_more.py'
    else:
        file = f'extra_{name}.py'
        entries = runpy.run_path(str(files[file]), run_name='manifest')['CASES']
        cases = {q:{file+'::'+test:label for test,label in group.items()} for q,group in entries.items()}
    groups = {}
    for q, original in entry['course'].items():
        if q not in cases:
            continue
        tests = cases[q]
        assert tests and len(set(tests.values())) == len(tests)
        groups[q] = dict(title=original['title'], optional=original['optional'], tests=list(tests),
                         labels=list(tests.values()), selectors=[q] if lang=='Gleam' else [])
    assert groups and groups.keys() == cases.keys()
    version = hashlib.sha256(json.dumps([groups, hashes]).encode()).hexdigest()[:12]
    entry.update(extra=groups, extraFiles=hashes, extraVersion=f'cs61a-fa26-{name}-extra-{version}')
