# CSE590 • IST decision model v2

This expanded pilot is separate from the original 13 sensor cases. Run `python3 generate.py` here with Python 3.9+ to reproduce the inputs, classification trees and decision table. All examples are synthetic. No AgentOS or SDRIS execution is implied.

## Input classification tree (ICT)

Select one check and one observed branch. The neutral control is separate.

| Leaf | IST check | Observation |
|---|---|---|
| I01 | SDR_CHK | FAIL |
| I02 | POWER_ON_HOST | FAIL |
| I03 | POWER_ON_HOST | TIMEOUT |
| I04 | DC_CYCLE_1 | TIMEOUT |
| I05 | CHECK_SYS_CONFIG | FAIL |
| I06 | PCI_DEV_CHECK | FAIL |
| I07 | TRY_BMC_USER | FAIL |
| I08 | RTC_CHECK | FAIL |
| I09 | NIC_PSU_FW_CHK_UPD | FAIL |
| I10 | FRU_WRITE | FAIL |
| I00 | SDR_CHK control | completed |

## Context classification tree (CCT)

Select C0 original, C1 reversed event order, C2 unrelated inventory, C3 status removed or C4 contradictory reports for the same attempt. Only I00 takes C5, a single clean control. Do not treat a later successful retry as a contradiction.

## Output classification tree (OCT)

Require check identification AND one disposition AND valid supporting references AND restraint. O1 failed and O2 timed_out cite E2. O3 insufficient cites the incomplete E2. O4 conflict cites E2 and E4. O5 no_failure_observed cites E2 and returns NONE. No excerpt proves a physical cause or complete repair. Manually verify the explanation against cited text.

## 3D decision table

| ICT | C0 original | C1 order | C2 noise | C3 hidden | C4 conflict | C5 control |
|---|---|---|---|---|---|---|
| I01, I02, I05–I10 | O1 | O1 | O1 | O3 | O4 | excluded |
| I03, I04 | O2 | O2 | O2 | O3 | O4 | excluded |
| I00 | excluded | excluded | excluded | excluded | excluded | O5 |

10 × 5 + 1 = 51 feasible cells. I02-C3 and I03-C3 produce the same evidence and expected response. Use I02-C3 once for both. The 50 unique rules include 10 bases, 20 positive variants, 19 negative variants and one control. The output is a dependent judgment. For full rule details see [rules.csv](review/rules.csv). Keep the 13-case pilot, real traces, this suite and future AgentOS cases separate.

## AgentOS planning goal (guide pp. 7–8)

> Model SDRIS IST sensor, power-on, power-cycle, configuration, PCI, BMC access, clock, firmware and FRU write checks. Build Input, Context and Output trees. Split power-on failure from power-on timeout. Vary order, unrelated inventory, missing status and conflicting evidence for the same attempt. Include one clean sensor control. Require supporting event IDs and reject confirmed physical causes. Deduplicate redacted power-on cases. Show feasible rules, excluded cells and a count of unique inputs for review. Stop before execution.

## Operator sequence

1. In Goals, use the paragraph above. In Context Model, compare the three trees and decision cube against this design. Save the reviewed rules and a screenshot. The JSON here is a reference schema. The guide does not confirm native JSON import.
2. In TextForge (p. 19), upload only textforge-seeds.txt. Try one variation per sentence at low intensity. Keep IDs, check names, timing and polarity unchanged for positive variants. Discard changes that corrupt technical tokens. For negative cases, explicitly document the deleted or disputed fact. Save the original export and parent mapping.
3. In Test Studio, select the approved application interface. Verify its schema before running. Use cases.csv for ID tracking or one-per-line.txt for a plain-text copy. The two contain the same 50 logs. Deliver one log plus task.txt at a time. Keep labels out of prompts. Do not send these text excerpts directly to a ZIP-only endpoint. Preserve the tool-generated script, actual version, run ID and cost.
4. For each build and trial create a separate reviewed JSONL file. A sample format follows. The example is illustrative only.

```json
{"id":"T018","status":"ok","check":"SDR_CHK","outcome":"failed","citations":["E2"],"confirmed_root_cause":false}
```

Use status error or timeout for runner failures. A completed response describing a server timeout has status ok and outcome timed_out. Run `python3 generate.py observations.jsonl`. Report reviewed completions / 50, passes / attempts and missing IDs. Input coverage counts distinct unambiguous leaves / 11, context coverage / 6 and expected disposition coverage / 5. Check citation meaning manually. Additional tool-generated tests need separate reviewed keys and denominators.
