**Verdict: CONFIRMED, with medium confidence.** The model has no published-filing omission, double count or V4 breach big enough to move the centre by more than 5% in either direction. The disclosure gap is HIGH: the Tân Lập licence term, its volume and the stone-only margin are all unpublished and they drive the valuation. I did not re-run the model.

**Numbers I checked against the Q3/26 filing, the AGM 2026 minutes and the model's own constants**
- 9-month gross profit 251,190,475,463 and revenue 659,386,521,056 match the consolidated income statement.
- Standalone 9-month profit after tax of 211,898,625,586 matches the standalone balance sheet.
- The AGM 2026 payout plan is 39/7/2/2/50, so 11% goes to funds shareholders don't own. The 2025 rate was 7 + 1.5 + 1.5 = 10%. Directors' pay comes out of profit after tax, so it is not counted twice.
- The equity bridge closes: 1,389.169 + 231.767 − 60 − 12.252 − 2.689 = 1,545.995. Dividend payable of 60 bn is on the balance sheet.
- Net financial position: 117.395 + 294.416 − 461.848 − 60 − 6.524 = −116.561.
- Model selling and admin cost (40 + 24 = 64 bn) matches the 9-month run rate (64 bn).
- Housing land is held at book value 30 bn, which is consistent with the NPV = 0 rule.

**Weak points, none above 5%**
- **Missing from the report text:** the AGM 2026 approved two housing projects, M&C Mỹ Phước (2.4 ha, on the brick-factory land) and M&C Long Nguyên (11.9 ha). The report doesn't mention them. The model is not affected because the land is at book value. Turning the factory site into housing could end the brick earnings, but that line is worth only about 9 bn EBIT a year.
- **Margin step:** the report says "no inherited margin step", yet the Tân Lập margin falls from 56.8% (2027) to 53.0% (2028). The drop comes from the price path inherited from the NNC model.
- **Possibly too high:**
  - Selling and admin cost of 64 bn/year is below the Q3 run rate ×4 (73 bn). Roughly −2.5% of centre if Q3 is the new normal.
  - The best BOT scenario runs 8 years, past the single press source's 2032 date. The base expectation is 5.2 years, so this is minor.
- **Possibly too low:**
  - r = 13.5% sits above the Ke band of 12.3–13.4% (worth up to +3.15%).
  - The 11% fund is applied to pre-interest cash flow, which overstates it.
  - 2027 gross profit of 320 bn is 4% below the 9-month run rate of 335 bn.
  - Q4 direct profit of 50 bn is below the 9-month average of about 57.6 bn.

Under rule V4 I did not compute NPV for the new mines, the industrial cluster or the housing projects.

