**Verdict: REFUTED (medium confidence).** The model is mostly sound and the welfare-fund change is correct, but two items bias the centre too **low** by about 5–10% combined, and neither is in the centre.

**Checked and correct:**
- The model reproduces: I ran it and got 22,921 at r 13.5%.
- The 6 bn/year welfare fund costs −308 VND/share (6 × 10-year annuity at 13.5% / 103.7m shares).
- The equity bridge closes exactly: 1,931.28 + 278.03 − 103.70 − 6.0 = 2,099.61.
- The cost fit is F 6.44/quarter, v 0.465, and pre-shock EBITDA is (140.7 + 164.1) × 4/3 = 406.
- The drop in fleet depreciation from 164 to 128 (9M) comes from Apollo becoming fully depreciated in mid-2025. That is the earlier report's inference, and it means 9M/2025 is the same fleet.
- The base case's year-2+ EBITDA of 406 (60.8% margin) is supported by measured data, not just asserted. On a like-for-like basis, Q3/2025 fleet gross profit was 80.2, above Q3/2026's 70.4, so the 2026 revenue spike did not raise EBITDA.

**Weaknesses:**
1. **Too low, material — residual value of the 3 owned ships is set to 0.** The report only shows a "+1 million USD scrap" sensitivity (+119 VND/share) and never sizes a realistic amount. I recomputed with the model:
   - 8m USD: +955 (+4.2%)
   - 13m USD: +1,552 (+6.8%)
   - 16m USD: +1,910 (+8.3%)

   The ship weights (LDT) and scrap prices behind these sizes are my own estimates, not sourced, so the size needs checking.
2. **Too low — the tax shield contradicts the model's own data.** The "25% of EBITDA" shield is inherited from r1–r3. But r6 itself uses fleet depreciation of 171/year against EBITDA of 261–490, which makes the shield 35–65%. Setting taxable income to 60–65% of EBITDA gives +1.3% to +2.0%.
3. **Too high, already disclosed.** The new-ship NPV of 0 rests on a company IRR of 7.67%, below both its 11% hurdle and the 13.5% discount rate. The year-2+ margin carries a −7% sensitivity with a trigger in the change-condition table. Both are bounded properly, so they don't fail.
4. **Smaller gaps:**
   - Full-year 2025 transport revenue by segment is published but was not extracted.
   - Apollo's 70,000 USD/day charter comes only from a web article.
   - The FY2025 audit opinion is not cited.
   - The drydock provision of 232.9 plus 70.8/year from year 2 may double-count for ships scrapped early.

I did not look up market prices or open any price-zone ledger.

