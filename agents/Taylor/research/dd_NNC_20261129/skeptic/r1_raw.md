**Verdict: REFUTED, medium confidence.** The math checks out, but the base maintenance-capex haircut (G = 10 tỷ/năm, −3.262 đ/cp) counts one cost twice and has no evidence behind it. Separately, a capex commitment that has been published is left out.

**Where the centre could be too LOW (the main finding)**
- Capex line 21 on the cash-flow statement covers "TSCĐ **và các tài sản dài hạn khác**", so it includes long-term prepaid costs (land compensation, licence fees). Those prepaid costs are already amortised into cost of goods sold: 11,1 tỷ in 2025 (A p.51) and 3,48 tỷ in Q3/2026 alone (B p.30). That amortisation already reduces NOPAT.
- For 9T/2026, capex excluding Tam Lập and NHC is 23,05. Depreciation 15,34 plus about 9–10,4 of prepaid amortisation comes to about 24,3–25,7. Spending is not above the charge already in NOPAT, so the excess is roughly 0 or negative.
- Inside the 9T figure, the prepaid account fell from 63,18 to 59,51. That implies about 6,7 tỷ of new prepaid spending sitting in line 21.
- The report says itself that "một phần chênh … đã vào giá vốn", but never subtracts it. Base G should be about 0–3, not 10. That is roughly +2.700–3.260 đ/cp (+4,9% to +5,8%), and the report's own G=0 row shows +5,79%.

**Where the centre could be too HIGH**
- The AGM approved buying 2 crushing lines from NHC for ≤52 tỷ in total. Only 24,50 is booked so far, which leaves about 27,5 tỷ committed. The report classifies these as maintenance but sets `remaining_bn = 0`, and they appear only as part of the G=15 bear case. Deducting them would be about −1.300 đ/cp (−2,3%).
- Smaller items: the 10% fund appropriation is applied only to operating NOPAT, not to interest income on the ~322 tỷ of deposits (about −300 to −600 đ). The QĐ 8284 tax back-assessment may recur (about −150 đ).

Net of the two main errors, the corrected centre is about 57.500–58.300 đ/cp (+2% to +3,5%). That is small, but the G haircut breaks a modelling rule (double count) and the user's rule that downward adjustments need their own evidence.

**Checks that matched**
- Cross-holding factor: 1/(1 − 0,103 × 0,4355) = 1,04697. With it, QĐ 8284's 5,669 tỷ ÷ 21,92 tr cp × 1,047 = 270,8 đ, against the report's 270,9.
- Equity bridge: 534,467 + 160,075 − 21,92 − 16,890 = 655,732.
- Net cash: 25,474 + 322,440 − 74,890 − 16,776 = 256,248.
- Debt 74,89 matches the cash-flow statement (30 − 1,11 + 51 − 5).
- The 10% fund rate matches the official 2026 AGM resolution (5 / 2,5 / 2,5).
- The draft stock dividend (D08) and ESOP (D07) were not passed by the AGM, so the 21,92 tr share base holds.

I did not look up any market price and did not open `kb/dd_price_zones.json`. The flip-flop check relies on the report's own r3 → r4 bridge.

