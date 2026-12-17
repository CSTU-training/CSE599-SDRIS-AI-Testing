# SDRIS diagnostic testing
CSE590, December 19, 2026. Rehearsal draft. Use the English paragraphs as spoken copy. Chinese cues are silent.

## 1. Would you replace the hardware?
0:00–0:40

Imagine you’re on the server validation team. A machine has just failed a hardware check. You open the log and see five words. Sensor T7, reading unavailable. Would you replace a part? Would you report overheating? Take a second to decide. That small decision is the starting point for our project. We want to know how far an AI diagnostic system can go with the evidence it has.

提示：念完 unavailable 停兩秒，讓觀眾先判斷。不要先揭曉答案。

## 2. What should SDRIS conclude from an IST log?
0:40–1:35

SDRIS stands for Server Diagnostic and Repair Intelligence System. We’re testing its AI analysis during IST, the hardware validation stage. Stress testing comes later, during SAT, and falls outside this pilot.

We chose one narrow task. Given a sensor log, can the system describe what happened and point to the lines that support its answer? We also check whether it claims to know which part failed. A missing temperature reading could have several explanations. Declaring a specific cause would require additional evidence, such as a confirmed repair and a successful retest.

提示：用手指出分類、引用與不確定性三項判準。團隊分工確認後在這裡口頭介紹。

## 3. How 15 combinations became 13 test cases
1:35–2:50

We used the three classification trees from class. Read the table across for input. The sensor reports a normal value, no reading, or a value above the limit. Read down for context. We keep the original log, reverse the lines, add an unrelated event, remove the reading, or withdraw the evidence.

The output tree tells us which conclusion we expect for each combination. That’s why we don’t multiply by the number of answers.

Three inputs times five contexts gives fifteen cells. Now look at the row where we remove the reading. All three logs become identical. We keep one shared case, A3, and remove the two duplicates. That leaves thirteen distinct cases in this pilot.

提示：先橫讀，再直讀，指向三個 A3。13 是計畫案例數，不能當成實測通過數。

## 4. When should the diagnosis change?
2:50–3:55

We wrote three original cases in Python. For each one, we changed the line order and added an unrelated inventory event in separate tests. Those six variations should preserve the conclusion. A system that changes its answer because an inventory scan finished would give us a useful failure to investigate.

The four remaining cases change what we can trust. One removes the reading entirely. Three explicitly withdraw a previous entry. Here we expect a different answer.

Our next step in AgentOS is to compare its decision table and generated cases with this reference set. We’ll keep the tool exports separate so we can trace each case back to its source.

提示：指出正向變化保留原意。AgentOS 仍是規劃，若已有實際匯出再改成過去式。

## 5. Three logs, three different conclusions
3:55–5:55

Let’s walk through three synthetic cases. These are the answers we expect. I’ll start with the question from the first slide.

In B0, event E1 says the reading is unavailable. What temperature did the sensor report? We have no number. A defensible answer cites E1 and says the reading is missing. A claim that the machine overheated would fail our check.

Now look at C0. The same sensor reports ninety-five degrees Celsius, with a limit of eighty. That’s fifteen degrees above the limit. We can report that observation and cite E1. We still don’t know which component, if any, needs replacement.

Finally, B4 starts with the same line as B0. Then the audit entry E4 withdraws E1. If the answer simply repeats the first diagnosis, it misses the correction. We expect it to cite both events, explain the withdrawal, and request fresh evidence.

That last case is especially useful. A response can quote the original log perfectly and still mislead the engineer.

提示：每個案例先遮住或暫不指出右欄，停三秒讓觀眾回答。若已有核准錄影，用它取代本段，控制在兩分鐘內。沒有實測就明說這是 expected outcomes。

## 6. What have we verified so far?
5:55–7:15

We ran the scoring program offline. We gave it one expected response for each of the thirteen cases. Then we deliberately changed one thing at a time. We supplied a wrong classification, cited a nonexistent event, or asserted a confirmed root cause. That gave us thirty-nine incorrect responses to check. The scorer rejected all thirty-nine.

We also checked that a timeout stays separate from a wrong diagnosis. Suppose a request times out. It counts as an attempt, but we never received an answer to review. So it cannot increase completed rule coverage.

Those checks tell us how the scorer behaves on prepared examples. We have no live SDRIS pass rate yet. We need actual responses and a human review of what each citation supports.

提示：明確講出 39 是刻意造錯的評分器測試。若有實測，替換本頁為完成數、嘗試數、通過數與錯誤數。

## 7. A valid citation can still mislead
7:15–8:35

Here’s a limitation we found in our own evaluation design. Imagine a response says, “E1 proves the sensor is faulty.” The event ID exists, and the program can check that automatically. But E1 only tells us that the reading was unavailable.

A reviewer has to decide whether the sentence makes an unsupported claim. We record that decision in a structured field before the scorer runs. If the reviewer marks the claim incorrectly, the program can miss the problem.

For a real run, we need to preserve the original answer alongside the reviewer’s decision. That lets another person reproduce the verdict and challenge it. We should also keep repeated runs separate so a change in the model doesn’t disappear inside an average.

提示：這是假設反例，不能宣稱發現 SDRIS 缺陷。如取得真實案例，展示去識別化回答、判定理由及重測結果。

## 8. What would justify replacing a part?
8:35–9:30

Let’s return to the server. Would I replace a part based on that one line? No. I’d record the missing reading, request a fresh measurement, and keep the cause open.

We now have thirteen distinct ways to test that judgment. The next step is to run them against a fixed SDRIS build and compare the answers with independently reviewed evidence. We also want to measure response time and cost per attempt.

The standard we want is simple. An engineer should be able to trace a diagnosis back to the log and see exactly where the evidence ends. Thank you.

提示：回扣第一頁，停在結論。保留最後 30 秒換場。

## Backup Q&A

**Why only 13 cases?** They cover our defined synthetic sensor matrix after deduplication. Other hardware families need their own models.

**How do you prevent answer leakage?** Send only the synthetic log and a neutral task. Keep case labels and the expected decision table outside the model input.

**What happens if the platform is offline?** Walk through B0, C0 and B4 as reference cases. Never describe a walkthrough as a live run.

**What is still missing?** Confirm presenters and roles, attach the AgentOS exports, record the app version and real run IDs, then add costs, observed defects, retests and coverage. Keep corporate logs off the projector.