<<<VERDICT_JSON>>>
{
  "case_topic": "MVC DD r5 (dd_v10_reval_20261130/MVC/REPORT_r5.md) — centre 16,174 VND/share before liquidity discount",
  "verdict": "CONFIRMED",
  "confidence": "medium",
  "mode": "DD_GENERAL",
  "model_integrity": "CONFIRMED",
  "disclosure_gap_tier": "HIGH",
  "disclosure_gap_items": [
    "Tân Lập licence term (END_A 2040/2035 unverified; marked as risk #1; scenario lattice + change-condition table present)",
    "Tân Lập stone-only volume and stone gross margin (MVC reports sales combining stone+brick+fuel; 1.30 Mm3 calibrated to 9M gross profit, grade C+; sensitivity 1.20/1.40 ±265)",
    "ĐT743C toll-collection term (Thanh Niên 06/05/2026 says 2032, single source; city buyback still under study; sensitivity 0 years −863 / 6 years +118)",
    "Total approved environmental restoration obligation (not published; deposit 4.08 bn and provision 3.0 bn already booked; illustrative sensitivity −105/−210)",
    "Share of NNC profit paid up to MVC as dividends (f 0/0.5/1, ±192)"
  ],
  "checks": {
    "discriminator_cherry_picking": "na — DD_GENERAL; the report makes no fear-buy/§2.5 claim",
    "scandal_migration_risk": "pass — §8 lists WARNING items (44.07%↔10.3% cross-ownership, same chairman, mandate to raise NNC stake to 51% [AGM 2026 item 4.4, verified in the minutes], related-party transactions [AGM item 5], ĐT743C buyback); post-05/11 legal scan found no sanction against the legal entity; nothing points to core assets/licences being seized",
    "optimistic_comp_sotp_bias": "pass — SOTP with NNC leg = NNC r4b (implied −0.3%), holding discount 0% base with 20% sensitivity (−1,157) disclosed; new mines/industrial cluster/housing land at book value (r8 bridge: B 389.7 after delay, housing land 30) under NPV0; no M&A comps used",
    "data_provenance": "pass — verified against BCTC HN/riêng Q3/26 + AGM 2026 minutes: gross profit 251,190,475,463 (HN line 741), revenue 659,386,521,056, standalone 9M NPAT 211,898,625,586 (riêng line 768), fund split 39/7/2/2/50 for 2026 and 7/1.5/1.5 for 2025 (=10%), dividend payable 60 bn, 2025 fund appropriation 8.577+3.676=12.252 = ktpl_appropriation in reconcile.json. Price-blind: assumptions_r3.json contains a price_expected field and post_lock/px.csv exists — neither was used",
    "liquidity_capacity_realism": "na — the report states only 2% NAV internal sizing; no fill/capacity claim to attack",
    "confirmation_bias_flipflop": "pass (limited) — I did not open dd_price_zones.json per the brief's blind constraint; internal r3→r4 bridge traced step by step (NNC −585 [new NNC r4b], Tân Lập +296 [reinterpretation, grade C+, self-declared no new data], funds −1,104/−192 [new AGM data, verified]); r5 changes no base",
    "exit_discipline_gap": "na — not a fear-buy; the two-sided change-condition table (§7) is present",
    "missing_items": "pass (note) — committed capex: 2 mines 1,500 bn (438.4 spent = CIP 431.86 + 6.56, counted once), cluster ≤500 under NPV0; share count 100m, no corporate action; non-equity funds 11% deducted (verified); dividend payable 60 + KTPL fund balance 6.524 deducted in net financial position; clean-surplus equity bridge closes exactly; no qualified-opinion text found in the available documents (the report does not state the FY25 audit opinion explicitly — minor); licence/BOT/restoration are unpublished and properly bounded. ABSENT FROM REPORT TEXT: AGM 2026 approved 2 housing projects (Mỹ Phước 2.4 ha on the Bến Cát brick-factory land, Long Nguyên 11.9 ha) — model holds land at book 30 bn (consistent with NPV0) so no centre effect; possible end of brick earnings at the Mỹ Phước site — brick/fuel/service line co_so only 9 bn EBIT ⇒ <3% of centre, not material",
    "cost_and_margin": "pass — (i) revenue: 2025 747 / 9M×4/3 879 / Q3×4 886 / plan 700 (beaten, rightly not used as anchor); model forecasts at gross-profit level by segment because stone revenue is not published. 2027 consolidated gross profit ~320 vs Q3×4 318 (in line) and 9M×4/3 335 (−4%, explained by 2027 price ~−1.4% vs implied 2026 and cost +3%). Breakdown checked: 9M gross profit 251.19 − BOT 25.67 − services 6.93 − fuel ~8 − brick ~10 ≈ stone 200.6/9M ⇒ 267.5/year vs model 255. (ii) Tân Lập margin 2027 56.8% (1.30×345.8=449.5 revenue, cost/m3 indexed +3%/yr and scaled with volume via fixfac — not held at an absolute number), 2028 structural branch 53.0%, cyclical ~34%; consolidated 9M 38.1%, Q3 35.9%; NNC stone 9M 54.3% / Q3 57.9%. (iii) The report's claim of 'no inherited margin step' is inaccurate: the 2027→2028 drop of −3.8pp comes from the NNC price path (inherited, with its own basis in the NNC DD) — a wording issue, shown openly in the table. SG&A 64 (40 Tân Lập + 24 other) = 9M×4/3 (64), below Q3×4 (73)",
    "symmetry": "{\"too_high_checked\": 7, \"too_low_checked\": 8, \"too_low_items\": [\"r 13.5% above the Ke band 12.3–13.4% (+0.25% to +3.15%, reported, not in base)\", \"11% fund computed on EBIT×(1−t) before interest ⇒ fund base overstated (small)\", \"2027 gross profit 320 below 9M run rate 335 (−4%)\", \"2028 price/margin step down inherited from NNC\", \"Q4 direct NPAT 50 vs 9M direct average ~57.6\", \"restoration deposit 4.08 not added (+43)\", \"housing land held at book 30 despite AGM approval (NPV0 ⇒ correctly not raised)\", \"future fund rate could fall back to 10% (+120/pp)\"], \"too_high_items\": [\"best BOT scenario 8 years beyond 2032\", \"SG&A 64 < Q3×4 73\", \"Tân Lập licence 2040 unverified\", \"1.30 Mm3 is a calibration, not a measurement\", \"brick earnings may end with the housing conversion\", \"fund 11% could rise\", \"long-term receivables 8.7→15.6 not explained\"]}"
  },
  "independent_verification": "Matched the filings: 9M gross profit 251.19 bn, revenue 659.39 bn, standalone 9M NPAT 211.899 bn, AGM 2026 fund rate 11% (7+2+2) and 2025 10%, dividend payable 60 bn; recomputed the clean-surplus equity bridge 1,389.169+231.767−60−12.252−2.689=1,545.995 (exact); net financial position −116.561 (exact); SG&A 64 = 9M×4/3. Implied stone gross profit ~267.5/year vs model 255 (−4.7%, explained by price and cost).",
  "killer_objection": "The whole Tân Lập leg (the largest direct block) rests on volume 1.30 and cash cost ~130k/m3 calibrated to the 9M combined gross profit, plus a licence term (2035/2040) that is not documented; if the licence expires earlier or the stone/brick split of gross profit is wrong, the error passes straight into the centre — bounded by scenarios but not verifiable from published data.",
  "recommended_followups": [
    "Add the 2 housing projects (AGM 2026 item 4) to the report text, stating the NPV0/book-value 30 bn treatment and the risk to the Mỹ Phước brick earnings",
    "Correct the 'no inherited margin step' wording: state that the 2027→2028 step comes from the NNC price path and cite its source",
    "State the FY2025 audit opinion explicitly",
    "Check the Q3 SG&A spike (Q3×4 73 vs 64) — if recurring, adjust about −2.5%",
    "Look for the Tân Lập mining licence document (licence number/term) at the Department of Natural Resources and Environment/Ministry"
  ],
  "summary": "Price-blind check (market prices and the price ledger not opened). The load-bearing figures in r5 match the original filings: 9M gross profit, standalone profit after tax, the 11% AGM fund rate, dividend payable 60 bn, and the equity bridge closes exactly. The 11% fund comes out of profit after tax and is not double-counted. New mines, the industrial cluster and housing land are at book value per V4. Selling and admin cost matches the run rate, and Tân Lap cost of goods scales with volume. The 2027 gross profit of ~320 bn is in line with Q3×4. No published omission or calculation error moves the centre by more than 5% in either direction. Weak points: the housing projects approved at AGM 2026 are missing from the report text (no model effect), the 'no inherited margin step' wording is inaccurate, and Q3 selling and admin cost was higher than the run rate. Model integrity holds; the information risk is HIGH because the licence term, stone volume and margin, and the BOT term are unpublished. They are bounded by scenarios and the change-condition table."
}
<<<END_VERDICT>>>