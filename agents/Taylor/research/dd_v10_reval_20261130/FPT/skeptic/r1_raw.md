**Verdict: CONFIRMED.** Model integrity is CONFIRMED and the disclosure gap is MEDIUM. Every load-bearing number in r7 traces to the Q3/2026 consolidated filing, and I recomputed them independently. The main open risk is an assumption r7 carried over unchanged from r4b: how much profit is reinvested versus how fast earnings grow.

**What I recomputed and how it matched**
- **Segment margins:** 15.25% foreign IT, 6.33% domestic IT, 22.03% education/other, recomputed from the segment table (note 4, p29). The Q3 figures (15.16 / 7.33 / 22.77%) also match.
- **Segment costs:** "direct cost" of 34,123 bn equals cost of goods 27,234 + selling 3,209 + admin 3,680. So the segment margin is a true operating margin, not a figure before depreciation.
- **Gross margin:** 31.95% for 9 months and 31.00% for Q3, with selling and admin at 17.21% of revenue. All match.
- **Earnings path:** base-year operating profit 7,866 bn, core profit 6,631.2 bn, implied tax 15.7%. Revenue 60,443 → 80,084 bn, operating margin 14.41% → 14.17%, compound growth 7.61%. The bad case is −0.44% a year. The NPV-zero cash flow needed is 631 bn a year. All reproduce exactly.
- **Share count:** 1,885,727,648 shares (Q3 filing p44). The only event after 30/09 is the cash dividend, which is already deducted.

**Missing items and cost/margin checks**
- **Cost of goods:** costs scale with revenue, including inside the revenue sensitivity (the ±10% case is symmetric at ±2,721). There are no year-by-year margin steps.
- **Seasonality:** using 9 months × 4/3 does not bias the result. The ratio method applies growth to trailing-12-month profit (6,631 vs 6,648 for 9 months × 4/3), so the seasonal effect cancels.
- **Other checklist items:** pass or covered by sensitivities:
  - committed capex treated as NPV-zero
  - bonus-and-welfare fund balance and future appropriations deducted
  - employee share issuance modelled
  - FY2025 audit unqualified, with an emphasis paragraph
  - reconciliation script shows 0 violations

**Weak points (none on its own crosses the >5% material threshold for a filing omission or rule breach)**

Could push the value too high:
- **Reinvestment vs growth (inherited from r4b, the strongest objection):** the base case reinvests 25% of profit for 7.6% growth, so the implied return on new capital is about 30%. The good case is about 74%. Both are well above the 5-year ROIC of 17.7%. Meanwhile 9-month operating cash flow was only 952 bn. Capping that return at 17.7% would take roughly −6.7% off the value (my estimate). The report only shows a cap at the cost of capital (−10.3%).
- **"Other associates" axis:** it has an unsourced positive mean of about +590 đ/share, inherited from r3.
- **No holding discount on FPT Telecom / FPT Retail:** the 15% FPT Telecom case is only a sensitivity (−1,385).

Could push the value too low:
- **AI price erosion:** the 3.5%/yr deduction comes from a secondary source. It may double-count pricing pressure already inside the measured 11.6% growth, while new signings are +23.1%. Worth up to +1,111.
- **Bad-case inconsistency:** the bad case reinvests 60% of profit for zero growth, which destroys value. My estimate is about +1,100.
- **Bonus-and-welfare fund:** the base uses the upper-bound appropriation rate (removing future appropriations entirely would add +2,261).
- **Domestic IT margin:** 6.33% is used although Q3 was 7.33%.

I did not open the price-zone ledger or `post_lock_out.json`, so the comparison with earlier revisions only used the r4b → r7 bridge.

