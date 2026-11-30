**Verdict: REFUTED (medium confidence).** The fund mechanics and equity bridge hold up. But the gross-profit anchor the report calls "measured" does not match the quarterly data, and the 11% fund deduction is applied unevenly: it hits Tân Lập but skips the two new mines that are valued at NPV 0.

**Checked independently (BQ `ticker_financial`, MVC quarterly):**
- These match the report:
  - 2025 revenue: 151.4 + 181.5 + 192.3 + 222.0 = **747.3**.
  - 9M/26 revenue: 205.0 + 232.9 + 221.5 = **659.4**.
  - 9M/26 net profit: 65.8 + 84.6 + 81.3 = **231.8**.
  - Equity bridge: 1,389.17 + 231.77 − 60 − 12.25 − 2.69 = **1,546.0**.
- These do not match:
  - **9M/26 gross profit is 208.9 (31.7%), not 251.2 (38.1%).** Quarterly margins were 28.0%, 31.6% and 35.2%. A nine-month margin cannot be above every one of its quarters, so 38.1% cannot be right.
  - **2025 gross profit is 174.4, not "~187".**

**Main problems (pushing the centre too high):**
1. **Gross-profit anchor is wrong, so calibration and margin tests rest on it.** Section 3 says the model's ~320 bn 2027 gross profit is "4% below 9M annualised 335". The real 9M annualised figure is 279, so the model is about 15% *above* it, and still above Q3×4 (312). The flat 1.30m m³ Tân Lập volume in step 2 (+296) was "calibrated to 9M/26 gross profit", which is this wrong number. If 2027+ gross profit should be ~279 instead of 320, the centre drops by about 1,600 VND/share (~−10%). If Q3×4 is the right anchor, the gap is small.
2. **The 11% fund is not deducted on the new mines or the industrial cluster.** If a project has NPV 0 on the full 1,500 bn, shareholders still only keep 89% of its profit. That makes their NPV about −0.11 × 1,500 ≈ −165 bn, or about −1,700 VND/share (~−10.7%). The report deducts 11% on Tân Lap's operating value (A3c) but exempts the mines, which is inconsistent.
3. **NPV 0 for the new mines contradicts the cyclical branch.** The report itself says NPV 0 needs a ~54% EBIT margin, while the same model gives Tân Lập ~34% in the cyclical branch (35% weight). Round 3 quantified the two-sided new-mine risk at **−2,078 VND/share**, but round 4 dropped it from the sensitivity table and only mentions it in prose.

**Other gaps (not material on their own):**
- Environmental rehabilitation deposit and closure obligation are listed as "not yet read".
- Legal scan after 05/11 not done.
- The 2028 price step (345.8 → 327.6, gross margin 56.8% → 53.0%) is inherited from round 3 with no basis stated, even though the report says there is no inherited margin step.

