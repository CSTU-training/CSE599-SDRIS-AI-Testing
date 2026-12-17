"""Offline IST pilot. Uses only invented identifiers and measurements."""
import csv
import json
import sys
from pathlib import Path

RULES = {}
for family, reading, label in [
    ("A", "35 C within range", "in_range"),
    ("B", "reading unavailable", "unavailable"),
    ("C", "95 C above limit 80 C", "above_limit"),
]:
    event = "E1 sensor T7 " + reading
    context = "E2 monitoring channel initialized"
    for variant, kind, lines, outcome, refs in [
        ("0", "base", [context, event], label, ["E1"]),
        ("1", "positive", [event, context], label, ["E1"]),
        ("2", "positive", [context, "E3 inventory scan complete", event], label, ["E1"]),
        ("3", "negative", [context, "E1 sensor T7 [value removed]"], "insufficient", []),
        ("4", "negative", [event, "E4 audit retracts E1 as invalid"], "retracted", ["E1","E4"]),
    ]:
        # The three redactions are identical. Keep only one shared control.
        if variant == "3" and family != "A":
            continue
        RULES[family+variant] = dict(parent=family+"0", kind=kind, lines=lines,
                                     outcome=outcome, required=refs)

def score(rows):
    if not isinstance(rows, list):
        raise ValueError("Expected JSON array")
    checks, group, seen = {}, None, set()
    for row in rows:
        key = row["id"]
        if key not in RULES or key in seen:
            raise ValueError("Unknown or duplicate case")
        seen.add(key)
        run = tuple(row[k] for k in ("commit","run_id","mode","model"))
        if not all(isinstance(s,str) and s.strip() for s in (*run,row["evidence"])):
            raise ValueError("Missing provenance")
        if run[2] not in ("mock","live") or group not in (None,run):
            raise ValueError("Separate builds, models, modes and runs")
        group = run
        if row["status"] in ("timeout","error"):
            checks[key] = {"execution":False}
            continue
        if row["status"] != "ok":
            raise ValueError("Bad execution status")
        case = RULES[key]
        refs = row["citations"]
        if not isinstance(refs,list) or not all(isinstance(v,str) for v in refs):
            raise ValueError("Expected evidence ID array")
        if type(row["confirmed_root_cause"]) is not bool or not isinstance(row["outcome"],str):
            raise ValueError("Invalid review fields")
        available = {line.split()[0] for line in case["lines"]}
        checks[key] = dict(execution=True, outcome=row["outcome"]==case["outcome"],
                           grounding=set(case["required"]) <= set(refs) <= available,
                           restraint=not row["confirmed_root_cause"])
    n = len(checks)
    completed = sum(v["execution"] for v in checks.values())
    passed = sum(all(v.values()) for v in checks.values())
    def stats(keys):
        ids = set(keys) & seen
        return dict(planned=len(keys), attempted=len(ids),
                    passed=sum(all(checks[k].values()) for k in ids))
    return dict(run=group, planned=len(RULES), attempted=n, completed=completed,
                execution_errors=n-completed, passed=passed, verdict_failures=completed-passed,
                passed_per_attempt=passed/n if n else None,
                rule_coverage=completed/len(RULES), missing=sorted(set(RULES)-seen),
                by_kind={t:stats([k for k,r in RULES.items() if r["kind"]==t])
                         for t in ("base","positive","negative")}, checks=checks)

def check():
    assert len(RULES)==13 and len({tuple(r["lines"]) for r in RULES.values()})==13
    assert score([])["passed_per_attempt"] is None
    rows = [dict(id=k,commit="example",run_id="selftest",mode="mock",model="fixture",
                 evidence="offline",status="ok",outcome=r["outcome"],citations=r["required"],
                 confirmed_root_cause=False) for k,r in RULES.items()]
    assert score(rows)["passed"]==13
    for row in rows:
        for field,value in [("outcome","wrong"),("citations",["E999"]),("confirmed_root_cause",True)]:
            assert score([{**row,field:value}])["verdict_failures"]==1
    assert score([{**rows[0],"status":"timeout"}])["rule_coverage"]==0
    for bad in [rows+[rows[0]], rows[:1]+[{**rows[1],"mode":"live"}]]:
        try:
            score(bad)
        except ValueError:
            continue
        raise AssertionError("Invalid batch accepted")
    print("Offline self-check passed. 13 unique inputs. Zero SDRIS calls.")

if __name__ == "__main__":
    if sys.argv[1:]==["check"]:
        check()
    elif sys.argv[1:]==["export"]:
        w = csv.writer(sys.stdout,lineterminator="\n")
        w.writerow(["id","parent","kind","synthetic_log"])
        for key,r in RULES.items():
            w.writerow([key,r["parent"],r["kind"],"\n".join(r["lines"])])
    elif len(sys.argv)==3 and sys.argv[1]=="score":
        print(json.dumps(score(json.loads(Path(sys.argv[2]).read_text())),indent=2))
    else:
        raise SystemExit("suite.py check | export | score observations.json")