<<<VERDICT_JSON>>>
{
  "case_topic": "FPT DD r7 (V10 segment revenue x margin rebuild of 5y core earnings path), centre 49,532 d/cp pre-liquidity-discount, BCTC 30/09/2026",
  "verdict": "CONFIRMED",
  "confidence": "medium",
  "mode": "DD_GENERAL",
  "model_integrity": "CONFIRMED",
  "disclosure_gap_tier": "MEDIUM",
  "disclosure_gap_items": [
    "FY2025 segment revenue after FTEL scope change: khong_cong_bo (searched 9T release, AGM, Q3 FS) — model anchors on 9T segment data instead",
    "Revenue/margin of >4,300bn AI centre and campus capex: khong_cong_bo — booked NPV=0 at book (CIP 1,131bn), required ~631bn/yr CF stated",
    "Split of associate book value (10,753bn single line, note 6b p32) — OTHER_ASSOC_BOOK 1,500 is an estimate bounded by OTH axis",
    "Nature of accrued provisions 322+343 (793bn) not itemised in notes — deducted in full, sensitivity disclosed",
    "Compliance capex / land-lease restoration contingent liability: no figure published (FY25 note 38)"
  ],
  "checks": {
    "discriminator_cherry_picking": "na — no fear-buy/§2.5 claim in report",
    "scandal_migration_risk": "pass — only WARNING is FPT Telecom 50.17% held by Ministry of Public Security with no new transfer document; FTEL valued as 45.66% associate at 27/11 value, holding discount 15% sensitivity −1,385; no legal-entity/core-asset migration signal in report or Q3 notes",
    "optimistic_comp_sotp_bias": "pass (marginal) — no peer comp; SOTP listed stakes FTEL/FRT carry 0% holding discount in centre (sens −1,385 FTEL only, FRT not shown); unsourced 'other associates' axis −1,300/0/+1,100/+2,600 @ .2/.3/.3/.2 has positive mean +590 d/cp (1.2%), disclosed as open item",
    "data_provenance": "pass — REV26/COST26/REV25/COST25/REV6/COST6 match Q3 FS note 4 p29-30 to the million; direct cost 34,122.8 = COGS 27,233.7 + selling 3,209.3 + G&A 3,679.9; share count 1,885,727,648 (p44); core_op 6,631.2 recomputed; Kotak 3.5% AI erosion is tier-B secondary, flagged as such",
    "liquidity_capacity_realism": "na — report makes no sizing claim; post-lock liquidity file not opened (price-blind)",
    "confirmation_bias_flipflop": "pass — r4b 52,043 → r7 49,532 (−4.8%) driven by a declared method change (segment build) with two control asserts (reproduce r4b; old uniform path through new code = r4b); dd_price_zones.json not opened per task constraint; builder discloses having seen an old reference price before lock (not run through blind valuer) — process weakness, no evidence assumptions were price-chosen",
    "exit_discipline_gap": "na — no position/sizing claim; two-sided change-condition table present (§6)",
    "missing_items": "pass — committed capex (2026 plan 7,200bn, AI centre >4,300bn, committed 755.7bn at 30/06) treated NPV=0 and disclosed; share basis dated/sourced (p44, only post-30/09 event is cash div 1,000 deducted); ESOP approved + extension branch; KTPL balance 1,476.9 + flow 5.44% NOPAT; NCI 1,165.8 deducted; provisions 793 deducted; FY2025 PwC unqualified with emphasis; reconcile --strict 0 violations (clean-surplus bridge with bonus issue/FTEL deconsol as internal transfers); dividend 1,885.7 deducted; compliance capex none identified (IT services, low expected) — no published item found omitted",
    "cost_and_margin": "pass — (i) revenue: FY25 adj 50,606 / 9T26 40,023 (+12.4%) / 9T×4/3 53,364 / Q3×4 55,016 / plan 58,580 (+15.8%) / 2027 base 60,443 (+13.3% on 9T annualised) / 2031 80,084; foreign IT 2027 42,464 > Q3×4 38,544, domestic 12,074 > Q3×4 10,963, edu/other 6,812 flat vs Q3×4 6,526; below-plan reason quantified (9T tech +14.8% vs plan +18.4%; Q4 would need 18,557, +35% vs Q3; my check: Q4/25 tech ≈13,539 = 30.4% of FY25 so the gap is less extreme than implied but sign holds); 'other' = measured segment 5,109. Seasonality checked: ratio method on TTM base (6,631 vs 9T×4/3 post-tax 6,648) cancels annualisation bias. (ii) Implied consolidated op margin 14.41/14.35/14.28/14.23/14.17% (base) vs 9T 14.74%, Q3 14.68%; gross margin implied ≈31.6% (2027) vs 9T 31.95%, Q3 31.00% (recomputed from P&L codes 10/20); costs scale with revenue incl. ±10% sensitivity (symmetric ±2,721). (iii) No inherited margin steps; bad case reverts to measured 9T/25 margins (13.81/3.02%); new-project NPV=0 required CF 631bn/yr recomputed, revenue/margin unpublished",
    "symmetry": "{\"too_high_checked\": 8, \"too_low_checked\": 9, \"too_low_items\": [\"AI erosion −3.5%/yr may double-count pricing already in measured 11.6% growth; new orders +23.1% → hold 11.6% = +1,111 (2.2%)\", \"Bad case pairs growth −0.4%/yr with conv 0.40 (reinvest 60% for no growth, value-destroying); conv 0.75 in bad case ≈ +1,100 d/cp (my estimate)\", \"KTPL flow uses 5.44% labelled upper bound in base; 0 → +2,261, half ≈ +1,130\", \"Domestic IT margin 6.33% vs Q3 7.33% (≈+200 d/cp)\", \"Foreign IT margin expansion 13.81→15.25% not extrapolated (+1,419 per pt)\", \"Year-1 at 11.6% vs company plan 18.4% → +612\", \"Edu/other 0% growth in all scenarios → +5% = +410\", \"Provisions 793bn deducted in full though nature unknown → ≈+420\", \"Ke 12.3% band floor → +5.5%\"], \"too_high_items\": [\"Implied RONIC base ≈30% (7.6% growth / 25% reinvest), good case ≈74% vs ROIC5Y 17.7% and 9T26 CFO only 952bn; cap at 17.7% ≈ −6.7% (my estimate), only cap@Ke (−10.3%) shown\", \"Foreign IT margin held at 9T26 peak in base+good (72.5% weight) on 2 data points\", \"No holding discount FTEL/FRT (−1,385 FTEL only)\", \"Unsourced OTH axis mean +590\", \"OTHER_ASSOC_BOOK 1,500 estimate\", \"AI-centre returns may sit in domestic growth while its capex is NPV-0 at book (small, domestic ~9% of EBIT)\", \"FX translation in foreign-IT VND growth unquantified\", \"9T×4/3 annualisation vs TTM — checked, neutral\"]}"
  },
  "independent_verification": "Recomputed from Q3/2026 consolidated FS (notes_q3_bctc.md, note 4 p29-30 and P&L codes 10/11/20/25/26): segment margins 15.25/6.33/22.03% and Q3 15.16/7.33/22.77% — match; direct cost 34,122.8 = COGS+selling+G&A — match; 9T gross margin 31.95%, Q3 31.00%, SG&A 17.21% — match; EBIT0 7,866.4, core_op 6,631.2, implied tax 15.70% — match; full 5y base path (revenue 60,443→80,084, margin 14.41→14.17%, ratio 1.1074→1.4427, CAGR 7.61%) and bad case CAGR −0.44% — match; NPV-0 annuity 630.6 — match; share count 1,885,727,648 — match",
  "killer_objection": "The r4b conv/growth pairing carried into r7 is the weakest link: base reinvests 25% of NOPAT for 7.6% growth (RONIC ≈30%) and good case 15% for 11.1% (≈74%), against a 5y ROIC of 17.7% and 9T/26 operating cash flow of just 952bn on ~5,000bn ex-associate NOPAT. If incremental returns are capped at historical ROIC the centre falls ≈6–7%; capped at Ke, −10.3%. The bad case has the opposite inconsistency (60% reinvested for zero growth), which partly offsets.",
  "recommended_followups": [
    "Run the cap_ronic5y_roic17.7 sensitivity on the r7 path and tie conv per scenario to growth/RONIC instead of the fixed r4b pairs (0.40/0.75/0.85)",
    "Decompose 9T/26 CFO 952bn (receivables, KTPL/bonus payout, tax, FTEL deconsolidation) and compare with FY CFO history to test conv 0.75",
    "Add an FRT holding-discount sensitivity alongside FTEL; source or remove the OTH axis positive skew",
    "Test whether the 3.5% AI erosion is additional to pricing already in measured 2026 growth (renewal vs new-order mix in foreign IT)",
    "Re-run through dd_blind_valuer_run, since the builder declared seeing a prior reference price before lock"
  ],
  "summary": "r7 replaces r4b's uniform 9% growth with a segment build: segment revenue × measured segment margin, costs scaling with revenue. I traced every input to the Q3/2026 segment note and P&L and reproduced the margins, base EBIT, core profit, implied tax and the full 5-year path to the unit. Cost-of-goods and margin handling is clean: no fixed-cost trap, no margin steps, implied gross margin ≈31.6% vs measured 31.95%/31.00%, and revenue reconciled against 9T, Q3×4 and plan, with the below-plan choice quantified. No published filing item is omitted: capex is NPV-0 at book and disclosed, and the share basis, welfare fund, NCI, provisions, dividend and audit status are all handled. The remaining weaknesses run both ways and are each under 5% of centre, except the inherited conv/growth (RONIC) pairing, which could cut ≈6–7% if incremental returns were capped at historical ROIC. That is a modelling judgment shown partly in sensitivities, not a rule breach, so model_integrity stays CONFIRMED at medium confidence. Unpublished items (FY25 segment restatement, AI-centre economics, associate book split, provision nature) are disclosed and bounded: disclosure gap MEDIUM."
}
<<<END_VERDICT>>>