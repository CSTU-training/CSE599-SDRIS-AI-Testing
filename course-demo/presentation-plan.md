# Can SDRIS tell a missing reading from overheating?

CSE590 · 8 slides · 9:30 + 0:30 buffer. Use synthetic logs on screen. Add presenter names, roles and tested version.

| Time | Slide title | Visual and rehearsal cue |
|---|---|---|
| 0:00–0:40 | 1. Would you replace the hardware? | Show B0, “sensor T7 reading unavailable”. 問觀眾這行資料能否證明過熱或零件損壞。 |
| 0:40–1:35 | 2. What we tested in IST | Show logs → SDRIS → diagnosis. 說明 IST 範圍、分類、證據與不確定性，排除 SAT。 |
| 1:35–2:50 | 3. How 15 combinations became 13 rules | Show the decision table. 三種讀值搭配五種情境，遮蔽後三筆相同，只保留一筆。 |
| 2:50–3:55 | 4. What changed in the evidence? | Show B0, B2, B4. 比較加入無關訊息及撤回原始紀錄。分開標示 Python 與 AgentOS 產出。 |
| 3:55–5:55 | 5. Follow the evidence | Demo B0 then C0 then B4. 讀值缺失、真正超過門檻、證據撤回。展示引用與判定。無實測時只展示測試設計並說明限制。 |
| 5:55–7:15 | 6. Which rules did the system complete? | Show completed/13, passed/attempted and errors. 區分實測、模擬與未執行，另列工具新增案例。 |
| 7:15–8:35 | 7. What did the evidence support? | Show one actual finding and retest or the hardest reviewed case. 未確認根因就保留未知。 |
| 8:35–9:30 | 8. When should SDRIS withhold judgment? | Return to B0. 用實測支持結論，補充成本、延遲與尚未涵蓋的 IST 類型。 |

Backup: approved recording, generated scripts, coverage calculations, costs and defect details. Never project live credentials. If no recording exists, walk through the labeled synthetic design.
