# Four-leg composite strategy (worked example)

A worked example from a real paper-trade project: the 8299 four-leg composite
strategy, frozen at configuration **F164A** (promoted 2027-01-01). It shows
what the three elemental skills produce for a quantitative trading project —
and, in particular, what the project's **judgment conditions** look like when
a strategy has to be decided by an agent without re-asking a human every day.

## Files

| File | What it holds |
|---|---|
| [`JUDGMENT-CONDITIONS.md`](JUDGMENT-CONDITIONS.md) | 判斷條件 — the current frozen configuration, the 10 pre-registered reference metrics with thresholds, the four-leg method, the mathematical/physical meaning of the composite and the brake, and the adopt / adapt / reject / ask conditions |
| [`PRINCIPLES.md`](PRINCIPLES.md) | P1–P8: durable decision rules (frozen winner first, PIT data, PENDING not zero-fill, friction/capacity first, guardrails over headline CAGR, reproducible pipeline, measure before asking, single source of truth) |
| [`GOALS.md`](GOALS.md) | G1–G4 with measured baselines (2027-01-01), targets, guardrails, and exact measurement commands; four subsystem goals that trace to them |
| [`docs/research/`](docs/research/) | Three verdict notes: the 12-31 closeout run (`adapt`), the feasibility stress test (`adapt`), and the feasible variant brake_drop −45pp → −50pp (`adapt`, outcome shipped) |

## The strategy in one paragraph

Four risk-premium legs on Taiwan equities, unlevered composite
`q = 0.62·core + 0.38·(0.375·(pr + mc) + 0.25·tx)`:
**core** (62%) is a monthly value/dividend top-8 of the 30 largest listed
firms (low PE, low PB, high dividend yield, 0.5% band, 85% invested);
**pr** (14.25%) buys the first >3% down-close of a disposed-security event and
sells at the open after release; **mc** (14.25%) buys the smallest 30 listed
firms after a >3% daily drop and holds each daily cohort for H=120 trading
days; **tx** (9.5%) switches 0050 / 00631L (2× ETF) on the 252-day percentile
of retail long/short positioning. Exposure is `EFF = 1.5375` (raw 76.875% ×
L 2.0) in normal state and `BRAKE_EFF = 1.0375` in braked state, driven by a
high-water-mark drawdown hysteresis (enter at dd ≤ −2.6%, release at
dd ≥ −0.3%). Every signal is computed at the close and executed at the next
open (T+1).

## Frozen F164A numbers (2022-01..2026-11, 59 months)

| Scenario | CAGR | mCVaR | dCVaR | Duration | Kelly margin | Gates |
|---|---:|---:|---:|---:|---:|---|
| fin 1.5% T+1 (baseline) | 35.01% | −6.68% | −2.35% | 211/8 | 26.40pp | 10/10 |
| fin 5.5% T+1 | 33.83% | −6.37% | −2.34% | 211/8 | 23.54pp | 10/10 |
| fin 6.0% T+1 | 33.70% | −6.37% | −2.34% | 211/8 | 23.47pp | 10/10 |
| fin 5.5% T+2 | 33.47% | −6.48% | −2.34% | 211/8 | 22.46pp | 10/10 |
| OOS 2019–2021 (fin 5.5%) | 31.59% vs ^TWII 27.70% | −8.47% | −2.40% | 126/8 | 29.21pp | 8/10 |

The 2019–2021 out-of-sample replay wins overall but fails the two tail gates
(CVaR and Sterling), and 2019 alone lagged ^TWII by 20pp because all four legs
underperformed in a growth-led, event-scarce, choppy market. Treat the
strategy as a non-all-weather, capacity-limited research prototype — not a
validated live mandate.

## Run the checker

```bash
python3 tools/elemental.py check examples/four-leg-strategy --strict --as-of 2027-01-01
python3 tools/elemental.py audit examples/four-leg-strategy
```

CI runs the strict check as of 2027-01-01, same as the photo-backup example.

## Provenance

Paper-trade system on FAEX1 under `/tmp/fix*` (rounds fix126 → fix166).
F164A = fix126 frozen winner with `brake_drop` −45pp → −50pp, gated in
fix164 and promoted in fix165 (validate 388/0, test_paper137 10/10, frozen
SHA 7/7, DSR trials N 6,319,215 → 6,319,216). This example is a snapshot; it
is not investment advice.
