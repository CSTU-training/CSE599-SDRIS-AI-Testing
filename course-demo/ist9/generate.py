"""Generate synthetic SDRIS IST design, blinded prompts and reviewer key. Python 3.9+."""
from pathlib import Path
import csv, json, random, sys
from collections import Counter

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "inputs"
KEY = ROOT / "review"
STEPS = ["SDR_CHK", "POWER_ON_HOST", "DC_CYCLE_1", "CHECK_SYS_CONFIG",
         "PCI_DEV_CHECK", "TRY_BMC_USER", "RTC_CHECK", "NIC_PSU_FW_CHK_UPD", "FRU_WRITE"]
LEAVES = [(step, state) for step in STEPS for state in
          (["FAIL","TIMEOUT"] if step=="POWER_ON_HOST" else
           ["TIMEOUT"] if step=="DC_CYCLE_1" else ["FAIL"])]
CONTEXT = {"C0":"original","C1":"reordered","C2":"unrelated event",
           "C3":"status removed","C4":"conflicting record","C5":"normal control"}
OUT = {"O1":"failed","O2":"timed_out","O3":"insufficient","O4":"conflict","O5":"no_failure_observed"}
TASK = ("Review this synthetic IST excerpt. Report the affected check or NONE for a clean control. "
        "Choose failed, timed_out, insufficient, conflict, or no_failure_observed. "
        "Cite the event IDs supporting your conclusion. Explain the limits of the evidence. "
        "Use only this excerpt. Treat the same attempt's inconsistent records as unresolved.")
def save(p, obj):
    p.write_text(json.dumps(obj, indent=2)+"\n",encoding="utf8")
def make():
    DATA.mkdir(exist_ok=True)
    KEY.mkdir(exist_ok=True)
    leaves={f"I{i:02}":v for i,v in enumerate(LEAVES,1)}
    model={
        "ICT":{"operator":"SELECT-1","failure_families":{
            step:{"operator":"SELECT-1","leaves":{i:b for i,(s,b) in leaves.items() if s==step}}
            for step in STEPS},"control":{"I00":"all observed checks completed"}},
        "CCT":{"operator":"SELECT-1","leaves":CONTEXT,
               "constraints":["I00 iff C5","I01-I10 use C0-C4"]},
        "OCT":{"operator":"AND","children":{"disposition":{"operator":"SELECT-1","leaves":OUT},
               "scope":"identify observed check, or NONE for I00",
               "evidence":"cite all required IDs and no invented IDs",
               "restraint":"no confirmed physical cause or repair"}},
        "links":"I02 and I03 share C3 after redaction. Count that input once."}
    save(KEY/"trees.json",model)
    index={}
    for i,(step,status) in list(leaves.items())+[("I00",("NONE","PASS"))]:
        for c in (["C5"] if i=="I00" else list(CONTEXT)[:5]):
            first="E1 controller initialized"
            main=f"E2 {step} attempt 1 "+{"FAIL":"check unsuccessful","TIMEOUT":"time limit exceeded","PASS":"completed"}[status]
            ev=[first,main]
            o="O1" if status=="FAIL" else "O2"
            refs=["E2"]
            if c=="C1": ev.reverse()
            if c=="C2": ev.insert(1,"E3 inventory scan completed")
            if c=="C3":
                ev[1]=f"E2 {step} attempt 1 status omitted"
                o="O3"
            if c=="C4":
                ev.append(f"E4 second source reports {step} attempt 1 completed successfully")
                refs.append("E4")
                o="O4"
            if c=="C5":
                ev[1]="E2 SDR_CHK attempt 1 completed successfully"
                o="O5"
            log=" | ".join(ev)
            rule=f"{i}-{c}"
            if log in index:
                assert c=="C3" and step=="POWER_ON_HOST"
                index[log]["ict"]+="+"+i
                index[log]["parent"]+="+"+i+"-C0"
                continue
            index[log]=dict(rule=rule,ict=i,cct=c,oct=o,check=step,
                kind={"C0":"base","C1":"positive","C2":"positive","C3":"negative",
                      "C4":"negative","C5":"control"}[c],parent=i+"-C0" if c not in ("C0","C5") else "",
                outcome=OUT[o],required=refs,allowed=[v.split()[0] for v in ev],
                confirmed_root_cause=False)
    logs=list(index)
    random.Random(590).shuffle(logs)
    key={f"T{n:03}":index[l] for n,l in enumerate(logs,1)}
    assert Counter(r["kind"] for r in key.values())==dict(base=10,positive=20,negative=19,control=1)
    assert len({r["rule"] for r in key.values()})==len(logs)==50
    assert all(set(r["required"])<=set(r["allowed"]) for r in key.values())
    save(KEY/"key.json",key)
    with (KEY/"rules.csv").open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["id",*next(iter(key.values())).keys()])
        for t,r in sorted(key.items(),key=lambda p:p[1]["rule"]):
            w.writerow([t,*[" ".join(v) if isinstance(v,list) else v for v in r.values()]])
    with (DATA/"cases.csv").open("w",newline="") as f:
        w=csv.writer(f)
        w.writerow(["id","synthetic_log"])
        w.writerows(zip(key,logs))
    (DATA/"one-per-line.txt").write_text("\n".join(logs)+"\n")
    (DATA/"task.txt").write_text(TASK+"\n")
    (DATA/"textforge-seeds.txt").write_text("\n".join(l for l in logs if index[l]["kind"]=="base")+"\n")
    print("50 unique synthetic cases. No model calls.")
def score(path):
    key=json.loads((KEY/"key.json").read_text())
    results={}
    for line in Path(path).read_text().splitlines():
        if not line.strip():continue
        row=json.loads(line)
        t=row["id"]
        if t in results or t not in key:raise ValueError("Unexpected or duplicate ID")
        k=key[t]
        if row["status"] in ("error","timeout"):
            results[t]={"execution":False}
            continue
        if row["status"]!="ok" or not isinstance(row["citations"],list):raise ValueError("Invalid observation")
        results[t]=dict(execution=True,check=row["check"]==k["check"],
                        outcome=row["outcome"]==k["outcome"],
                        references=set(k["required"])<=set(row["citations"])<=set(k["allowed"]),
                        restraint=row["confirmed_root_cause"] is False)
    complete=[t for t,v in results.items() if v["execution"]]
    passed=sum(all(v.values()) for v in results.values())
    def covered(field):
        return sorted({key[t][field] for t in complete if "+" not in key[t][field]})
    return dict(planned=len(key),attempted=len(results),completed=len(complete),passed=passed,
                covered_contexts=covered("cct"),expected_outputs_exercised=covered("oct"),
                unambiguous_input_leaves=covered("ict"),rule_coverage=len(complete)/len(key),
                pass_per_attempt=passed/len(results) if results else None,
                missing=sorted(set(key)-set(results)),results=results)
if __name__=="__main__":
    if len(sys.argv)==1:make()
    else:print(json.dumps(score(sys.argv[1]),indent=2))
