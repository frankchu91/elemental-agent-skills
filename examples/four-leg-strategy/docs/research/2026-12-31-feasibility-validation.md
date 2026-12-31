# Research: 2026-12-31 凍結策略的可行性驗證（融資利率與執行延遲壓力測試）

- **Date:** 2026-12-31
- **Verdict:** adapt
- **Ask from:** 使用者：「都補齊吧，然後在依照 elemental-agent-skills 進行策略可行性的驗證」
- **Outcome:** shipped — 依裁定改為 F164A（brake_drop −50pp）：fin 5.5% Kelly 餘量 19.68pp → 23.54pp，fin 5.5%/6.0% 與 T+2 全數 10/10（G2），並於 2027-01-01 fix165 完成 promote；融資 >3.98%/年仍須以 drop −50pp 或低槓桿處理（P4/P5）。

## Claim

「以 2026-12-31 FINAL 帳本、2027-01 決策 r2 與凍結的 fix126 引擎（exposure 76.875%、topN 8、H 120、煞車 −2.6%/−0.3%）為輸入，在可重現性、資料時點（PIT）、風險 guardrail（月/日 CVaR、Duration、Kelly 餘量）與實際執行摩擦（融資成本、T+1、整股）上皆符合 GOALS 的標準，因此可進入小資金實盤試跑（G3）。」

事先訂定的門檻：
- **adopt**：base 假設（fin 1.5%/年、T+1）下 results.json 9 個 checks 全過、12-31 FINAL 帳本可從 ledger.csv 逐步重算（NAV/dd/狀態/曝險）一致、r2 決策 8 檔 core p0 與 43 檔 mc 活躍股皆等於 12-31 收盤、實際融資利率假設不打破任何 guardrail。
- **reject**：任一 base guardrail 破（PENDING 補零、frozen drift、brake 錯誤、數值無法重現）。
- **adapt**：base 全過但實際假設（融資利率、執行延遲、資料新鮮度、整股）造成 guardrail 破或缺口袋，需修改後才可 promote。

## Principles check

- **P5（風控與稽核門檻優先於頭條報酬）**：融資利率 5.5% 時 CAGR 仍 34.78%（> TWII），但 Kelly 餘量 19.68pp 跌破 20pp 門檻 → 依 P5 不能靠頭條報酬放行，判 **adapt**。
- **P4（摩擦與容量先扣）**：把真實融資利率、T+2 延遲、整股（board lot）與 ADV 下限列入檢查；發現 NAV 20M 下 6669 緯穎 1 股 1580 元、1 張 1.58M 超過目標 1.433M（+0.74pp NAV），且 8%/ADV 需 ADV ≥ 17.91M/日。
- **P2（時點知識）**：r1 決策（fix158）用 60 檔 ext 橫截面，2603/2891/6505 為 12-17 舊價；r2（fix159，1,789 檔全候選）改正後 8/8 p0 等於 12-31 收盤 → 以 r2 為決策正本。
- **P6（全流程一鍵可重現）**：獨立用 precomp_fix126.pkl 重算 winner（每日報酬最大差 6.7e-16）確認基準；但 closeout 與 runner 兩條 ledger 路徑在 20261231 的 x_mc 不同（−0.00063511 vs −0.00048232）→ 列為待收斂缺口。
- **P3（缺資料 PENDING）**：^TWII 12-31 bar 缺 → 對照欄 PENDING-INDEX、不拿 12-30 舊值；runner 6 檔零成交權值股保留 pending。
- **P1（凍結贏家優先）**：全程 0 次新試驗（DSR N 6,319,215 不變），不改參數、只用壓力測試檢驗。

## Goals check

