**Verdict: REFUTED (medium confidence), model_integrity REFUTED.** The arithmetic holds. The problem is the block that sets fleet life and end value: it contradicts figures the company has published, in a filing the report itself cites, and the errors run in both directions.

**What I re-checked independently (it matches):**
- **Cost line:** I refitted cash cost per quarter as F + V × revenue and got F = 6.44 and V = 0.4646, with residuals under 0.63 bn. EBITDA comes out at 332/261 (bad), 453/406 (base) and 561/491 (good). Base years 2+ have a gross margin of 35.2% after depreciation, against 35.6% for 9M/26 and 31.4% for Q3.
- **Revenue against the BigQuery cache:** 9M/26 is 838.4 + 722.5 + 644.8 = 2,206. Q3 × 4 = 3,354. 2025 is 2,405.
- **DT-08 draft:** IRR 7.67%, project NPV 33,856 USD and investor NPV 1,865,664 USD all match the draft submission text.
- **Lock file:** the md5 of `R7_assumptions.md` matches `LOCK_r7_pre.txt`.

**Killer objection:** the PVP valuation report says there is "no sourced LDT or scrap price" and sets salvage of the existing fleet to 0. The DT-08 draft submission (`dd_PVP_aframax_20261125/src/4-*.txt`, section VII), which the report uses in §4, publishes three figures: 17,000 LDT (lightweight tonnage), 437 USD/LDT, and a recovery value of 7.429 million USD for an Aframax. It also sets a maximum operating age of 23 years. The model applies one remaining-life grid of 4–8 years (mean 6) to the whole fleet with zero salvage, so it is wrong both ways:
- **Too low:** scrap is a known positive amount.
  - Apollo alone is worth about +887 đ/cp (+3.7%).
  - Adding the two MR tankers at the same price gives about +1,780 to +1,930 (+7.5 to 8%). Their LDT is not sourced.
- **Too high:** Apollo is about 21 years old (web source only) and is probably the largest earner, on a reported re-fix at 70,000 USD/day. Under the company's 23-year cap it would leave in about 2 years, yet it earns for the full 4–8 years in the model. My rough estimate is −9% to −15% gross, partly offset by bringing its scrap value forward.

The net effect has an uncertain sign but is material either way. The report has not built per-ship life and terminal value.

**Other findings:**
- **Rule V4 note, not a refutation:** the −30% on Aframax No. 2 in the bad-freight branch is a centre input, not a separate scenario. It has −995 đ/cp effect (4.2%). It rests on IRR below the company's hurdle plus the model's own 13.5% rate, while the company's published NPVs are positive. That is not one of the kinds of independent evidence the rule lists. The user approved r7's scope at 16:27, so I flag this for the user to confirm rather than override it.
- **Cited filings missing:** the report and model cite `dd_PVP_20261029/src/*.pdf` (the Q3 statements and the AGM resolution, pp. 43–44), but that folder does not exist. I could not re-read the Aframax No. 2 feasibility pages.
- **Discount rate:** the centre uses r = 13.5%, above the top of the 12.3–13.4% cost-of-equity band. This is a small low bias, between +38 and +472.
- **Contamination risk:** the report says its builder saw a reference price and a trial number before the assumptions were locked.

Two blindness notes: an attempt to read `NOTE_V4.md`, `ledger_fields.json`, the earlier skeptic folder and its logs was blocked, and I did not retry. No market prices were used.