<<<VERDICT_JSON>>>
{
  "case_topic": "PVP DD r6 (V10 reval, BCTC 30/09/2026) — center pre-liquidity 22.921 đ/cp",
  "verdict": "REFUTED",
  "confidence": "medium",
  "mode": "DD_GENERAL",
  "model_integrity": "REFUTED",
  "disclosure_gap_tier": "MEDIUM",
  "disclosure_gap_items": ["Cơ cấu hợp đồng định hạn/giao ngay theo tàu (khong_cong_bo) — đã ghi, bounded bằng 3 nhánh + bảng điều kiện", "Nghị quyết gốc ĐHĐCĐ bất thường 30/11/2026 chưa công bố bản ký — chỉ độ nhạy −170", "Phụ lục gia hạn FSO tới 2036 chưa ký — độ nhạy −623", "Tuổi tàu/hợp đồng Apollo 70k USD/ngày chỉ từ web", "Phần 177 tỷ FSO năm 1 chưa hoá giải (trục 0,5/0,5)"],
  "checks": {
    "discriminator_cherry_picking": "na — DD_GENERAL; report makes no fear-buy/§2.5 claim",
    "scandal_migration_risk": "pass — WARNING list (RPT 63,3% DT 6T, FSO phụ lục chưa ký, đổi GĐ, free float ~28%) disclosed; no legal/asset-seizure signal in report or sources read",
    "optimistic_comp_sotp_bias": "fail (chiều RẺ) — SOTP sets residual/scrap value of 3 owned vessels (Apollo Aframax ~21 tuổi, Era, Pride) = 0; only '+1 trUSD +119' unit sensitivity. Recomputed: 8/13/16 trUSD ⇒ +955/+1.552/+1.910 (+4,2%/+6,8%/+8,3%). Also tax_shield_frac 0,75 (taxable 75% EBITDA, inherited UL r1) inconsistent with r6's own fleet D&A 171/yr vs EBITDA 261–561 ⇒ taxable 60–65% ⇒ +1,3% to +2,0% (recomputed 23.224 / 23.375). New-ship NPV0 is too-high side but rule-based and disclosed (IRR 7,67% < hurdle 11%; −30%-all-branches −4.248 shown)",
    "data_provenance": "pass — cost/GP per quarter, D&A 54,468+73,716 (Era+Pride [Q3 p10]), 9T/25 GP 140,7/DT 501,1, D&A 275,2−FSO 111,1, fund 6,0 (NQ ĐHĐCĐ 23/06 PL05), cash/HTM/debt [Q3 p3-5] all traced to model constants with page cites; FSO-2025 D&A=2026 flagged as estimate and corroborated by Apollo fully depreciated mid-2025 (dd_PVP_20261029 §3). Apollo 70k USD/day only [web], flagged",
    "liquidity_capacity_realism": "na — no sizing claim in report; post_lock liq script not judged (price-blind)",
    "confirmation_bias_flipflop": "pass — vs r3 (REPORT_r3, not price ledger): 23.566 → 22.921, bridge −337 (EBITDA rebuilt from revenue) −308 (fund, new published NQ). Changes driven by methodology (V10) and a published AGM item; adj.json 22.838 supersession explained. Price-zone ledger not opened per blind rule",
    "exit_discipline_gap": "na — no position/sizing claim; change-condition table two-sided present (§8)",
    "missing_items": "fail — (1) vessel residual/scrap value absent from base: +4% to +8% (too low, material); (2) tax shield inconsistent with own D&A: +1,3–2,0%; (3) FY2025 full-year transport segment revenue published (Q4/25 BCTC) but not extracted — base yr2+ uses 9T/25×4/3 (small); (4) FY2025 audit opinion not cited; (5) drydock: provision 232,9 deducted in full AND 70,8/yr from yr2 in xấu/tốt — partial overlap for vessels scrapped in yr4–5 (too low, unquantified, < +959 upper bound). Passed: committed capex 116 trUSD (NPV0 + −30% xấu), share count 103.702.452 [Q3 p13] no CA events, welfare fund now in base, RPT disclosed, reconcile 0 violations (I verified equity bridge 1.931,28+278,03−103,70−6,0=2.099,61 exact), NCI 0 (BCTC riêng, không cty con), TT99 one-off (accrual removal) handled",
    "cost_and_margin": "pass — (i) Transport revenue: 9T/25×4/3 668 | 9T/26×4/3 1.097 | Q3/26×4 898 | plan 2026 total 2.700 (no segment split; 9T total 2.206 = 82%, LNTT 129%) | base y1 898 (reason: Q2 spike 365,5, Q3 most recent), y2+ 668 (pre-shock same fleet). LPG trading/ủy thác ~0 margin excluded with measured Q3 GP 0,06/0,66 — consistent. FY2025 full-year segment not extracted (gap). Note: sector read BDTI F2 median 2.800 at 30/09/27 is still ~2–3x 2023-25 band 900–1.400, so revert-to-pre-shock in yr2 is conservative on BDTI, but PVP EBITDA demonstrably not BDTI-linear (Q3/25 same-basis GP 80,2 > Q3/26 70,4). (ii) Implied GM (after D&A 171): xấu 24,1%/13,5%, cơ sở 31,3%/35,2%, tốt 35,6%/29,2% vs 9T/26 35,6%, Q3/26 31,4%; EBITDA margins 49,7–60,8%; cost moves with revenue (F 6,44/q + v 0,465; residuals <0,7) incl. ±10% revenue sensitivity (both elastic and fixed-cost versions shown). (iii) Base yr2+ margin step-up 50%→60,8% has measured basis (9T/25 incl. repair accrual 53,1) and −1.610 sensitivity + trigger; new ships NPV0 implied EBITDA need 614/yr (12y) vs fleet peak 561 stated and labelled optimistic",
    "symmetry": "{\"too_high_checked\": 6, \"too_low_checked\": 7, \"too_low_items\": [\"scrap/residual value of 3 owned vessels = 0 → +4,2..8,3% (FAIL)\", \"tax shield 25% vs own D&A 171 → +1,3..2,0% (FAIL, minor)\", \"drydock provision 232,9 + 70,8/yr overlap for early-scrapped vessels (unquantified, ≤+959)\", \"base yr2 full revert to pre-shock vs BDTI F2 median still 2–3x 2025 band (pass: PVP EBITDA not BDTI-linear)\", \"Apollo sale at peak (NBV 0) option not valued (unquantified, flagged in r1)\", \"r/Ke: Ke 12,3% → +2,0% shown, Ke 13,4% +0,2% (pass, r 13,5% at top of band, small)\", \"fund 6 bn flat 10y vs FSO to 2036 & fleet 4–8y (pass)\"], \"too_high_items\": [\"base yr2+ EBITDA 406/60,8% margin (pass, measured + Q3/25 corroboration, −1.610 sens)\", \"new ship NPV0 vs IRR 7,67% (rule-based, disclosed, −4.248 sens)\", \"welfare fund flat 6 vs NPAT rising (small)\", \"FSO post-yr5 unsigned (−623 sens)\", \"Apollo 70k/day web-only\", \"AGM 30/11 80 trUSD excluded (−170 sens)\"]}"
  },
  "independent_verification": "Reran model_r6 (project python): base 22.921,3 reproduced; fund annuity 6×a(10,13,5%)/103,70m = 307,8 đ/cp matches −308; equity bridge 1.931,285+278,029−103,702−6,0 = 2.099,612 matches BCTC end equity; cost fit F 6,44/v 0,465 and E_pre (140,7+164,092)×4/3 = 406,39 match; fleet D&A drop 164→128 (9T) explained by Apollo fully depreciated mid-2025 (r1 DD §3). Variants: taxable-fraction 0,65/0,60 ⇒ 23.224/23.375; scrap 8/13/16 trUSD ⇒ +955/+1.552/+1.910.",
  "killer_objection": "Centre treats the three owned tankers as worthless at end of life (scrap = 0) and over-taxes fleet EBITDA (25% shield vs ~35–40% implied by its own D&A 171); both bias the centre LOW by a combined ≈+5% to +10%, exceeding the 5% materiality threshold — the downside items are thoroughly bounded but the upside residual is only shown as a '+1 trUSD' unit.",
  "recommended_followups": ["Source LDT of Apollo/Pacific Era/Pacific Pride (registry/Equasis/company disclosure) and a dated demolition price; put after-tax residual (NBV≈0 ⇒ 20% tax on proceeds) into base at year n", "Replace tax_shield_frac 0,75 with year-by-year tax = 20% × (EBITDA − D&A Era/Pride until fully depreciated ~4,7–5y)", "Extract Q4/2025 transport segment revenue/GP from Q4/25 BCTC or audited FY2025 notes and re-anchor pre-shock base; cite FY2025 audit opinion", "Check drydock schedule vs provision 232,9 and drop yr2+ 70,8 for years after a vessel's last scheduled docking before scrap", "Pull signed NQ ĐHĐCĐ 30/11 from HOSE/company site and verify Apollo charter terms"],
  "summary": "PVP r6's rebuild is careful: the centre reproduces (22.921), the welfare-fund adjustment (−308) and equity bridge verify exactly, cost moves with revenue in every branch and sensitivity, implied margins are shown per year against 9T/26 and Q3, and the main downside risks (base year-2+ margin, new-ship NPV, FSO addendum, AGM 30/11) are disclosed, quantified and tied to change-condition triggers. The weakness is on the upside: owned-fleet residual/scrap value is set to zero (realistic after-tax values add +4% to +8%), and the inherited 25% tax shield contradicts r6's own depreciation data (+1–2%). Together they bias the centre low by roughly 5–10%, above materiality, so model_integrity is REFUTED in the cheap direction. The disclosure gaps (contract mix, unsigned AGM resolution, FSO addendum) are properly bounded (MEDIUM tier)."
}
<<<END_VERDICT>>>