- **G1（週期帳本與決策正確完成）**：12-31 FINAL 22 sessions、NAV 4.534797、MTD −0.8312%、dd −8.7136%、0 switches；ledger.csv sha16 224ca7ea / ledger.json sha16 039e1ed7 與 two-build 相同；validate 388/0；suite 10/10；frozen 7/7 → 本次重算與 baseline 一致。決策 r2 與 runner 決策 core 一致（runner effective_price_check 34/34 passed）。
- **G2（風險 guardrail 全綠）**：凍結窗（2022-01..2026-11，59 月/1,189 日）重算全中：CAGR 36.23%、mCVaR −6.90%（≥−8）、dCVaR −2.43%（≥−3）、Duration 210/8（≤8）、Kelly 餘量 21.39pp（≥20）；2026-12 全月 braked e=1.0875。**但 guardrail 對融資利率的崩潰點是 3.99%/年**：5.5% → Kelly 19.68pp FAIL；6.0% → 19.60pp FAIL；T+2 → 17.77pp FAIL。
- **G3（paper 到小資金實盤證據）**：2026-12 為第 1 個 paper 月，MTD −0.8312%（z −0.66，回測 59 月分布第 25 百分位）；official `/tmp/fix145` ledger 20261231 仍 PENDING（promotion 4/5，repin ⑤ 未執行）→ promotion 尚未發生。
- **G4（研究決策有紀錄可查）**：本 note 為第 2 篇；checker 需 exit 0。

## Cheapest falsifying check

Rung 2（measure what exists）：直接用已同步的 `data/2026-12-31`（fix152/154/158/159）、`data/ref/{fix126,fix145,fix156}` 執行三類計算，不新建置、不改引擎：
1. 以 `precomp_fix126.pkl` 的 legs + 復刻 `window_metrics`（scan_fix126.py）重算 winner，改 `FIN_DAILY` 做融資敏感度（0/1.5/3/5.5/6/8%），並把 q 平移一日做 T+2 敏感度；逐項檢查 thresholds。
2. 用 `ledger.csv` 逐步重算 NAV 鏈、dd（以隱含高水位 4.96766 計算）、state/e 與融資項。
3. 用 `fetch_full_1231.json` 逐檔比對 r2 決策 core p0 與 mc 活躍股；比對 r1/r2 與 runner 決策；以 12-31 成交額做容量/整股檢核。

## Evidence

**A. 重現 winner（method：python 重算，見上）**：`mom` 與 results.json winner_ev.monthly 最大差 2.2e-16、daily_nav 6.7e-16；total 3.572806、CAGR 36.2305%、es_m −6.90%、mdd_d −21.15%、dur_d 210、switches 31 → results.json `checks` 全 true（cagr_margin 0.3623≥0.2275、cvar_m −0.069≥−0.08、cvar_d −0.0243≥−0.03、sterling 3.94>2、kelly f* 0.5326 餘量 21.39pp、sortino 4.88、omega 4.28、recovery 39.0/16.9、duration 210/8）。PF 1.5× = 3.70、2.0× = 3.11（winner_cost passed true）。

**B. 融資與延遲敏感度（同一模擬、只改 fin 或 q 平移；guardrail 為 kelly_margin ≥ 20pp）**

| 情境 | CAGR | mCVaR | dCVaR | Duration 日/月 | f* | Kelly 餘量 | 9 checks |
|---|---:|---:|---:|---:|---:|---:|---|
| base fin 1.5% | 36.23% | −6.90% | −2.43% | 210/8 | 0.5326 | 21.39pp | 全過 |
| fin 3.0% | 35.66% | −6.91% | −2.43% | 211/8 | 0.5302 | 21.15pp | 全過 |
| fin 5.5% | 34.78% | −6.63% | −2.42% | 211/8 | 0.5155 | **19.68pp** | Kelly FAIL |
| fin 6.0% | 34.62% | −6.64% | −2.42% | 214/8 | 0.5148 | **19.60pp** | Kelly FAIL |
| fin 8.0% | 34.16% | −6.65% | −2.42% | 214/8 | 0.4995 | **18.07pp** | Kelly FAIL |
| T+2 + fin 1.5% | 35.84% | −7.09% | −2.43% | 210/8 | 0.4964 | **17.77pp** | Kelly FAIL |
| T+2 + fin 5.5% | 34.39% | −6.78% | −2.42% | 211/8 | 0.4919 | **17.32pp** | Kelly FAIL |

二分搜尋得 Kelly 餘量 ≥ 20pp 的融資利率上限 = **3.99%/年**。與 fix156 記載的 T+2 −1.72pp CAGR、Kelly 19.37% 方向一致（本處以 q 平移一日實測）。

