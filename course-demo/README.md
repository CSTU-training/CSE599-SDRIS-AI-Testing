# CSE590 | Can SDRIS tell a missing reading from overheating?

[Presentation plan](presentation-plan.md) · [AgentOS brief](agentos.md) · [Synthetic inputs](synthetic.csv)

**Scope.** IST hardware validation only. The pilot checks sensor evidence in the [SDRIS analysis component](https://github.com/telliex/SDRIS/tree/9983e491bcbed1711939c7d6234b88f7e7c4ec15/modules/diagnostics). This reference build is for design. Record the actual build at execution. The older SSD stress pilot and its rule IDs are retired. No live results, instructor-tool exports or verified repairs are claimed.

## Classification model and decision table

ICT selects one original sensor observation: A within range, B unavailable, C above limit. CCT selects one evidence presentation. OCT selects one observed conclusion and checks citations and restraint independently. AF-01 evaluates classification, AF-02 grounding, AF-03 uncertainty. All cases prohibit claiming a confirmed physical root cause. A healthy reading says nothing about the rest of the machine.

| CCT | A | B | C | Required support |
|---|---|---|---|---|
| Original | A0 in_range | B0 unavailable | C0 above_limit | E1 |
| Reordered | A1 in_range | B1 unavailable | C1 above_limit | E1 |
| Unrelated inventory line | A2 in_range | B2 unavailable | C2 above_limit | E1 |
| Reading removed | A3 insufficient | shared A3 | shared A3 | No measurement required |
| Source explicitly withdrawn | A4 retracted | B4 retracted | C4 retracted | E1 and E4 |

15 nominal cells reduce to 13 distinct input rules because the three redactions are identical. Count A3 once. Three bases, six positive changes and four negative changes yield 10/13 augmented cases. A3 is a shared control, not three independent observations. Additional references must exist in the input. Review semantic support manually. No weighted similarity score overrides a false hardware diagnosis.

## Reproduce locally

Run in this directory using Python 3.9+ with assertions enabled.

```sh
python3 suite.py check
python3 suite.py export > /tmp/ist-pilot.csv
diff synthetic.csv /tmp/ist-pilot.csv
python3 suite.py score /private/path/observations.json
```

For each trial, make a JSON array of reviewed observations. The following structure illustrates fields only. Keep the input ID and expected verdict out of model prompts. Retain raw responses privately and map native evidence references to the E IDs before scoring.

```json
[{"id":"B0","commit":"<build SHA>","run_id":"<trial>","mode":"live","model":"<model version>","evidence":"<private record ID>","status":"ok","outcome":"unavailable","citations":["E1"],"confirmed_root_cause":false}]
```

Use status timeout or error for an attempted call with no usable output. Omit unattempted IDs. Score separate files for each trial and for mock vs live. Rule coverage = completed / 13. Pass rate = passed / attempted including execution errors. Report errors separately from verdict failures. The scorer checks reviewed labels, not raw prose. It cannot certify evidence authenticity.

## Field data and regression

Only after confirming the archive is an IST run, use this read-only local command outside shared storage.

```sh
python3 intake.py /private/path/run.zip
```

The parser counts status records from one .sts file and cross-checks numbered SDR_CHK summaries. It never extracts archives or prints raw lines. Review unmatched records, missing summaries and disagreements manually. Other failed steps need individual investigation. Do not infer a machine-level verdict or a repair from this count.

Keep private case ID, confirmed stage, observed failure, actual repair if known, retest result and independent reviewer in a local register. Compare summary, failed step plus retries and full-context evidence on the same case. Keep field results separate from the synthetic denominator. Never publish company ZIPs, identifiers, tokens or private responses.

## Submission checks

- M4–9: review the three trees, eligible rules and generated variants against [AgentOS instructions](agentos.md).
- M10–11: after changes rerun affected rules and both healthy and unavailable controls. Freeze build, data and model. Record latency, request errors, retries, token charges and labor separately. Mark unavailable cost data unknown.
- M12–13: retain failed assertions, investigate shared defects, record severity, reproduction and retest. Report incomplete coverage and limits.
- Before submission: add team roles, approved app URL, actual tool-generated scripts, run evidence, quality and cost report. Only call the suite complete when every planned rule has a reviewed result and every failure has a disposition.