<<<VERDICT_JSON>>>
{
  "case_topic": "PVP DD r7 (REPORT_r7.md, centre 23,879 đ/cp pre-liquidity discount, BCTC 30/09/2026)",
  "verdict": "REFUTED",
  "confidence": "medium",
  "mode": "DD_GENERAL",
  "model_integrity": "REFUTED",
  "disclosure_gap_tier": "MEDIUM",
  "disclosure_gap_items": ["Per-ship revenue/EBITDA split and charter-contract structure (time-charter vs spot) — not published; 'khong_cong_bo' declared in report", "Signed EGM 30/11/2026 resolution not yet retrieved (only drafts)", "FSO extension annex to 2036 unsigned", "Existing-fleet build years only from web (Apollo ~21y); MR LDT unsourced"],
  "checks": {
    "discriminator_cherry_picking": "na — no fear-buy/§2.5 claim in report",
    "scandal_migration_risk": "pass — WARNING list (related-party 63.3% of 6M revenue without cap, unsigned FSO annex, management change 2026) kept out of the centre; no legal/asset-seizure item found in the report or the EGM drafts read",
    "optimistic_comp_sotp_bias": "fail — SOTP fleet block: one 4–8y life grid for the whole fleet, salvage 0, contradicting the company's own published parameters (DT-08 draft §VII: 17,000 LDT, 437 USD/LDT, recovery 7.429M USD; max operating age 23). Biased low on salvage (+887 Apollo-only, ~+1,780–1,930 whole fleet) and high on Apollo life (~21y + 4–8y > 23y cap; Apollo likely the largest earner). Net sign uncertain, magnitude >5%",
    "data_provenance": "fail (partial) — Q3/9M revenue totals verified vs BigQuery cache (2,206 / 3,354 / 2,405 match); DT-08 IRR/NPV verified in draft text; but cited source folder dd_PVP_20261029/src/*.pdf (BCTC Q3, AGM NQ pp.43–44) does not exist, so Aframax No. 2 feasibility figures and segment figures (501.1/140.7/53.1) could not be traced to a filing; report claims 'no sourced scrap price' although one sits in a file it cites",
    "liquidity_capacity_realism": "na — no sizing claim",
    "confirmation_bias_flipflop": "pass with note — r6→r7 +616 comes only from narrowing the −30% coverage (56.5 vs 116M USD) under a user rule, reproduced by assert control 23,263; report states the builder saw a reference price and a trial number before lock (contamination risk declared, not exploited as far as can be seen). The ticker's ledger rows were not opened (task blindness constraint takes precedence)",
    "exit_discipline_gap": "na — no sizing/entry claim; change-condition table present and two-sided",
    "missing_items": "fail — (1) existing-fleet salvage at 0 despite published 437 USD/LDT + 17,000 LDT (Aframax) in company draft: +887 to +1,930 đ/cp; (2) per-ship life vs company max operating age 23 (Apollo ~21y) not modelled: about −2,000 net order of magnitude (estimate, Apollo share of EBITDA unpublished); pass items: share count 103,702,452 [Q3 p13], welfare fund 6 bn/yr in, dividend payable 109.5 deducted, drydock provision 232.9 deducted with no-accrual-from-2026 handled, no share issuance in EGM drafts, reconcile --strict 0 violations (r6), FSO commitment schedule used; audit status of FY2025 not re-checked",
    "cost_and_margin": "pass — refit cash cost/quarter = 6.44 + 0.4646×rev (residuals ≤0.63 bn), cost moves with revenue in all branches and in ±10% sensitivities. Revenue: 2025 2,405 total / 9M26×4/3 2,941 / Q3×4 3,354 / plan 2,700; transport base y1 898 = Q3×4, y2+ 668 below run-rate with quantified basis (pre-shock 9M25 measured, sector read BDTI −41%/−61%). Implied gross margin after depreciation 171: bad 24.1%/13.5%, base 31.3%/35.2%, good 35.6%/29.2% vs 9M26 35.6% and Q3 31.4%. Base y2+ EBITDA margin step-up to 60.8% (vs ~50% 2026) rests on measured 9M25 (cash cost 196 vs 252 implied by 2026 function); risk disclosed (−1,515). LPG trading/ship-management lines with ~0 margin excluded (Q3 GP 0.06/0.66), acceptable",
    "symmetry": "{\"too_high_checked\": 6, \"too_low_checked\": 7, \"too_high_items\": [\"Apollo life beyond company 23y cap\", \"base y2+ 60.8% EBITDA margin vs 2026 ~50%\", \"FSO annex unsigned (−623)\", \"FSO 177bn year-1 excess unreconciled\", \"related-party revenue concentration\", \"DT-08 80M with own −30% evidence if resolution signed (−414)\"], \"too_low_items\": [\"salvage 0 vs published 437 USD/LDT (+887..+1,930)\", \"−30% Aframax No. 2 in base vs V4 independent-evidence rule (+995)\", \"r 13.5% above Ke band top 13.4% (+38..+472)\", \"last drydock deduction near end of life not needed (minor, +)\", \"buying ships in bad-freight branch implies lower capex (not modelled)\", \"9M26 PBT 129% of plan not reflected in a branch weight\", \"no-deduction-of-drydock overlap bound +903\"]}"
  },
  "independent_verification": "Refit cost line and EBITDA paths (match model to <0.01). BigQuery quarterly revenue PVP: 9M26 2,205.7, Q3×4 3,353.7, 2025 2,404.6 — match report. DT-08 draft: IRR 7.67%, project NPV 33,856 USD, investor NPV 1,865,664 USD — match; same draft shows LDT 17,000, 437 USD/LDT, recovery 7.429M USD, max age 23 — contradicts the report's 'no sourced scrap price'. Lock md5 83748b55… matches.",
  "killer_objection": "Fleet life/terminal block contradicts the company's own published parameters (437 USD/LDT, 17,000 LDT, max operating age 23) found in a file the report itself cites: salvage 0 biases low (+887..+1,930 đ/cp) while running Apollo (~21y, likely the largest earner) for 4–8 more years biases high; the centre's composition is wrong by >5% in an undetermined net direction.",
  "recommended_followups": [
    "Rebuild the fleet block per ship: Apollo to age ~23 (verify build year from registry) with scrap 17,000 LDT × 437 USD/LDT; Era/Pride life to age cap/depreciation end with scrap at 437 USD/LDT × sourced MR LDT",
    "Source per-ship revenue split (or bound Apollo's share in scenarios) since Apollo exit timing drives years 3+",
    "Restore or re-point the missing dd_PVP_20261029/src PDFs (BCTC Q3, AGM NQ pp.43–44) so feasibility and segment numbers can be traced",
    "Ask the user to confirm whether the IRR-below-hurdle feasibility report counts as independent evidence under V4 for keeping −30% in the base, versus moving it to a sensitivity",
    "Retrieve the signed 30/11 EGM resolution and the FY2025 audit opinion"
  ],
  "summary": "The r7 arithmetic is sound: the cost line, EBITDA paths, revenue reconciliation and new-ship coverage change reproduce, and cost moves with revenue in every branch. But the valuation of the existing fleet uses one 4–8 year life grid with zero salvage, while the company's own published draft (already in the fleet's source folder and cited by this report) gives a scrap price of 437 USD/LDT, an Aframax LDT of 17,000 and a maximum operating age of 23. Salvage 0 undervalues by about 4–8% of the centre, and running ~21-year-old Apollo for 4–8 more years likely overvalues by a similar or larger amount. The net direction is uncertain but the error is material and contradicts published data, so model integrity is refuted pending a per-ship rebuild. Secondary: the −30% new-ship charge in the base sits uneasily with the V4 independent-evidence rule (user-sanctioned; flag only), r sits above the cost-of-equity band, and the cited filing PDFs are missing from disk."
}
<<<END_VERDICT>>>