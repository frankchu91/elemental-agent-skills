# Project Goals — 四腿複合策略（example）

How success is measured for the 8299 four-leg composite strategy (F164A),
overall and per subsystem. Every goal has a metric, a baseline, a target, and
a guardrail. Ordering = priority when goals conflict.

## Project goals

### G1 — 週期帳本與決策正確完成

- **Metric:** 月末 closeout 的 sessions folded 數（x/22）、test_paper137 通過數（x/10）、validate 檢查數（388）、two-build 是否位元一致、frozen SHA gate（x/7）。
- **Baseline:** 2027-01-01 量測（2026-12 FINAL，promote 後）：22 sessions（20261201..20261231），NAV 4.534797，MTD −0.8312%，dd −8.7136%，suite 10/10，validate 388/0，two-build 位元一致（ledger.csv sha16 224ca7ea、ledger.json sha16 039e1ed7），frozen 7/7，2027-01 決策 READY（core 8 檔 [2357,2382,2603,2881,2882,2887,2891,6669]，braked e=1.0375，mc 43，effdate 20270104 inferred）。
- **Target:** 每月月底後 2 個營業日內完成全部交易日 folded、suite 10/10、validate 388/0、two-build 位元一致、frozen 7/7、決策 READY 且選擇橫截面 100% 為決策日收盤價，持續至 2027-12-31。
- **Guardrail:** PENDING 資料零補零、零 stale 代用；frozen SHA 不符即硬停（exit 1）。
- **Method:** `bash /tmp/fix154/monthly_cycle.sh` 產生 `/tmp/fix154/run/status.json`、`freshness.json`、`decision_next.json`、`suite_summary.json`；closeout 產生 `/tmp/fix158/closeout_status.json` 與 `/tmp/fix158/ledger_closeout/ledger.csv`。

### G2 — 風險 guardrail 全綠

- **Metric:** 十項預先註冊 gate 通過數（x/10），重點四項：月 CVaR5%、日 CVaR5%、Duration（月）、Kelly 餘量（pp）。
- **Baseline:** 2027-01-01 量測（F164A，凍結測試窗 2022-01..2026-11，fin 5.5%/年、T+1）：CAGR 33.83%、mCVaR −6.37%、dCVaR −2.34%、Duration 211 日/8 月、f* 0.5041、Kelly 餘量 23.54pp、10/10；fin 6.0%：33.70%、23.47pp、10/10；T+2 fin 5.5%：33.47%、22.46pp、10/10；fin 1.5%：35.01%。OOS 2019–2021（fin 5.5%）：CAGR 31.59% vs ^TWII 27.70%，8/10（mCVaR −8.47%、Sterling 1.64 未過）。
- **Target:** 每月評估 10/10 且四個 required scenarios（fin 5.5 T+1、fin 6.0 T+1、fin 5.5 T+2、fin 6.0 T+2）全綠至 2027-12-31；曝險依 hysteresis 在 1.5375（常態）與 1.0375（煞車）間切換。
- **Guardrail:** 凍結窗 CAGR ≥22.75% 且 > ^TWII；Kelly 餘量 ≥20pp；mCVaR ≥−8%；dCVaR ≥−3%；Duration 日 <250 且月 ≤8；煞車規則不得手動覆寫。
- **Method:** `python3 /tmp/fix164/build164.py` 重算並寫 `/tmp/fix164/results.json`；每月 ledger.csv 的 state 與 dd 欄。

### G3 — paper 到小資金實盤的證據

