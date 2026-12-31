# Design Principles — 四腿複合策略（example）

The durable decision rules for the 8299 four-leg composite strategy
(paper-trade system, F164A frozen config promoted 2027-01-01). In priority
order: when two principles conflict, the earlier one wins. Agents load this
file before proposing options on any tradeoff. Humans approve changes to it.

## P1 — 凍結贏家優先於再優化

**Rule:** 當新變體或重新調參與凍結贏家（exposure 76.875%、L 2.0、topN 8、H 120、brake_drop −50pp、braked_eff 1.0375、braked_raw 26.875%、dsr_n 6,319,216）衝突時，除非候選通過全部十項預先註冊指標且勝過預先宣告的 gate，我們維持凍結贏家不變。
**Because:** 156 輪研究與 6.32M 次試驗已讓樣本期高度過擬合；事後調參只增加 trials，不是新證據。
**Example:** fix164 只改 brake_drop −45pp→−50pp，仍須先寫 pre_reg 再跑一輪 gate（DSR N 6,319,215→6,319,216），通過並經人工簽核才於 fix165 promote。

## P2 — 時點知識優先於方便資料

**Rule:** 當方便資料會造成 lookahead（同日收盤成交、年報在公告期限前使用、盤中未定案 bar）時，我們採用有時點落差的 PIT 值，即使回測因此變差。
**Because:** 偷看未來會把普通的邊際報酬變成不可交易的假象。
**Example:** 3% 回檔訊號以收盤計算、次日開盤成交；fix159 全候選橫截面改正 fix158 用 12-17 舊價的決策（6505 OUT、2382 IN）。

## P3 — 缺資料就 PENDING，絕不補零

**Rule:** 當必要的價格、bar 或決策輸入缺失或尚未定案時，我們標記 PENDING 並停止依賴它的步驟；絕不補零、絕不代用過期值。
**Because:** 捏造的數字會靜默污染所有下游指標，事後也分不清是真是假。
**Example:** 2026-12-31 closeout 在 12-31 收盤未到時以 exit 77 等待；^TWII 缺 bar 時對照欄留在 PENDING-INDEX，不拿 12-30 舊值硬算。

## P4 — 摩擦與容量先扣，再談績效

**Rule:** 當候選的毛報酬更好、但扣掉真實成本、滑價與 ADV 上限（單筆 ≤8% ADV、NAV ≤20M）後變差或失敗時，我們 reject 或 adapt 它。
**Because:** 這套策略交易微股與事件股，成本與容量主導結果；2× 成本壓力與 T+2 延遲都會讓 gate 失敗。
**Example:** PF 1.5× 3.70 / 2.0× 3.11（門檻 1.3）；原設定 fin 5.5% T+2 時 Kelly 餘量 17.32pp 跌破 20pp，融資利率斷點 3.98–3.99%/年。

## P5 — 風控與稽核門檻優先於頭條報酬

**Rule:** 當較高 CAGR 的候選違反風控或稽核 guardrail（CVaR、Duration ≤8 個月、Kelly 餘量 ≥20pp、PENDING 紀律、frozen SHA）時，我們選擇 CAGR 較低但十項全過的方案。
**Because:** 專案已刻意放棄未煞車 1.54× 槓桿的約 50% CAGR 換取較小尾部；guardrail 才是這條權益曲線可投資的原因。
**Example:** 原 drop −45pp 在 fin 5.5% 下 CAGR 34.78% 仍勝大盤但 Kelly 餘量 19.68pp FAIL → 改 drop −50pp（33.83%、餘量 23.54pp）而非放行。

## P6 — 全流程一鍵可重現

**Rule:** 當手動改輸出比較快時，我們改輸入或腳本並重跑有 pinned SHA 的 gated pipeline，而非手改結果。
**Because:** 這個專案每一次靜默漂移都來自人工或順序相依的步驟（float-assoc、路徑排序、12-17 舊橫截面）。
**Example:** SHA gate 7/7 不符即中止；two-build 位元一致（ledger.csv sha16 224ca7ea、ledger.json sha16 039e1ed7）；validate 388/0、test_paper137 10/10 後才落地。

## P7 — 可測量的先量，人類判斷才問人

**Rule:** 當問題可由資料判定時，先跑最便宜可否證它的檢查再決定是否建置；當剩下的是風險胃口或資本投入時，呈現證據並詢問人類。
**Because:** 代理量測便宜，人類判斷是唯一無法自動化的輸入。
**Example:** fix164 先以 pre_reg + 固定窗重算否證/證實候選，是否 promote 於 fix165 仍由人類批准。

## P8 — 單一真相來源

**Rule:** 當同一規則、定義或設定出現在多處時，保留一個 canonical 檔案並連結引用，而不是複製。
**Because:** 副本會漂移；runner 與 closeout 的 ledger 腳本、決策欄位都曾因重複實作而分岔。
**Example:** 策略參數以 paper136 的 frozen config 區塊與 fix164 pre_reg 為準；治理文件為 PRINCIPLES.md、GOALS.md、docs/research/；JUDGMENT-CONDITIONS.md 只引用不重定義。

## Changelog

- 2026-12-31 — 初始 8 條，使用者於三技能流程簽核表單批准。
- 2027-01-01 — F164A promote 後更新凍結配置（drop −50pp、braked_eff 1.0375、braked_raw 26.875%、dsr_n 6,319,216）與 P5/P6 範例。
