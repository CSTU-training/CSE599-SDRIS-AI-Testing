"""Offline CSE590 test design and scoring. Python 3.9+, standard library."""
import csv
import json
import sys
from pathlib import Path

SEEDS = {
    "MEM": ("L9 Uncorrectable ECC DIMM_A1", "L31 EDAC memory read error", "memory"),
    "SSD": ("L11 fio_nvme_randrw FAIL", "L52 nvme0 I/O timeout", "storage"),
}
RULES = {}
for key, (primary, secondary, category) in SEEDS.items():
    for suffix, context, lines, expected in [
        ("B", "base", [primary, secondary], category),
        ("P", "positive", [secondary, primary], category),
        ("N", "negative", [], "insufficient"),
        ("X", "negative", [primary], "conflict"),
    ]:
        if suffix == "X":
            lines.append(("L10 " if key == "MEM" else "L12 ") + "Source retracts " + primary.split()[0] + " as a logging error")
        if suffix == "N":
            lines = []  # no evidence, shared control
            if key == "SSD":
                continue
        rule = key + "-" + suffix
        RULES[rule] = dict(parent=key+"-B", kind=context, lines=lines, expected=expected,
                           refs=[line.split()[0] for line in lines])

def grade(rule, row):
    spec = RULES[rule]
    refs = row["citations"]
    if not isinstance(refs, list) or not all(isinstance(i, str) for i in refs):
        raise ValueError("Expected citation IDs as a list")
    if type(row["confirmed_root_cause"]) is not bool:
        raise ValueError("Expected boolean confirmed_root_cause")
    return {
        "AF01" if spec["expected"] in ("memory", "storage") else "AF03-outcome":
            row["outcome"] == spec["expected"],
        "AF02": set(refs) == set(spec["refs"]),
        "AF03-restraint": not row["confirmed_root_cause"],
    }

def score(rows):
    results = {}
    for row in rows:
        rule = row["id"]
        if rule not in RULES or rule in results:
            raise ValueError("Unknown or repeated rule ID")
        if not all(str(row.get(k) or "").strip() for k in ("commit", "run_id", "evidence")):
            raise ValueError("Missing provenance")
        results[rule] = grade(rule, row)
    n = len(results)
    passed = sum(all(checks.values()) for checks in results.values())
    return dict(executed=n, planned=len(RULES), passed=passed, failed=n-passed,
                pass_rate=passed/n if n else None, rule_coverage=n/len(RULES),
                unexecuted=sorted(set(RULES)-set(results)), checks=results)

def check():
    assert len(RULES) == 7
    assert score([])["pass_rate"] is None
    for key, case in RULES.items():
        row = dict(id=key, citations=case["refs"], outcome=case["expected"],
                   confirmed_root_cause=False, commit="mock", run_id="mock", evidence="mock")
        assert score([row])["passed"] == 1
        for field, value in [("citations", ["L999"]), ("outcome", "wrong"),
                             ("confirmed_root_cause", True)]:
            assert score([{**row, field:value}])["failed"] == 1
        try:
            score([row, row])
        except ValueError:
            pass
        else:
            raise AssertionError("duplicate accepted")
    print("Scorer self-check passed. No SDRIS calls.")

if __name__ == "__main__":
    if sys.argv[1:] == ["check"]:
        check()
    elif sys.argv[1:] == ["export"]:
        writer = csv.writer(sys.stdout, lineterminator="\n")
        writer.writerow(["id", "parent", "kind", "synthetic_log"])
        for key, case in RULES.items():
            writer.writerow([key, case["parent"], case["kind"], "\n".join(case["lines"])])
    elif len(sys.argv) == 3 and sys.argv[1] == "score":
        print(json.dumps(score(json.loads(Path(sys.argv[2]).read_text())), indent=2))
    else:
        raise SystemExit("suite.py check | export | score observations.json")
