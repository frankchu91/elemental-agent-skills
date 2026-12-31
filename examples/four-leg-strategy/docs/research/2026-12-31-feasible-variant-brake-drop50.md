# Research: 最可行的改寫 — brake_drop −45pp → −50pp（其餘全部凍結）

- **Date:** 2026-12-31
- **Verdict:** adapt
- **Ask from:** 使用者：「那你可以幫我改寫讓它可行嗎？或者目前最可行的方法是哪一個？」
- **Outcome:** shipped — round fix164 (2027-01-01) gate ADOPT_CANDIDATE；round fix165 (2027-01-01) promotion executed：paper136 DROP −0.50 / braked_eff 1.0375 / MD128 reference_165.md / dsr_n 6,319,216，fix136 results.json 更新，7 個 sha gate pins 重釘；validate 388/0、test_paper137 10/10；fix145 ledger.csv sha256 224ca7ea…、ledger.json 039e1ed7…（20261231 FINAL）與 2027-01 decision r3 已 promote。G2：fin 5.5% Kelly 餘量 19.68pp → 23.54pp、CAGR 34.78% → 33.83%（guardrail CAGR ≥22.75% 仍過）、mCVaR −6.63% → −6.37%、dCVaR −2.42% → −2.34%。

## Claim

「把凍結贏家的煞車加碼幅度 `brake_drop` 由 −45pp 改為 −50pp（exposure 76.875%、L 2.0、topN 8、H 120、core_w 0.62、dip 3.0%、brake −2.6%、release −0.3% 全部不變），可在券商實際融資 5.5–6.0%/年（以及 T+2 執行壓力）下讓 2022-01..2026-11 的 10 項預設 gate 重新全過（Kelly 餘量 ≥20pp、CAGR ≥22.75% 且勝 ^TWII 21.75%），且 2019–2021 OOS 維持不劣於凍結贏家的 8/10 與勝 ^TWII → 是目前最可行且有緩衝的改寫。」

事先訂定的門檻：
- **adopt**：候選在 fin 5.5% 與 6.0% 下 10 項 gate 全過（Kelly 餘量 ≥20pp、CAGR ≥22.75% 且 > ^TWII），T+2 壓力下也全過，且 OOS 2019–2021 ≥8/10 且 CAGR > ^TWII。
- **reject**：找不到在 fin 5.5% 仍 10/10 且 CAGR ≥22.75% 的參數變更。
- **adapt**：找到參數變更但需附帶操作條件或仍有 OOS 尾部缺口 → 以變更 + 條件建議、待人工簽核。

## Principles check

- **P5（風控與稽核門檻優先於頭條報酬）**：直接把 Kelly guardrail 拉回門檻以上，而非接受 19.68pp 的「差不多」；選 −50pp（餘量 23.5pp）而非剛好擦線的 −46pp（20.73pp）。
- **P1（凍結贏家優先於再優化）**：這是新的候選變體，**不動**現有凍結檔案；依 P1 需先人工批准並以預先註冊 gate 重新跑一輪（DSR trials N 由 6,319,215 起算 +1），通過才可取代凍結贏家。未簽核前凍結贏家維持 76.875%/topN 8/H 120/drop −45pp。
- **P4（摩擦與容量先扣）**：以券商真實融資 5.5%/6.0%/年與 T+2 延遲作為評估條件，而非只比頭條 CAGR。
- **P6（全流程一鍵可重現）**：IS 用同一 `precomp_fix126.pkl` 與 `window_metrics` 重算；OOS 用 `/tmp/fix131/oos131.py` 的沙盒副本（`/tmp/cand_drop50/oos_cand.py`，只改 DROP/FIN_DAILY/BRaked_EXPO）重跑同一引擎。
- **P3（缺資料 PENDING）**：本輪未觸及任何資料補零；^TWII 對照仍 PENDING-INDEX。

## Goals check