- **Metric:** 完成且零違規的 paper 月數、每月 MTD 與回測預期的差距、決策 T+1 執行追蹤紀錄。
- **Baseline:** 2027-01-01 量測：1 個 paper 月完成（2026-12，舊 drop −45pp 設定），MTD −0.8312%，NAV 4.534797，0 規則違規，0 次切換；2027-01-04（inferred）決策為 F164A 第一個生效決策（braked e=1.0375）。
- **Target:** 2027-06-30 前完成連續 6 個 F164A 合規 paper 月，之後以 NAV ≤20M、單筆 ≤8% ADV 進行小資金實盤試跑並記錄券商真實融資利率。
- **Guardrail:** NAV ≤20M、單筆 ≤8% ADV（mc 7.95%）、T+1 執行、PENDING 資料不下單。
- **Method:** `ledger.csv` / `ledger.json`、decision JSON 的 actions 區塊、月報。

### G4 — 研究決策有紀錄可查

- **Metric:** 有 research note（單一 verdict、引用 P 與 G ID、checker 通過）的策略變更比例。
- **Baseline:** 2027-01-01 量測：3 篇 research notes（closeout-run、feasibility-validation、feasible-variant），`python3 tools/elemental.py check examples/four-leg-strategy --strict --as-of 2027-01-01` exit 0。
- **Target:** 2027-01-01 起 100% 策略變更在實作前有 verdict note；每月 checker exit 0，持續至 2027-12-31。
- **Guardrail:** 無 note 不採用；贏家參數變更仍需十指標預註冊（DSR N 每次 +1 並記錄）。
- **Method:** `python3 tools/elemental.py check examples/four-leg-strategy --strict --as-of 2027-01-01`。

## Subsystem goals

### closeout 與帳本 → serves G1

- **Metric:** 月末 fold 的 sessions 數、ledger two-build 位元一致、PENDING 列數。
- **Baseline:** 2027-01-01 量測：22/22 sessions folded（20261231 為資料驅動列），0 PENDING，two-build 位元一致（ledger.csv sha16 224ca7ea、ledger.json sha16 039e1ed7）。
- **Target:** 每月發布日當天 100% sessions folded、0 zero-fill、2 個 build 位元一致。
- **Guardrail:** ^TWII 缺 bar 時對照欄維持 PENDING-INDEX 不偽造；官方 `/tmp/fix145` 雜湊不得改變。
- **Method:** `/tmp/fix158/ledger_closeout/ledger.csv`、`/tmp/fix158/closeout_status.json`。

### 四腿 composite (core/pr/mc/tx) → serves G2

- **Metric:** 煞車遵守率（state 與 e 符合 hysteresis 規則）、四腿權重（core 62%、pr 14.25%、mc 14.25%、tx 9.5%）、煞車切換次數。
- **Baseline:** 2027-01-01 量測：20261201..20261231 共 22 sessions 全為 braked、e=1.0875（舊設定）、0 次切換；各腿 MTD（q pp）core −3.29、pr +2.57、mc +0.95、tx −0.68；F164A 凍結窗 31 switches。
- **Target:** 2027 年每個交易日 state 依規則（dd ≤−2.6% 進煞車、dd ≥−0.3% 解除），零手動覆寫。
- **Guardrail:** 有效曝險未經規則觸發不得高於 1.5375 或低於 1.0375。
- **Method:** `ledger.csv` 的 state/e/dd 欄；decision JSON 的 exposure 區塊。

### 選股橫截面新鮮度 → serves G1

- **Metric:** top-30 候選中以決策日收盤價計價的比例。
- **Baseline:** 2027-01-01 量測：fix159 完整 1,789 檔候選橫截面中 1,787 檔有 12-31 收盤列，2 檔 no-row 遠低於 top-30 市值門檻；決策 core 8 檔 p0 8/8 等於 12-31 收盤（r2：6505 OUT、2382 IN）。
- **Target:** 每月底 100% top-30 為決策日收盤價，決策內 0 檔使用舊價。
- **Guardrail:** no-row 不補零；缺資料個股保留最後真實收盤且不得因舊價進入 top-30。
- **Method:** `/tmp/fix159/merge_full_status.json`、`/tmp/fix159/decision_20261231_r2.json` 的 cross_section 區塊。

## Met goals

- (none yet)
