**Verdict: CONFIRMED, medium confidence.** The r4 model is sound. Its key revenue and cost figures trace to the Q3/2026 filing, cost of goods moves with revenue in every scenario, and I re-ran the model and got the same centre of 28,345. The main weakness is not in the arithmetic. The report extrapolates 9-month and Q3 revenue without asking whether that growth was bought with credit to two customers.

- **Independent check:** I re-ran `model_r4.py` and every output matched, including the centre, the P10–P90 values, all sensitivities and the r3c control of 27,474. The md5 hashes match the lock file. I checked the filing page image `q3_p33.png` (notes 23–25) against `lines.json`: product revenue 5,383.777, goods 852.580, deductions 38.977 and product cost of goods 5,099.238 all match exactly. I recomputed the 9M/26 gross margin by hand: (6,205.25 − 5,952.88) / 6,205.25 = 4.07%.
- **Revenue check (attack 9):**

  | Measure | Revenue |
  |---|---|
  | 2025 actual | 7,319 |
  | Trailing 12 months | 7,850 |
  | Company plan 2026 | 6,450 (96% already reached after 9 months) |
  | Q3 ×4 | 8,555 |
  | Base forecast (9M ×4/3) | 8,274 |

  The base sits 3.3% below Q3 ×4, and the report gives a quantified reason: Q3 product sales were 10.8% above the H1 quarterly average, and Q4/25 product sales were only 1,235.
- **Margin check:** the implied gross margin is 2.5% (bad case), 3.6% (base), 4.3% (good case), against 4.07% for 9M/26 and 4.60% for Q3. The low base comes from a 10-year cycle median, and the report itself flags that this median mixes in more low-margin trading. The alternative mixes are quantified (+1,025 to +3,936) and kept out of the centre.
- **Too high:**
  - **Receivables tied to the revenue base:** receivables rose from 262.6 to 651.1 bn, 74% owed by two customers, while operating cash flow for 9M/26 was 40 vs 609 a year earlier. Revenue at 9M ×4/3 and Q3 ×4 is extrapolated without asking whether that growth was credit-funded. If about 400 bn of it does not recur, the centre falls by about 1,000, roughly 3.5%.
  - **Land lease to 2051:** EPV assumes the core business runs forever, but the factory land lease ends in 2051 (shown on the same filing page). Valuing it as a 25-year stream instead takes about 4% off core value, around −2.3% of the centre.
  - **SG&A:** base SG&A of 1.5% is below the current 1.62–1.65%, worth −907 to −1,134.
- **Too low:**
  - **Discount rate:** r = 13.5% is above the 12.3–13.4% cost-of-equity band, worth +141 to +1,851.
  - **Base margin:** the base margin probably understates the current mix, since the line-weighted average gives +1,025.
  - **Unused upside:** the Q3 run-rate and margin upside is quantified but not included in the centre.
- **Missing items (attack 8):**
  - **Already covered:** capex, environmental capex, the welfare/bonus fund, minority interest, the 2051 land lease, the share count (inherited from r3c), the r3c accounting reconciliation (0 violations; r4 changes only the P&L) and the related-party note.
  - **Bounded and not published by the company:** the product split, the age of receivables, the associate's financial statements, extra land-fee obligations and Legend City project economics. Each is bounded and has a trigger in the change-condition table.

None of the weaknesses alone exceeds 5% of the centre. I did not look up any market price or open any price-zone ledger. I did not read the report's `post_lock/` folder (it holds a peer file) or check how the report's centre compares with the market.

