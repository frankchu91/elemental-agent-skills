# Research: 用三技能流程在 12-31 資料發布後跑一次 2026-12 closeout

- **Date:** 2026-12-31
- **Verdict:** adapt
- **Ask from:** 使用者（本 session）：「使用這三個 skill flow 去 run 一次」
- **Outcome:** shipped — 修補版 fix158 closeout 完成 2026-12 FINAL（22 sessions、NAV 4.534797、MTD −0.8312%、frozen 7/7）；fix159 r2 全候選橫截面成為 2027-01 決策正本，fix165 完成 promotion（drop −50pp、braked 1.0375、validate 388/0、suite 10/10）。

## Claim

在 2026-12-31 收盤資料發布後（15:00–15:30 TW）實際跑一次 closeout / 月循環，會在不破壞任何 guardrail 的前提下完成 2026-12 FINAL（22 sessions、20261231 資料驅動列）、產出 2027-01 決策 READY，並通過 validate 388/0、suite 10/10、frozen SHA 7/7；PENDING 紀律與煞車曝險（1.0875）不被破壞。adopt 門檻：exit 0 且以上全綠；任何 guardrail 被破（PENDING 補零/stale 代用、frozen drift、breach 規則錯誤）→ reject；介於兩者 → adapt。

## Principles check

- P2（時點知識）：closeout 只接受 15:00 TW 後定案的 12-31 收盤（fetch 於 16:16–16:24 執行，80/80 權值股有 12-31 收盤）；決策日 20261231、生效日 20270104 標記 provenance inferred。
- P3（缺資料 PENDING）：^TWII 無 12-31 bar → index gate PENDING-INDEX、TWII 對照欄 null（不拿 12-30 舊值）；沒有補零。
- P4（摩擦/容量）與 P5（風控門檻）：10 項指標與 winner 參數未動（0 trials）；2026-12 全月 braked、e=1.0875、0 switches，無手動覆寫。
- P6（可重現）：修補版 closeout 重跑後 ledger 雜湊與先前 two-build 完全一致（ledger.csv sha16 224ca7ea、ledger.json sha16 039e1ed7），VERIFY-A/B/C 通過（Nov Δ 1.11e-16）。
- P7（可測量的先量）：本次以最便宜的可重現 run 直接驗證，沒有新增建置。
- P1（凍結贏家）守住；P8（單一真相來源）出現缺口：同一 12-31 存在兩個 closeout 腳本版本（fix152 出廠版 vs fix158 修補版）、兩份 cross-section（60 檔 ext vs fix159 1,789 檔），以及 closeout 與 runner 兩條 ledger 路徑數字略有差異（見下）。

## Goals check

- G1（週期帳本與決策）：baseline 2026-12-31：22 sessions、NAV 4.534797、MTD −0.8312%、dd −8.71%、suite 10/10、validate 388/0、two-build 一致、frozen 7/7。本次 run 結果與 baseline 完全相同（重現），G1 通過。
- G2（風險 guardrail）：2026-12 帳本 dd −8.7136%、state braked、e=1.0875、0 switches；凍結測試窗四項 guardrail（月 CVaR −6.90%、日 CVaR −2.43%、Duration 8 月、Kelly 餘量 21.39pp）不變。
- G3（paper 證據）：完成第 1 個 paper 月（2026-12）；TWII 對照 PENDING-INDEX。下一步是 2027-01-04（inferred）開盤執行決策。
- G4（研究紀錄）：baseline 0 篇 notes → 本 note 為第 1 篇；checker 需 exit 0。

## Cheapest falsifying check

1. 先跑出廠版 `bash /tmp/fix152/closeout_1231.sh`（15:38–15:47 TW）。
2. 再跑修補版 `bash /tmp/fix158/closeout_1231.sh`（16:16–16:29 TW，754.7 秒）。
門檻事先訂定：exit 0、FINAL 22 sessions、validate 388/0、suite 10/10、frozen 7/7、無補零/無 stale、brake 正確 → adopt；違反任一 guardrail → reject；其餘 → adapt。

## Evidence

**Run A — 出廠版 fix152 closeout（15:38–15:47）：** [0/6] 7/7 frozen SHA OK；[1/6] effdate 20270104 inferred；[2/6] 80/80 權值股有 12-31 收盤、Yahoo 2/3（0050 90.9、00631L 24.22 由 cmoney 備援）；[3/6] gate PENDING-INDEX（equity READY 80/80）；[4/6] +60 equity、+31 kline 12-31 列；[5/6] **FATAL**：`AssertionError: ('20261201', '20261231')` 於 ledger_v2_closeout.py:727（`assert dec_days[-1] == '20261230'`），rc=1。

**Run B — 修補版 fix158 closeout（16:16–16:29，754.7s）：** CLOSEOUT_RC=0、COMPLETE-PENDING-INDEX；gate/狀態與 Run A 相同；[5/6] VERIFY-A/B/C 通過（A/B 0.0、Nov Δ 1.11e-16）；December FINAL 22 sessions、NAV 4.534797、MTD −0.8312%、dd −8.71%、0 switches、state braked；各腿 MTD（q pp）core −3.2862、pr +2.5693、mc +0.9450、tx −0.6840、fin −0.0115；6614 於 20261231 開盤出場；ledger.csv sha16 224ca7ea、ledger.json sha16 039e1ed7（與先前 two-build 相同）；[6/6] 決策寫出（60 檔 ext cross-section：core [2357,2603,2881,2882,2887,2891,6505,6669]、effective_date 20270104 inferred、braked 1.0875、mc 42）、validate 388/0 PASS、test_paper137 10/10（136.0s）。

**同日發現的缺口（仍待收斂）：**
- fix159 以 1,789 檔全候選橫截面重算，發現 60 檔 ext 版對 2603/2891/6505 用了 12-17 舊價；決策 r2 改為 core [2357,2382,2603,2881,2882,2887,2891,6669]（6505 OUT、2382 IN）、mc 42→43（`/tmp/fix159/decision_20261231_r2.json`）。
- monthly_cycle 實跑（fix154b，15:58–16:16）以 exit 77 PENDING 結束：6 檔零成交權值股（1213/1516/1538/3288/5487/6236）與 3 個指數列 pending；其 ledger 22 天 nav_end 4.534888、MTD −0.8292%（與 closeout 4.534797/−0.8312% 略有差異，sha 不同），decision 步驟在 16:10 曾因 precedence assert 失敗後才在 161 報告轉為 READY（34 候選 present in ext）。

## Verdict and next step

**Adapt.** 出廠版 closeout 在真實 12-31 收盤會於 [5/6] 因過期的 20261230 斷言失敗；改用 fix158 修補版後 closeout 成功（rc=0、COMPLETE-PENDING-INDEX）且與 FINAL 帳本位元重現，guardrails 全數守住（frozen 7/7、無補零、braked 1.0875）。2027-01 決策應採用 fix159 r2 完整橫截面版本；runner 的零成交 pending 與兩條 ledger 路徑差異需在 promote 前收斂。下一步：把 fix154b/fix159 修補納入 canonical 流程、重跑並記錄 Outcome（真實 promote 後以 G1 門檻量測）。
