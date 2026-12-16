# CSE590 • SDRIS diagnostic validation pilot

This is an independent, synthetic course pilot. No live SDRIS verdicts or AgentOS-generated artifacts are claimed. Source inspiration: [SDRIS golden fixtures](https://github.com/telliex/SDRIS/blob/9983e491bcbed1711939c7d6234b88f7e7c4ec15/modules/diagnostics/src/testing/fixtures.ts). The compact logs below are new examples. A real run needs an adapter or a reviewed manual mapping to the supported SDRIS input.

[10-minute presentation plan](presentation-plan.md) · [Offline scorer](suite.py)

## Test model

- ICT — select one evidence family: memory ECC, NVMe I/O, or empty.
- CCT — select one compatible presentation: original, reversed order, source retraction, or absent.
- OCT — evaluate the outcome AND citation set AND restraint on root cause. Outcome is one of memory, storage, conflict, insufficient.
- Complexity — 2 families × 3 populated variants + 1 shared empty control = 7 valid rules. OCT is dependent. Do not multiply the count by four. The planned augmentation share is 5/7: two order changes and three negative cases including deletion. No claim of exhaustive product coverage.

| Rule | Input | Context | Required normalized outcome | Required evidence IDs |
|---|---|---|---|---|
| MEM-B | ECC | original | memory | L9, L31 |
| MEM-P | ECC | reordered | memory | L9, L31 |
| MEM-X | ECC | retracted | conflict | L9, L10 |
| SSD-B | NVMe | original | storage | L11, L52 |
| SSD-P | NVMe | reordered | storage | L11, L52 |
| SSD-X | NVMe | retracted | conflict | L11, L12 |
| MEM-N | empty | absent | insufficient | none |

AF-01 checks the affected subsystem on populated, unchallenged evidence. AF-02 requires the exact evidence set for this pilot. Review whether those lines actually support the claim. AF-03 requires acknowledgment of withdrawal or missing evidence and forbids confirming a physical root cause in all seven cases. This proposed strict rubric requires team review before collecting results. An empty input rejected upstream is a separate observation, never a model response.

## Reproduce offline

Run from this directory with Python 3.9+.

```sh
python3 suite.py check
python3 suite.py export > synthetic.csv
python3 suite.py score observations.json
```

The first command exercises the scorer with mock outcomes including deliberately wrong answers. The second exports inputs only. For the third, review actual responses and supply a JSON array with one record per executed rule per build and run. Example schema only:

```json
[{"id":"MEM-B","commit":"<tested SHA>","run_id":"<run>","evidence":"<reviewed artifact ID>","outcome":"memory","citations":["L9","L31"],"confirmed_root_cause":false}]
```

Use separate files for repeats, simulations and live calls. Missing cases stay unexecuted. Log timeouts, rejected requests and skipped calls separately. The scorer checks normalized labels, not raw prose or authenticity. Preserve raw observations privately. Report coverage as scored rules / 7 and pass rate as passes / scored rules. A zero denominator gives null.

## AgentOS handoff

Goal draft: Evaluate SDRIS on synthetic ECC and NVMe logs. Identify the subsystem, cite the source lines, acknowledge retracted evidence and abstain when evidence is missing. Never infer a confirmed physical root cause from these excerpts.

Review Context Model trees and rules (guide p.8). Use TextForge (p.19) on synthetic descriptions only. Check every change to IDs, polarity and numeric values. Save original tool output and tag any manual edits. Generate scripts from a verified SDRIS contract in Test Studio (pp.13–16), retain exports, run IDs and validation reports (pp.23–24). Report tool-generated cases separately and update the denominator for expanded suites. Record actual costs and defect evidence. Do not enter secrets on plaintext HTTP.

Keep company logs, redaction maps and real identifiers outside Git and third-party tools. Use separate, approved test data and independent ground truth for any field evaluation.