<<<VERDICT_JSON>>>
{
  "case_topic": "NNC (CTCP Đá Núi Nhỏ) — DD r4 29/11/2026, centre 56.311 đ/cp (pre-liquidity)",
  "verdict": "REFUTED",
  "confidence": "medium",
  "mode": "DD_GENERAL",
  "model_integrity": "REFUTED",
  "disclosure_gap_tier": "MEDIUM",
  "disclosure_gap_items": ["Trữ lượng còn lại mỏ Mũi Tàu 31/12/2025 (khong_cong_bo; giấy phép đến 2043 chặn trên đời mỏ)", "Tam Lập 1 khu II: công suất, thời hạn GP, tiền cấp quyền bằng VND (QĐ 2082/NQ 03) — độ nhạy C ±5.090/−10.179", "Chi phí riêng dây chuyền 750T/h năm 2025 (khong_cong_bo)", "Chi tiết CP trả trước DH 9T/2026 theo cấu phần (chỉ có tổng)", "Lệch phân loại số đầu kỳ BCTC 2025 vs Q3 và chênh 13,30 tỷ 7.10 vs 6.20.1 (≈ tổng quỹ 2025 7,39+2,96+2,96=13,31 — nhiều khả năng là trích quỹ 2025)"],
  "checks": {
    "discriminator_cherry_picking": "na — DD_GENERAL, report makes no fear-buy/§2.5 claim",
    "scandal_migration_risk": "pass — WARNING §9 lists: QĐ 8284 (priced in CASH −5,669), MVC cross-holding/distributor transfer-pricing risk, NHC related-party, Tân Ba land revoked under CV 1050, 9 agricultural plots expired 2017–2020, pledged deposits 30+52,13; legal scan 05/11→29/11 shows no prosecution; nothing migrating to core licence/assets",
    "optimistic_comp_sotp_bias": "pass — no peer comps; cross-holding factor 1/(1−0,103×0,4355)=1,04697 recomputed and correct; Tam Lập NPV0 at book (V4a), upside +5.090 kept out of base",
    "data_provenance": "pass — share count 21,92tr (B V22), welfare fund 323 16.775.907.076 (p04), provision 22,37 (p22), HTM 322,44, QĐ 8284 5.669.128.432 (p04), fund rates 40/5/2,5/2,5/50 (BB p3), debt 74,89 consistent with cash-flow lines 33/34; all traced to filings",
    "liquidity_capacity_realism": "na — no sizing; value is pre-liquidity discount",
    "confirmation_bias_flipflop": "pass (from the report's own bridge; price-zone ledger not opened per brief) — r3 63.591 → r4 56.311; drivers are QĐ 8284 (new, 20/11) and the 2026 fund rates (published 04/2026, missed by r3 = a correction, not a reinterpretation); G is the only judgement-driven step, see missing_items",
    "exit_discipline_gap": "na — DD_GENERAL, no position/sizing claim; Change-Condition Table §7 is two-sided with hooks",
    "missing_items": "fail — (1) G=10 base double-counts long-term prepaid amortisation: cash-flow line 21 includes 'các tài sản dài hạn khác' (prepaid additions ≈6,7 in 9T, from 271: 63,18→59,51 with amortisation ~3,5/quarter), and the amortisation (11,1 tỷ in 2025; 3,48 in Q3/2026) is already in COGS/NOPAT; 9T/2026 ex-TL/NHC 23,05 vs depreciation 15,34 + prepaid amortisation ~9–10,4 ⇒ excess ≈0 or negative; correct G ≈0–3 ⇒ centre +2.700…+3.260 (+4,9…+5,8%); the report concedes this qualitatively but does not net it; (2) NHC line 2 committed by AGM (≤52 tỷ for 2 lines, 24,50 booked) ≈27,5 tỷ remaining, classified maintenance but remaining_bn=0, only in the G=15 bear case ⇒ −1.300 đ/cp (−2,3%); (3) fund rate k not applied to interest income on cash ≈ −300…−600; other checklist items pass: no unrecorded share issuance, audit 2025 unqualified + 6T/2026 review unqualified (Q3 unreviewed, flagged), compliance capex: none published (A p.32 'Không có' commitments), reconcile A1–A4 recomputed and match, sector item mining licence: Mũi Tàu to 2043, reserves khong_cong_bo (disclosed)",
    "symmetry": "{too_high_checked: 7, too_low_checked: 9, too_low_items: ['G base double-counts prepaid amortisation already in COGS → +2.700–3.260 (FOUND)', 'Q4 base ratio 1,0 vs historical Q4/Q3 mean 1,16/median 1,27 → +~420 (minor, conservatism acknowledged)', 'r 13,5% vs Ke band 12,3–13,4% → +0,3–3,7% (follows V1 rule; E15 disclosed)', 'k=10% vs historical 8–8,4% → +849 (official 2026 AGM rate, A — no change)', 'Tam Lập upside +5.090 kept out of base (correct, C)', 'NHC associate 23,35% held at book 16,3 net of provision (unchecked, small)', 'QĐ 8284 appeal +271 (low probability)', 'provision 22,37 sufficient, 20,43 already paid (no upside)', 'G=5 good case also lacks the netting → full G grid shifted down'], too_high_items: ['NHC line 2 ~27,5 tỷ committed omitted −1.300 (FOUND)', 'k not on financial income −300…−600', 'tax back-assessment recurring −150', 'MVC distributor transfer pricing (WARNING, unquantifiable)', 'Tam Lập overrun ≤30% authorised by NQ 03 (C, disclosed)', 'Q4 bear 55 (already in grid)', 'Q3 unreviewed + opening reclassification']}"
  },
  "independent_verification": "Recomputed: (a) cross-holding factor 1/(1−0,103×0,4355)=1,04697, CASH 5,669/21,92×1,047=270,8 vs report 270,9 — match; (b) equity bridge 534,467+160,075−21,92−16,890=655,732 — match; (c) net cash 25,474+322,440−74,890−16,776=256,248 — match; (d) debt 30−1,11+51−5=74,89 from cash-flow statement — match; (e) G annuity 2027–2043 @13,5% ≈6,55 × 45,62 × 1,047 ≈ 313 đ per tỷ/yr vs model 326 — consistent; (f) recomputed G basis from line 21 + 271 movements + prepaid amortisation → excess ≈0, NOT 7,7/9T — MISMATCH",
  "killer_objection": "G=10 tỷ/năm (−3.262 đ/cp, the largest judgement step in the bridge) compares a capex line that includes prepaid additions against depreciation only, while the matching prepaid amortisation (~11 tỷ/yr) is already charged in NOPAT — a double count with no independent basis; once netted, 9T/2026 data show no excess capex.",
  "recommended_followups": ["Rebuild G = line 21 ex-growth − (TSCĐ depreciation + prepaid amortisation) from the 9T/2026 prepaid-movement note (B p.31) and 2024–2025 (A 6.8.2, p.51); expected G grid ≈ {0/2/5}", "Add the remaining ≈27,5 tỷ of the NHC 2-line contract (AGM ≤52) as a one-off CASH or a growth item with NPV0 — classify explicitly, do not leave remaining_bn=0", "Apply k to after-tax interest income on net cash (or document why not)", "Reconcile the 13,30 tỷ gap (7.10 vs 6.20.1) against the 2025 appropriation 13,305", "Re-run after BCTC Q4/2026 and the 2026 audit (hooks DQ4, G, KT)"],
  "summary": "The NNC r4 model is clean on accounting: the equity bridge, net cash, debt, share base (draft stock dividend/ESOP not passed), the 10% fund rate and the QĐ 8284 cross-holding factor all recompute exactly. Disclosure gaps (Mũi Tàu reserves, Tam Lập licence/capacity) are logged, bounded and on the change-condition table (MEDIUM). But the largest judgement step, maintenance capex above depreciation G=10 (−3.262 đ/cp), has no basis: cash-flow line 21 includes prepaid-asset additions whose amortisation (~11 tỷ/yr) is already in COGS, and once netted, 9T/2026 shows no excess, so the centre is too low by about 4,9–5,8%. Going the other way, about 27,5 tỷ of the AGM-approved NHC crushing-line purchase is classified as maintenance but not deducted (−2,3%). Net corrected centre ≈ +2–3,5% (~57.500–58.300 đ/cp); model_integrity REFUTED because of the double count and the omitted published commitment, both easy to fix."
}
<<<END_VERDICT>>>