- **G2（風險 guardrail 全綠）**：baseline（fin 5.5%）Kelly 餘量 **19.68pp FAIL**、CAGR 34.78%；候選 drop −50pp（fin 5.5%）Kelly 餘量 **23.54pp PASS**、CAGR **33.83%**（仍 >22.75% 且勝 ^TWII）、mCVaR **−6.37%**（原 −6.63%）、dCVaR **−2.34%**（原 −2.42%）、日 MDD **−20.5%**（原 −21.3%）、Duration 211/8、sterling 3.88；10/10 gate PASS。T+2 + fin 5.5%：CAGR 33.47%、Kelly 餘量 22.46pp、10/10 PASS。fin 6.0% T+1：33.70%、23.47pp、10/10 PASS。
- **G3（paper → 小資金實盤）**：修改後 G2 在現實融資下成立，掃除小資金試跑的主要 guardrail 阻礙；2026-12 paper 月不變（−0.8312%）。
- **G1（週期帳本與決策）**：不變（引擎資料與 12-31 帳本未動）。
- **G4（研究決策有紀錄）**：本 note 為第 3 篇；checker 需 exit 0。

## Cheapest falsifying check

Rung 4（offline eval，固定窗口）：
1. 用 `precomp_fix126.pkl` 的凍結四腿報酬，掃 `drop ∈ {−45,−46,−47,−48,−49,−50,−52,−55,−60} × {fin 1.5%, 5.5%, 6.0%} × {T+1, T+2}`，只改 `HIGH/LOW`、`fin` 與 braked raw 參數 → 每格檢查 9 項 gate。
2. 把 `oos131.py` 複製成遠端沙盒 `/tmp/cand_drop50/oos_cand.py`（DROP=−0.50、BRaked_EXPO=EXPO−0.50、FIN_DAILY=0.055/252，跳過與舊贏家的 replica assert），重跑 2019–2021 OOS 36 個月與 cost 1.5×/2× 壓力。

## Evidence

**A. drop 掃描（exposure 0.76875、L 2.0 不變；braked_eff = 1.5375 + drop；braked_raw = 0.76875 + drop）**

| drop | BRaked_eff/raw | fin 1.5 T+1 CAGR / Kelly 餘量 | fin 5.5 T+1 CAGR / Kelly 餘量 | fin 6.0 T+1 | T+2 fin 5.5 |
|---|---|---|---:|---:|---:|
| −45pp（原） | 108.75% / 31.875% | 36.23% / 21.39pp PASS | 34.78% / **19.68pp FAIL** | 34.62% / 19.60pp FAIL | 34.39% / 17.32pp FAIL |
| −48pp | 105.75% / 28.875% | 35.60% / 24.43pp PASS | 34.21% / 21.49pp PASS | 33.99% / 21.39pp PASS | 33.84% / 20.41pp PASS |
| **−50pp（建議）** | 103.75% / 26.875% | 35.01% / 26.40pp PASS | **33.83% / 23.54pp PASS** | 33.70% / 23.47pp PASS | **33.47% / 22.46pp PASS** |
| −52pp | 101.75% / 24.875% | 34.55% / 28.41pp PASS | 33.52% / 25.62pp PASS | 33.40% / 25.56pp PASS | 33.17% / 24.55pp PASS |
| −60pp | 93.75% / 16.875% | 32.34% / 34.95pp PASS | 31.39% / 33.52pp PASS | 31.28% / 33.46pp PASS | 31.07% / 32.46pp PASS |

−47pp 在 T+2 fin 5.5% 為 19.41pp FAIL（未過）；−48pp 是最小通過值（T+2 餘量 20.41pp）；−50pp 提供 22.4–23.5pp 緩衝、CAGR 僅比原設定少 0.95pp（fin 5.5%）。fin 3.98% 時原設定 Kelly 餘量 20.99pp PASS；3.99% → 19.70pp FAIL（斷點在 3.98–3.99%/年）。