<<<VERDICT_JSON>>>
{
  "case_topic": "VGS r4 (V10 core pipe/steel revenue & COGS rebuild), centre 28,345 đ/cp",
  "verdict": "CONFIRMED",
  "confidence": "medium",
  "mode": "DD_GENERAL",
  "model_integrity": "CONFIRMED",
  "disclosure_gap_tier": "MEDIUM",
  "disclosure_gap_items": ["product split pipe vs sheet (khong_cong_bo)", "aging of 481.2bn concentrated receivables (2 customers)", "28.6% associate financial statements", "additional land-fee obligation Legend City", "Legend City total investment/revenue/sales schedule (NPV=0 untestable)"],
  "checks": {
    "discriminator_cherry_picking": "na — not a fear-buy/§2.5 claim",
    "scandal_migration_risk": "pass — governance/legal WARNINGs carried from r3c §11, kept out of centre; nothing new in r4 scope",
    "optimistic_comp_sotp_bias": "pass — no comps; SOTP blocks inherited from r3c; holding discount 20/30% shown (−2,825/−4,238)",
    "data_provenance": "pass — lines.json matches Q3/2026 consolidated filing notes 23–25 to the VND (page image q3_p33); md5 lock verified; model rerun matches every reported figure",
    "liquidity_capacity_realism": "na — no sizing claim",
    "confirmation_bias_flipflop": "pass — +871 vs r3c fully explained by revenue lines (control assert 27,474 reproduced); price-zone ledger not opened per blind rule; report discloses author saw an old reference price before lock",
    "exit_discipline_gap": "na — no position/sizing claim; change-condition table two-sided present",
    "missing_items": "pass — capex maintenance/env (r3c sens), welfare/bonus fund stock+flow, NCI, share count 61,524,155 (r3c), reconcile 0 violations, related-party note checked in r3c, cash dividend history. Minor: land lease expiry 2051 inside perpetual EPV (finite 25y annuity ≈ −4% of core EPV ≈ −650 đ/cp, <5%) not stated",
    "cost_and_margin": "pass — revenue: 2025 7,319 / TTM 7,850 / plan 6,450 (9M 96%) / Q3x4 8,555 / 9Mx4/3 8,274 base; base < Q3x4 by 3.3% with quantified reason (Q3 product 1,905 vs H1 avg 1,720; Q4/25 1,235). Implied GPM bear 2.5% / base 3.6% / bull 4.3% vs 9M26 4.07%, Q3 4.60% (recomputed: 252.38/6,205.25); COGS = rev×(1−GPM) in all scenarios and ±10% revenue sensitivity; no year-by-year margin step; base gap to 9M justified by 10y TTM median 3.60% with mix bias disclosed and line-mix alternative +1,025 quantified. Legend City NPV=0 implied ~72bn/yr NPAT stated (V10d) but untestable",
    "symmetry": {"too_high_checked": 5, "too_low_checked": 5, "too_low_items": ["r 13.5% above Ke band 12.3–13.4% (+141 to +1,851)", "10y GPM median biased low by trading mix (line-avg 3.86% +1,025)", "Q3 run-rate revenue 8,555 only in bull (+ partial)", "SG&A 1.28% FY25 level (+1,663)", "maintenance capex = D&A, no upside bonus — checked, no basis for higher"]}
  },
  "independent_verification": "Re-ran model_r4.py: centre 28,345, P10–P90, all sensitivities and r3c control 27,474 match. md5 of V10_assumptions/lines/model_r3c match LOCK. Q3/2026 filing page image notes 23–25: 9M26 goods 852.580, product 5,383.777, service 7.874, deductions 38.977, COGS 846.269/5,099.238/7.370 — exact match; 9M26 blended GPM 4.07% recomputed.",
  "killer_objection": "Revenue base (9Mx4/3) and bull (Q3x4) extrapolate a period in which receivables rose 262.6→651.1bn (74% two customers, one 8.0→284.5bn) and 9M operating cash flow collapsed 609→40bn; revenue quality is not linked to the receivable WARNING. If ~400bn of 9M sales is non-recurring channel/credit-funded, centre ≈ −1,000 (~3.5%), plus SG&A 1.5% below current 1.62–1.65% (−907/−1,134).",
  "recommended_followups": ["Link receivable concentration to revenue run-rate: sensitivity with the two customers' incremental sales removed", "Add finite land-lease (2051) EPV sensitivity", "Q4/2026 filing: test revenue ≥2,100 and receivable collection jointly", "Align SG&A base with the same through-cycle logic as GPM"],
  "summary": "The r4 rebuild changes only core revenue and cost of goods. It is arithmetically correct, reproducible and source-traced: filing figures verified against the page image, md5 lock intact, centre 28,345 reproduced. Cost of goods moves with revenue everywhere, and the base forecast below Q3x4 and below the YTD margin both have quantified, disclosed reasons, with the opposite-direction alternatives shown as sensitivities. Downside risks (credit-funded revenue tied to the concentrated receivables, a finite land lease, SG&A below the current level) and upside risks (r above the cost-of-equity band, a trading-mix-biased margin median) each stay under 5% of the centre and roughly offset. Model integrity is confirmed; the company's unpublished items are bounded and have triggers in the change-condition table, so the disclosure gap is MEDIUM."
}
<<<END_VERDICT>>>