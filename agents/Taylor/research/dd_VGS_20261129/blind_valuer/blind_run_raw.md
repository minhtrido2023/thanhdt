The r3 valuation is done and locked at 29/11/2026 14:33 ICT. The weighted-average centre is **25.768 đ/cp** at r 13,5%, down 1.010 (−3,8%) from r2's 26.778. Both the accounting reconcile (`--strict`) and the assumptions lint (`--strict`) pass with 0 violations.

**Control:** `model_r3.py` run with the r2 parameters gives 26.778, matching `model_out_r2.json`. The code asserts this match.

**Bridge r2 → r3** (r stays 13,5% because the effective 12-month deposit rate is still 7,40%; source cctg_12m dated 02/11, series last updated 16/11):

| Step | Δ đ/cp |
|---|---|
| #1a KTPL fund balance 36,105 + 2025 allocation approved but not yet booked 2,202, deducted from net cash | −623 |
| Minority interest (NCI) 0,179 | −3 |
| #1b Annual KTPL allocation: k = 1,27% (2,202 / core profit 173,5) × core EPV; not applied to the associate | −189 |
| #3 Urban project: bad-case weight 0,3 → 0,4 | −196 |

**Main figures:**
- **Distribution:** P10/P50/P90 = 18.866 / 27.586 / 33.511.
- **E15:** Tâm @ Ke 12,3% = 27.535 (+6,9%). The 12,3–13,4% band runs 27.535–25.903.
- **Holding discount, taken directly from the model:** 20% gives 23.317 (−2.452); 30% gives 22.091 (−3.677).
- **Rate sensitivity, ±50/±100bp:** at β = 1, from 27.217 down to 24.520; at β = 0,5, from 26.465 down to 25.122.
- **Floors:** book value 23.297 đ/cp. Cash dividends have been irregular (only 2019, 2020 and 2025 were paid in cash); the latest was 1.000 đ/cp.

**Judgement calls you should check:**
- **Bad-case weight +0,1** is my call (w UL). The basis is two new tier-A facts from the 05/2026 shareholder-meeting proposal (pp.95–97): an extension request covering both phase 1 and phase 2, and no specific land price yet for the 21,44 ha. Moving the weight to 0,3 or 0,5 shifts the centre by ±196.
- **Social-housing profit cap** (tier B rule): the social-housing share of project capital is undisclosed, so I kept it as a tier-C sensitivity only (assumed 20%/40% share gives −323/−646).
- **Extra land payment** (C, undisclosed): roughly −1.625 đ/cp per 100 tỷ of VGS's share. I deduct it in full in every branch.
- **SG&A:** I kept 1,5% (two-sided risk). At 1,28% the centre rises 1.590; at 1,62% it falls 867.
- **Maintenance capex** at 1,5× / 2× depreciation (tier C): −571 / −1.141.

The report records a warning that the annual report says the land fee was paid in full, while the shareholder-meeting proposal says the land obligation cannot be settled yet. V_ngắn/V_dài are recorded only in the internal JSON; operating cash flow fell sharply in 9T/26, so under V6 only V_ngắn is used. I read no market data, so E16, liquidity and reverse valuation were not run and are left for after the lock.

Files are in `dd_VGS_20261129`:
- `calc/model_r3.py`
- `calc/model_out_r3.json`
- `calc/assumptions.json`
- `calc/reconcile.json`
- `REPORT.md`
- `calc/LOCK_r3_md5.txt`