**B. OOS 2019–2021 replay（遠端沙盒 `/tmp/cand_drop50/oos_cand.py`，drop −50、fin 5.5%，引擎 `build_fix126.py compute_precomp` 重跑，50 秒）**
- IS 2022-01..2026-11：CAGR 33.83%、mCVaR −6.37%、dCVaR −2.34%、Kelly f* 0.5041 / 餘量 23.54pp、MDD 月 −8.73% / 日 −20.45%、Duration 211/8、switches 31 → **10/10 gate PASS**。
- OOS 2019-01..2021-12（36 月 / 731 日）：CAGR **31.59%** vs ^TWII 27.70%（+3.89pp）、Kelly 餘量 **29.21pp PASS**、mCVaR **−8.47% FAIL**（k=2）、Sterling 1.64 **FAIL**、dCVaR −2.40% PASS、Duration 126/8 PASS、PF 1.5× 3.68 / 2.0× 3.19 → **8/10**（與凍結贏家 OOS 同為 8/10、同樣是 mCVaR 與 sterling 兩個尾部 gate 失敗；OOS 原始 33.51%、mCVaR −8.64%、sterling 1.69）。
- OOS 敏感度：32 月（2019-05+）33.67%、tx-cold 30.78%；cost ×1.5 → 28.76%（PF 3.68）、×2.0 → 24.91%（PF 3.19）。

**C. 其他被否決的改寫（fin 5.5%）**
- L=1.5（eff 1.153）：CAGR 21.81%、Kelly 17.77pp → CAGR < 22.75% 且 Kelly FAIL，reject。
- 完全無槓桿 L=1.0：CAGR 13.22%、Duration 11 月、Kelly 17.58pp → 4 項 FAIL，reject。
- raw exposure 0.65 / L=2.0 / drop −45：CAGR 26.63%、Kelly 30.39pp、10/10 過但 CAGR 少 7.2pp，劣於 drop −50。
- raw exposure 0.60 / L=2.0：CAGR 23.69% 過但遠低於 drop −50。

## Round 164 execution (2027-01-01)
Pre-registered candidate gate round executed on FAEX1 (`/tmp/fix164/`, delivered to 100.64.12.27:8099 as `fix164.html`): pre_reg.json written first (sha `1e146a2df7fc7064`), replica check PASS (maxdiff 0.0), IS 10/10 in all four required scenarios (fin 5.5/6.0%, T+2), OOS 2019-2021 8/10 with CAGR 31.59% > ^TWII 27.70% → **ADOPT_CANDIDATE**. Frozen pins 7/7 intact, official `/tmp/fix145` untouched, DSR N 6,319,215 → 6,319,216 (1 trial).

## Verdict and next step

**Adapt.** 目前最可行的改寫是 **只改 `brake_drop`：−45pp → −50pp**（其餘參數全部凍結）：fin 5.5%/6.0% 與 T+2 下 IS 10/10 全過（Kelly 餘量 22.4–23.5pp）、CAGR 33.3–33.8% 仍勝 ^TWII，OOS 維持 8/10 與勝大盤（尾部兩個 gate 仍失敗，與原贏家相同，屬結構性限制而非本次改寫惡化）。若券商融資 ≤3.98%/年，則可不改、維持原凍結贏家（Kelly 餘量 20.99pp、CAGR 35.3%）。**改寫須依 P1 人工批准並以預先註冊 gate 在 canonical 引擎跑一輪**（DSR N +1 = 6,319,216），並持續要求 T+1 硬成交、全候選 cross-section freshness gate、ledger 路徑收斂、tx 資料源修復與 promotion ⑤ 人工 repin。下一步：人工簽核 → 建立 pre-registered candidate 包 → canonical round 重跑 → 記錄 Outcome。Round 164 已執行並回報 ADOPT_CANDIDATE（見上）；後續 promotion ⑤ 待人工 repin 後再更新 Outcome。