**Upside checks (things that could push the centre too low):**
- r of 13.5% sits above the 12.3–13.4% cost-of-equity band (+3.15% at 12.3%).
- Tân Lập volume of 1.40 matches stated capacity (+263).
- If the 2% board/supervisory fee is already expensed in G&A, it is being deducted twice (about +240).
- The 11% fund is applied to BOT cash flow rather than BOT net profit, overcharging amortisation (about +0.5%).
- The fund rate could fall back to 10% (+120 per point).
- The 2028 price step has no stated basis.
- Gross margin is rising quarter on quarter (28% → 35%).
- NPV 0 may understate the structural branch (round 3's upside leg).
- Holding discount is already 0% in base, so no upside there.

These are worth up to about +4–5% combined, less than the downside items.

**Disclosure gaps (unpublished, bounded in branches):** Tân Lập licence term and volume, stone segment margin, licensing for the two new mines, the industrial-cluster plan, and NNC's future payout ratio. I rate the tier HIGH because the licence term is the main value driver.

<<<VERDICT_JSON>>>
{
  "case_topic": "MVC DD r4 (V10 reval, BCTC 30/09/2026), centre 16,174 đ/cp pre-liquidity-discount",
  "verdict": "REFUTED",
  "confidence": "medium",
  "mode": "DD_GENERAL",
  "model_integrity": "REFUTED",
  "disclosure_gap_tier": "HIGH",
  "disclosure_gap_items": ["Tân Lập licence expiry and licensed/actual volume (khong_cong_bo; bounded via admin branches + 1.20/1.40 sens)", "Stone segment revenue/margin of MVC (no segment report; tl_m axis 30/~NNC/38)", "Licensing of 2 new mines (Tam Lập 1 khu 1, Minh Hòa)", "Industrial-cluster ≤500 bn plan/rents/timeline", "NNC future dividend payout ratio (f 0/0.5/1)"],
  "checks": {
    "discriminator_cherry_picking": "na — DD_GENERAL; report makes no fear-buy/§2.5 claim",
    "scandal_migration_risk": "pass (weak) — WARNING items listed (cross-ownership 44.07%↔10.3%, shared chairman, Art.195 LDN unasked, mandate to raise NNC to 51%); but legal scan after 05/11 not done, stated as open",
    "optimistic_comp_sotp_bias": "fail — new mines held at NPV0 on 1,500 bn though the report's own test needs ~54% EBIT margin vs ~34% in the cyclical branch (w 0.35); r3 quantified two-sided new-mine risk at −2,078 đ/cp and r4 dropped it from §6; NNC leg ties to r4b (−0.3%), OK",
    "data_provenance": "fail — BQ quarterly: 9M/26 GP = 57.3+73.6+78.0 = 208.9 bn (31.7%) vs report 251.2 (38.1%); 9M margin cannot exceed every quarter (max Q3 35.2%). 2025 GP BQ 174.4 vs report '~187'. Revenue 747.3/659.4 and 9M NPAT 231.8 match. 421b 211.9 and AGM 11% could not be traced to text sources (src not present; reconcile says read from page image)",
    "liquidity_capacity_realism": "na — no sizing claim beyond internal 2% NAV note; price-blind",
    "confirmation_bias_flipflop": "pass — r3 17,759 → r4 16,174 explained step by step (NNC r4b −585, TL vol +296, funds −1,296), driven by new inputs (AGM fund rate, NNC r4b); ledger not opened per blind constraint",
    "exit_discipline_gap": "na — not a fear-buy thesis; change-condition table present and two-sided",
    "missing_items": "fail — (1) 11% fund not applied to new mines/IZ held at NPV0 ⇒ ≈ −165 bn ≈ −1,700 đ/cp (−10.7%), a valuation-rule inconsistency vs A3(c); (2) new-mine NPV0 vs cyclical-branch margin not in scenarios (r3: −2,078); (3) environmental rehab deposit/closure obligation unread (likely <1%); (4) legal scan post-05/11 not done. Pass: share count 100m (continuity, no CA), clean-surplus bridge ties (1,546.0), NCI 0, compliance vs growth capex classified, KTPL balance & 60 bn dividend payable deducted in NETFIN, AGM fund rate used",
    "cost_and_margin": "fail — revenue (bn): 2025 actual 747 / 2026 9M×4/3 879 / Q3×4 886 / plan 700 (beaten) / model not forecast at group level, stone ~450 2027. GP: 2025 174 (BQ; report 187), 9M/26 209 = 31.7% (BQ; report 251 = 38.1%), Q3 78.0 = 35.2% (×4 = 312), model 2027 ~320 ⇒ model is +15% over the 9M run-rate and +2.6% over Q3×4, not '−4% vs 335' as stated. The TL 1.30 volume is calibrated to the wrong 9M GP; 2027 stone margin 56.8% → 2028 53.0% (price 345.8 → 327.6) is an inherited step with no basis stated in r4; cyclical ~34% retained; new-mine implied EBIT 54% stated but not reconciled into the cyclical branch. Cost does flex with volume and +3%/yr (no absolute-COGS hold). Material if the anchor is 9M (≈ −10%)",
    "symmetry": "{\"too_high_checked\": 8, \"too_low_checked\": 9, \"too_low_items\": [\"r 13.5% above Ke band 12.3–13.4 (+3.15%)\", \"TL volume 1.40 = stated capacity (+263)\", \"HĐQT/BKS 2% fee may already be expensed ⇒ double deduction (~+240)\", \"11% fund applied to BOT FCF value not NPAT ⇒ overcharge of amortisation (~+0.5%)\", \"fund rate reverting to 10% (+120/pp)\", \"2028 price step −5% with no basis stated\", \"rising quarterly GPM 28→32→35% (Q4 upside)\", \"new-mine NPV0 conservative in structural branch (r3 upside leg)\", \"holding discount 0% already in base — no upside left\"]}"
  },
  "independent_verification": "BQ ticker_financial MVC: 2025 revenue 747.3 ✓, 9M/26 revenue 659.4 ✓, 9M NPAT 231.8 ✓, shares 100m ✓; 9M/26 GP 208.9 (31.7%) ✗ vs report 251.2 (38.1%); 2025 GP 174.4 ✗ vs ~187. Equity bridge recomputed: 1,389.17+231.77−60−12.25−2.69 = 1,546.0 ✓",
  "killer_objection": "The 'measured' 9M/26 gross profit (251.2, 38.1%) that anchors the Tân Lập volume calibration and the claim that the model is 4% conservative does not match the reported quarters (208.9, 31.7%). The model's 2027 gross profit is actually above run-rate. Separately, applying the 11% fund to Tân Lập but not to the NPV-0 new mines overstates the centre by ~10%.",
  "recommended_followups": ["Re-read 9M/26 consolidated P&L (column 9M cumulative) and correct GP; re-calibrate TL volume/price to the corrected GP and Q3 run-rate", "Apply 11% fund leak to new mines/IZ value (or justify the exemption)", "Put new-mine NPV under cyclical-branch margin into the scenarios (restore r3 −2,078 two-sided item at minimum in §6)", "Confirm whether HĐQT/BKS remuneration is expensed in G&A or distributed from NPAT (avoid double deduction)", "State basis for 2028 price step 345.8→327.6", "Read environmental rehab deposit/closure notes; complete legal scan after 05/11"],
  "summary": "Round 4 is well documented: the bridge from round 3 ties out, the equity bridge reconciles, the share count is clean, and unpublished items (Tân Lập licence and volume, segment margin, new-mine licences) are disclosed and bounded in branches, so the disclosure gap is HIGH but handled. Model integrity still fails on two published-data and rule points. First, the 9M/26 gross profit used as the 'measured' calibration anchor (251.2, 38.1%) conflicts with BQ quarterly data (208.9, 31.7%), so the model's ~320 bn 2027 gross profit is above run-rate rather than 4% below it. Second, the 11% fund leak is charged on Tân Lập but not on new mines held at NPV 0 (~−10.7%), and the cyclical-branch inconsistency of NPV 0 (round 3: −2,078) dropped out of the scenarios. Upside items (r above the Ke band, 1.40 volume, possible double count of the board fee, fund charged on BOT cash flow) are real but smaller."
}
<<<END_VERDICT>>>