**C. 12-31 FINAL 帳本重算（fix158/ledger_closeout/ledger.csv）**：22 列（20261201..20261231）；由 ENTRY nav 4.572806175103186、dd −7.9485% 反推高水位 4.96766；逐日 nav 鏈重算最大差 8.9e-7（6 位小數捨入）；dd 22/22 一致（末列 −0.087136）；state 全 braked、e 全 1.087500、switch_cost 0；fin 5.21e-6 = 0.0875×0.015/252；Dec MTD −0.8312%。closeout 與 runner ledger 僅 20261231 一列不同：x_mc −0.00063511 vs −0.00048232（nav 4.534797 vs 4.534888，差 9.1e-5）。

**D. 2027-01 決策橫截面（fix159/decision_20261231_r2.json + fetch_full_1231.json）**：r2 core 8 檔 p0 全部等於 12-31 收盤（2357 801.0、2382 283.5、2603 271.0、2881 127.0、2882 94.4、2887 30.65、2891 57.9、6669 1580.0）；mc 43 檔活躍股 43/43 存在於 12-31 橫截面；r1 core 用了 12-17 舊價（2603 252.0、2891 54.6、6505 74.3）且 6505 OUT/2382 IN；runner 決策 core = r2，effective_price_check 34/34 passed，effective_date 20270104（元旦週五 → 次週一，inferred）。cross_section：1,789 候選 / 1,787 有 12-31 列 / 2 no-row（2314、6674，皆遠低於 top-30 市值門檻 569.6B）。

**E. 容量與整股（NAV 20M、braked e=1.0875）**：core 每檔目標 20M×0.62×1.0875×0.10625 = 1.433M；8% ADV 需 ADV ≥ 17.91M/日；8 檔 12-31 成交額 1.38B–6.32B（訂單佔 0.02%–0.10%），遠在門檻內。整股捨入：6669 1580 元 → 0.91 張 → 1 張 1.58M = 7.90% NAV（目標 7.16%，+0.74pp）；2357 801 元 → 1.79 張 → 2 張 1.60M = 8.01%（+0.85pp）；其餘 6 檔在 ±0.4pp 內。

**F. 運作與資料狀態（fix154/run/status.json、freshness.json、fix159 decision data_freshness）**：runner exit 77 PENDING（6 檔零成交權值股 1213/1516/1538/3288/5487/6236 與 3 個指數列 pending）；tx_dead_loud true；finlab_tx 最新 20260609（stale）、tx_recon 20261130（stale）、twii_tr stale、precomp_frozen stale、pr_events stale（設計上為資訊性、不作 gate）；tx 腿 live-recon 00631L（訊號 20261231）vs booked-frozen 0050（訊號 20260609）；^TWII 12-31 缺 → benchmark 對照 PENDING-INDEX；official fix145 仍 20261231 PENDING（promotion 4/5）。fix156 記載 OOS 2019–2021：CAGR 33.51% vs TWII 27.70%、8/10（mCVaR −8.64%、Sterling 1.69 兩項尾部 FAIL）；最新一個 paper 月（2026-12）MTD −0.8312%，優於 ^TWII 價格指數 −4.970%（基準為價格指數，非總報酬）。

## Verdict and next step

**Adapt.** 在凍結的 1.5%/年融資假設與 T+1 執行下，12-31 FINAL 帳本、r2 決策與 9 項 guardrail 全部可重現且一致（CAGR 36.23%、Kelly 餘量 21.39pp、frozen 7/7）；但實際台股融資利率 5–6%/年會使 Kelly 餘量降至約 19.6pp（低於 20pp 門檻，崩潰點 3.99%/年），T+2 執行降至 17.77pp，且存在四項缺口：整股捨入（6669 +0.74pp NAV）、closeout 與 runner 的 20261231 x_mc 不一致、r1 舊橫截面未被 validate 攔下（r2 才修正）、tx 資料源停在 2026-06-09 與 ^TWII 對照未補齊（promotion ⑤ 未執行）。可行動的修改：(1) 以券商實際融資利率重跑 winner 選擇，若 >3.99% 則須下調 effective exposure 或槓桿使 Kelly 餘量回到 ≥20pp；(2) 把 fix159 的全候選 effective_price_check 納入 canonical closeout/validate；(3) 收斂 closeout/runner 兩條 ledger 路徑；(4) 實盤前確認 T+1 硬成交與 6669 整股超重處理；(5) promotion ⑤ 由人工 audited repin 執行。下一步：上述 (1)-(4) 修正後重跑並以 G1/G2 門檻量測 Outcome。
