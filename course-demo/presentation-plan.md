# Can SDRIS defend a diagnosis when the evidence changes?

CSE590 • 8 slides • 9:30 planned + 0:30 buffer. English slide copy, Chinese rehearsal cues. This is a storyboard. Add actual presenters, roles, tested build and approved app URL before presenting.

| Time | Slide headline | Visual and speaking cue |
|---|---|---|
| 0:00–0:40 | 1. What can two server log lines prove? | Show synthetic MEM-B beside MEM-X. 開場請同學判斷，第一行被撤回後還能確診嗎？ |
| 0:40–1:35 | 2. Three behaviors define success | Show classification, supporting citations and uncertainty. 介紹 SDRIS、組員分工與受測版本，區分故障類別與已確認根因。 |
| 1:35–2:50 | 3. How we chose seven rules | Show ICT, CCT, OCT and two rule rows. 兩類故障各有原始、換序、撤回三種情境，空輸入共用一次。說明輸出是判定條件。 |
| 2:50–3:55 | 4. What changed in each log? | Compare L9/L31 order with L9/L10 retraction. 兩筆基準、兩筆正向、三筆負向。手工設計與 AgentOS 匯出分列，補上實際工具畫面。 |
| 3:55–5:55 | 5. Follow one case from input to verdict | Demo MEM-B then MEM-X. Show rule, actual response, cited IDs and verdict. 先展示正常案例，再撤回證據。若網路不穩，播放同版本錄影。若無實測，只展示判準並標明未執行。 |
| 5:55–7:15 | 6. Which rules did we execute? | Show executed / 7, passed / executed and outcomes by augmentation. 未跑的案例獨立列出。分開報告真實模型、模擬與人工檢查。 |
| 7:15–8:35 | 7. Where did the diagnosis break down? | Show one verified failure with expected vs actual, build and retest. 若未發現缺陷，改展示最難判定的案例和未涵蓋風險。 |
| 8:35–9:30 | 8. What can we conclude? | Show scope, cost, limits and next test. 只引用有紀錄的成本、延遲及結果，最後回答開場問題。 |

Reserve the last 30 seconds for transitions. Keep the full decision table, AgentOS exports, bug records and cost calculation in backup slides. Use synthetic examples on screen. Never show credentials or raw company logs.
