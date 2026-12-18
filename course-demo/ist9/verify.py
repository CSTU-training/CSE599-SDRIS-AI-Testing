import csv, json, tempfile
from generate import DATA, KEY, score
key=json.loads((KEY/'key.json').read_text())
cases={r['id']:r['synthetic_log'] for r in csv.DictReader((DATA/'cases.csv').open())}
assert len(set(cases.values()))==len(cases)==len(key)==50
assert list(cases.values())==(DATA/'one-per-line.txt').read_text().splitlines()
assert len((DATA/'textforge-seeds.txt').read_text().splitlines())==10
for t,r in key.items():
    log=cases[t]
    assert set(r['required']) <= {line.split()[0] for line in log.split(' | ')}
    assert r['check']=='NONE' or r['check'] in log
    assert r['outcome']==('conflict' if 'E4 ' in log else 'insufficient' if 'omitted' in log else
        'timed_out' if 'time limit' in log else 'failed' if 'unsuccessful' in log else 'no_failure_observed')
rows=[dict(id=t,status='ok',check=r['check'],outcome=r['outcome'],citations=r['required'],
           confirmed_root_cause=False) for t,r in key.items()]
with tempfile.TemporaryDirectory() as d:
    from pathlib import Path
    p=Path(d)/'mock.jsonl'
    def test(vals):
        p.write_text(''.join(json.dumps(r)+'\n' for r in vals))
        return score(p)
    assert test(rows)['passed']==50
    for field,wrong in [('outcome','wrong'),('check','wrong'),('citations',['E999']),('confirmed_root_cause',True)]:
        assert test([dict(r,**{field:wrong}) for r in rows])['passed']==0
    assert test([dict(rows[0],status='timeout')])['completed']==0
    assert test([])['pass_per_attempt'] is None
    try:test(rows+rows[:1])
    except ValueError:pass
    else:raise AssertionError('duplicate')
print('PASS: 50 reference cases, 200 mutations, timeout, empty run and duplicate guard. Offline only.')
