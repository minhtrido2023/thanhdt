

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +20.5625B |
| Stock buys — fee | +0.0308B |
| Stock sells — gross | +0.0000B |
| Stock sells — fee+tax | +0.0000B |
| **Net stock realized P&L** | **-20.5934B** |
| ETF buys — share cost | +35.0000B |
| ETF buys — friction | +0.0525B |
| ETF sells — gross | +14.3823B |
| ETF sells — friction | +0.0216B |
| **Net ETF cash flow** | **-20.6917B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +0.747B | +0.754B | +0.007B | +1.08% |
| VHM (BAL) | +0.827B | +0.888B | +0.061B | +7.53% |
| VIC (BAL) | +0.910B | +0.955B | +0.046B | +5.19% |
| KSF (BAL) | +0.945B | +0.856B | -0.088B | -9.23% |
| VJC (BAL) | +1.026B | +0.968B | -0.058B | -5.49% |
| POW (BAL) | +1.128B | +1.099B | -0.029B | -2.44% |
| VRE (BAL) | +1.241B | +1.137B | -0.104B | -8.22% |
| AAA (BAL) | +1.364B | +1.298B | -0.066B | -4.70% |
| GVR (BAL) | +1.385B | +1.410B | +0.025B | +1.95% |
| DPR (BAL) | +0.069B | +0.067B | -0.003B | -3.68% |
| PHR (BAL) | +0.003B | +0.004B | +0.000B | +1.87% |
| MSN (BAL) | +1.488B | +1.417B | -0.071B | -4.61% |
| PSI (BAL) | +1.241B | +1.252B | +0.011B | +1.07% |
| AMS (BAL) | +1.053B | +1.013B | -0.040B | -3.64% |
| PSD (BAL) | +1.488B | +1.402B | -0.087B | -5.69% |
| VHM (VN30) | +0.778B | +0.835B | +0.057B | +7.53% |
| VRE (VN30) | +0.839B | +0.769B | -0.070B | -8.22% |
| MWG (VN30) | +0.922B | +0.838B | -0.085B | -9.07% |
| MSN (VN30) | +0.972B | +0.926B | -0.046B | -4.61% |
| GEX (VN30) | +1.069B | +1.153B | +0.084B | +8.06% |
| PVD (VN30) | +1.097B | +1.095B | -0.002B | +0.00% |
| E1VFVN30 (BAL) | +7.328B | +7.780B | +0.451B | +6.16% |
| E1VFVN30 (VN30) | +14.155B | +15.026B | +0.872B | +6.16% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -20.593B |
| + ETF net cash flow + MTM | +2.114B |
| + Stock unrealized MTM | +20.137B (cost 20.593B → realized would be -0.456B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +20.5934B |
| + Stock sells (sell_amount - fee in) | +0.0000B |
| - ETF buys (buy_amount + fee out) | +35.0525B |
| + ETF sells (sell_amount - fee in) | +14.3608B |
| = Expected end cash (from transactions only) | +8.7149B |
| Actual end cash (from logs) | +8.7149B |
| **Diff (ETF appreciation rebalanced into cash)** | **+0.0000B** |
| Actual end ETF balance (still in cash_etf) | +22.8059B |
| Open stock positions mark value | +20.1371B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.6580B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +20.5625B |
| Stock buys — fee | +0.0308B |
| Stock sells — gross | +0.0000B |
| Stock sells — fee+tax | +0.0000B |
| **Net stock realized P&L** | **-20.5934B** |
| ETF buys — share cost | +35.0000B |
| ETF buys — friction | +0.0525B |
| ETF sells — gross | +14.3823B |
| ETF sells — friction | +0.0216B |
| **Net ETF cash flow** | **-20.6917B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +0.747B | +0.754B | +0.007B | +1.08% |
| VHM (BAL) | +0.827B | +0.888B | +0.061B | +7.53% |
| VIC (BAL) | +0.910B | +0.955B | +0.046B | +5.19% |
| KSF (BAL) | +0.945B | +0.856B | -0.088B | -9.23% |
| VJC (BAL) | +1.026B | +0.968B | -0.058B | -5.49% |
| POW (BAL) | +1.128B | +1.099B | -0.029B | -2.44% |
| VRE (BAL) | +1.241B | +1.137B | -0.104B | -8.22% |
| AAA (BAL) | +1.364B | +1.298B | -0.066B | -4.70% |
| GVR (BAL) | +1.385B | +1.410B | +0.025B | +1.95% |
| DPR (BAL) | +0.069B | +0.067B | -0.003B | -3.68% |
| PHR (BAL) | +0.003B | +0.004B | +0.000B | +1.87% |
| MSN (BAL) | +1.488B | +1.417B | -0.071B | -4.61% |
| PSI (BAL) | +1.241B | +1.252B | +0.011B | +1.07% |
| AMS (BAL) | +1.053B | +1.013B | -0.040B | -3.64% |
| PSD (BAL) | +1.488B | +1.402B | -0.087B | -5.69% |
| VHM (VN30) | +0.778B | +0.835B | +0.057B | +7.53% |
| VRE (VN30) | +0.839B | +0.769B | -0.070B | -8.22% |
| MWG (VN30) | +0.922B | +0.838B | -0.085B | -9.07% |
| MSN (VN30) | +0.972B | +0.926B | -0.046B | -4.61% |
| GEX (VN30) | +1.069B | +1.153B | +0.084B | +8.06% |
| PVD (VN30) | +1.097B | +1.095B | -0.002B | +0.00% |
| E1VFVN30 (BAL) | +7.328B | +7.780B | +0.451B | +6.16% |
| E1VFVN30 (VN30) | +14.155B | +15.026B | +0.872B | +6.16% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -20.593B |
| + ETF net cash flow + MTM | +2.114B |
| + Stock unrealized MTM | +20.137B (cost 20.593B → realized would be -0.456B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +20.5934B |
| + Stock sells (sell_amount - fee in) | +0.0000B |
| - ETF buys (buy_amount + fee out) | +35.0525B |
| + ETF sells (sell_amount - fee in) | +14.3608B |
| = Expected end cash (from transactions only) | +8.7149B |
| Actual end cash (from logs) | +8.7149B |
| **Diff (ETF appreciation rebalanced into cash)** | **+0.0000B** |
| Actual end ETF balance (still in cash_etf) | +22.8059B |
| Open stock positions mark value | +20.1371B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.6580B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +20.5625B |
| Stock buys — fee | +0.0308B |
| Stock sells — gross | +0.0000B |
| Stock sells — fee+tax | +0.0000B |
| **Net stock realized P&L** | **-20.5934B** |
| ETF buys — share cost | +35.0000B |
| ETF buys — friction | +0.0525B |
| ETF sells — gross | +14.3823B |
| ETF sells — friction | +0.0216B |
| **Net ETF cash flow** | **-20.6917B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +0.747B | +0.754B | +0.007B | +1.08% |
| VHM (BAL) | +0.827B | +0.888B | +0.061B | +7.53% |
| VIC (BAL) | +0.910B | +0.955B | +0.046B | +5.19% |
| KSF (BAL) | +0.945B | +0.856B | -0.088B | -9.23% |
| VJC (BAL) | +1.026B | +0.968B | -0.058B | -5.49% |
| POW (BAL) | +1.128B | +1.099B | -0.029B | -2.44% |
| VRE (BAL) | +1.241B | +1.137B | -0.104B | -8.22% |
| AAA (BAL) | +1.364B | +1.298B | -0.066B | -4.70% |
| GVR (BAL) | +1.385B | +1.410B | +0.025B | +1.95% |
| DPR (BAL) | +0.069B | +0.067B | -0.003B | -3.68% |
| PHR (BAL) | +0.003B | +0.004B | +0.000B | +1.87% |
| MSN (BAL) | +1.488B | +1.417B | -0.071B | -4.61% |
| PSI (BAL) | +1.241B | +1.252B | +0.011B | +1.07% |
| AMS (BAL) | +1.053B | +1.013B | -0.040B | -3.64% |
| PSD (BAL) | +1.488B | +1.402B | -0.087B | -5.69% |
| VHM (VN30) | +0.778B | +0.835B | +0.057B | +7.53% |
| VRE (VN30) | +0.839B | +0.769B | -0.070B | -8.22% |
| MWG (VN30) | +0.922B | +0.838B | -0.085B | -9.07% |
| MSN (VN30) | +0.972B | +0.926B | -0.046B | -4.61% |
| GEX (VN30) | +1.069B | +1.153B | +0.084B | +8.06% |
| PVD (VN30) | +1.097B | +1.095B | -0.002B | +0.00% |
| E1VFVN30 (BAL) | +7.328B | +7.780B | +0.451B | +6.16% |
| E1VFVN30 (VN30) | +14.155B | +15.026B | +0.872B | +6.16% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -20.593B |
| + ETF net cash flow + MTM | +2.114B |
| + Stock unrealized MTM | +20.137B (cost 20.593B → realized would be -0.456B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +20.5934B |
| + Stock sells (sell_amount - fee in) | +0.0000B |
| - ETF buys (buy_amount + fee out) | +35.0525B |
| + ETF sells (sell_amount - fee in) | +14.3608B |
| = Expected end cash (from transactions only) | +8.7149B |
| Actual end cash (from logs) | +8.7149B |
| **Diff (ETF appreciation rebalanced into cash)** | **+0.0000B** |
| Actual end ETF balance (still in cash_etf) | +22.8059B |
| Open stock positions mark value | +20.1371B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.6580B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +43.0263B |
| Stock buys — fee | +0.0645B |
| Stock sells — gross | +0.7645B |
| Stock sells — fee+tax | +0.0019B |
| **Net stock realized P&L** | **-42.3282B** |
| ETF buys — share cost | +35.0002B |
| ETF buys — friction | +0.0525B |
| ETF sells — gross | +28.5454B |
| ETF sells — friction | +0.0428B |
| **Net ETF cash flow** | **-6.5501B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.503B | +2.526B | +0.023B | +1.08% |
| VHM (BAL) | +2.571B | +2.761B | +0.190B | +7.53% |
| VIC (BAL) | +2.828B | +2.970B | +0.142B | +5.19% |
| VJC (BAL) | +2.640B | +2.491B | -0.149B | -5.49% |
| POW (BAL) | +2.902B | +2.827B | -0.075B | -2.44% |
| VRE (BAL) | +3.188B | +2.922B | -0.266B | -8.22% |
| GVR (BAL) | +3.503B | +3.567B | +0.063B | +1.95% |
| DPR (BAL) | +2.093B | +2.013B | -0.080B | -3.68% |
| PHR (BAL) | +0.105B | +0.106B | +0.002B | +1.87% |
| PCH (BAL) | +0.005B | +0.005B | -0.000B | -0.90% |
| KSF (BAL) | +1.685B | +1.574B | -0.111B | -6.47% |
| AAA (BAL) | +2.002B | +1.928B | -0.075B | -3.59% |
| VHM (VN30) | +2.588B | +2.779B | +0.191B | +7.53% |
| VRE (VN30) | +2.652B | +2.430B | -0.222B | -8.22% |
| MWG (VN30) | +2.916B | +2.648B | -0.268B | -9.07% |
| MSN (VN30) | +2.645B | +2.519B | -0.126B | -4.61% |
| GEX (VN30) | +2.909B | +3.139B | +0.230B | +8.06% |
| PVD (VN30) | +2.588B | +2.584B | -0.004B | +0.00% |
| E1VFVN30 (VN30) | +8.152B | +8.654B | +0.502B | +6.16% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -42.328B |
| + ETF net cash flow + MTM | +2.104B |
| + Stock unrealized MTM | +41.787B (cost 42.323B → realized would be -0.536B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +43.0908B |
| + Stock sells (sell_amount - fee in) | +0.7626B |
| - ETF buys (buy_amount + fee out) | +35.0527B |
| + ETF sells (sell_amount - fee in) | +28.5026B |
| = Expected end cash (from transactions only) | +1.1217B |
| Actual end cash (from logs) | +1.1217B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0000B** |
| Actual end ETF balance (still in cash_etf) | +8.6544B |
| Open stock positions mark value | +41.7874B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.5635B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +43.0263B |
| Stock buys — fee | +0.0645B |
| Stock sells — gross | +0.7645B |
| Stock sells — fee+tax | +0.0019B |
| **Net stock realized P&L** | **-42.3282B** |
| ETF buys — share cost | +35.0002B |
| ETF buys — friction | +0.0525B |
| ETF sells — gross | +28.5454B |
| ETF sells — friction | +0.0428B |
| **Net ETF cash flow** | **-6.5501B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.503B | +2.526B | +0.023B | +1.08% |
| VHM (BAL) | +2.571B | +2.761B | +0.190B | +7.53% |
| VIC (BAL) | +2.828B | +2.970B | +0.142B | +5.19% |
| VJC (BAL) | +2.640B | +2.491B | -0.149B | -5.49% |
| POW (BAL) | +2.902B | +2.827B | -0.075B | -2.44% |
| VRE (BAL) | +3.188B | +2.922B | -0.266B | -8.22% |
| GVR (BAL) | +3.503B | +3.567B | +0.063B | +1.95% |
| DPR (BAL) | +2.093B | +2.013B | -0.080B | -3.68% |
| PHR (BAL) | +0.105B | +0.106B | +0.002B | +1.87% |
| PCH (BAL) | +0.005B | +0.005B | -0.000B | -0.90% |
| KSF (BAL) | +1.685B | +1.574B | -0.111B | -6.47% |
| AAA (BAL) | +2.002B | +1.928B | -0.075B | -3.59% |
| VHM (VN30) | +2.588B | +2.779B | +0.191B | +7.53% |
| VRE (VN30) | +2.652B | +2.430B | -0.222B | -8.22% |
| MWG (VN30) | +2.916B | +2.648B | -0.268B | -9.07% |
| MSN (VN30) | +2.645B | +2.519B | -0.126B | -4.61% |
| GEX (VN30) | +2.909B | +3.139B | +0.230B | +8.06% |
| PVD (VN30) | +2.588B | +2.584B | -0.004B | +0.00% |
| E1VFVN30 (VN30) | +8.152B | +8.654B | +0.502B | +6.16% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -42.328B |
| + ETF net cash flow + MTM | +2.104B |
| + Stock unrealized MTM | +41.787B (cost 42.323B → realized would be -0.536B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +43.0908B |
| + Stock sells (sell_amount - fee in) | +0.7626B |
| - ETF buys (buy_amount + fee out) | +35.0527B |
| + ETF sells (sell_amount - fee in) | +28.5026B |
| = Expected end cash (from transactions only) | +1.1217B |
| Actual end cash (from logs) | +1.1217B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0000B** |
| Actual end ETF balance (still in cash_etf) | +8.6544B |
| Open stock positions mark value | +41.7874B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.5635B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +43.0263B |
| Stock buys — fee | +0.0645B |
| Stock sells — gross | +0.7645B |
| Stock sells — fee+tax | +0.0019B |
| **Net stock realized P&L** | **-42.3282B** |
| ETF buys — share cost | +35.0002B |
| ETF buys — friction | +0.0525B |
| ETF sells — gross | +28.5454B |
| ETF sells — friction | +0.0428B |
| **Net ETF cash flow** | **-6.5501B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.503B | +2.526B | +0.023B | +1.08% |
| VHM (BAL) | +2.571B | +2.761B | +0.190B | +7.53% |
| VIC (BAL) | +2.828B | +2.970B | +0.142B | +5.19% |
| VJC (BAL) | +2.640B | +2.491B | -0.149B | -5.49% |
| POW (BAL) | +2.902B | +2.827B | -0.075B | -2.44% |
| VRE (BAL) | +3.188B | +2.922B | -0.266B | -8.22% |
| GVR (BAL) | +3.501B | +3.564B | +0.063B | +1.95% |
| DPR (BAL) | +2.095B | +2.015B | -0.080B | -3.68% |
| PHR (BAL) | +0.105B | +0.107B | +0.002B | +1.87% |
| PCH (BAL) | +0.005B | +0.005B | -0.000B | -0.90% |
| KSF (BAL) | +1.685B | +1.574B | -0.111B | -6.47% |
| AAA (BAL) | +2.002B | +1.928B | -0.075B | -3.59% |
| VHM (VN30) | +2.588B | +2.779B | +0.191B | +7.53% |
| VRE (VN30) | +2.652B | +2.430B | -0.222B | -8.22% |
| MWG (VN30) | +2.916B | +2.648B | -0.268B | -9.07% |
| MSN (VN30) | +2.645B | +2.519B | -0.126B | -4.61% |
| GEX (VN30) | +2.909B | +3.139B | +0.230B | +8.06% |
| PVD (VN30) | +2.588B | +2.584B | -0.004B | +0.00% |
| E1VFVN30 (VN30) | +8.152B | +8.654B | +0.502B | +6.16% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -42.328B |
| + ETF net cash flow + MTM | +2.104B |
| + Stock unrealized MTM | +41.787B (cost 42.323B → realized would be -0.536B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +43.0908B |
| + Stock sells (sell_amount - fee in) | +0.7626B |
| - ETF buys (buy_amount + fee out) | +35.0527B |
| + ETF sells (sell_amount - fee in) | +28.5026B |
| = Expected end cash (from transactions only) | +1.1217B |
| Actual end cash (from logs) | +1.1217B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0000B** |
| Actual end ETF balance (still in cash_etf) | +8.6544B |
| Open stock positions mark value | +41.7873B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.5634B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +13.1132B |
| Stock buys — fee | +0.0197B |
| Stock sells — gross | +0.0000B |
| Stock sells — fee+tax | +0.0000B |
| **Net stock realized P&L** | **-13.1329B** |
| ETF buys — share cost | +35.0000B |
| ETF buys — friction | +0.0525B |
| ETF sells — gross | +9.8327B |
| ETF sells — friction | +0.0147B |
| **Net ETF cash flow** | **-25.2345B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.563B | +2.547B | -0.016B | -0.46% |
| VHM (BAL) | +2.577B | +2.767B | +0.190B | +7.53% |
| VIC (BAL) | +2.834B | +2.976B | +0.143B | +5.19% |
| KSF (BAL) | +2.569B | +2.456B | -0.113B | -4.26% |
| VHM (VN30) | +2.590B | +2.781B | +0.191B | +7.53% |
| E1VFVN30 (BAL) | +10.169B | +10.812B | +0.642B | +6.31% |
| E1VFVN30 (VN30) | +15.492B | +16.470B | +0.978B | +6.31% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -13.133B |
| + ETF net cash flow + MTM | +2.047B |
| + Stock unrealized MTM | +13.528B (cost 13.133B → realized would be +0.395B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +13.1329B |
| + Stock sells (sell_amount - fee in) | +0.0000B |
| - ETF buys (buy_amount + fee out) | +35.0525B |
| + ETF sells (sell_amount - fee in) | +9.8180B |
| = Expected end cash (from transactions only) | +11.6325B |
| Actual end cash (from logs) | +11.6325B |
| **Diff (ETF appreciation rebalanced into cash)** | **+0.0000B** |
| Actual end ETF balance (still in cash_etf) | +27.2818B |
| Open stock positions mark value | +13.5278B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.4422B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +13.1132B |
| Stock buys — fee | +0.0197B |
| Stock sells — gross | +0.0000B |
| Stock sells — fee+tax | +0.0000B |
| **Net stock realized P&L** | **-13.1329B** |
| ETF buys — share cost | +35.0000B |
| ETF buys — friction | +0.0525B |
| ETF sells — gross | +9.8327B |
| ETF sells — friction | +0.0147B |
| **Net ETF cash flow** | **-25.2345B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.563B | +2.547B | -0.016B | -0.46% |
| VHM (BAL) | +2.577B | +2.767B | +0.190B | +7.53% |
| VIC (BAL) | +2.834B | +2.976B | +0.143B | +5.19% |
| KSF (BAL) | +2.569B | +2.456B | -0.113B | -4.26% |
| VHM (VN30) | +2.590B | +2.781B | +0.191B | +7.53% |
| E1VFVN30 (BAL) | +10.169B | +10.812B | +0.642B | +6.31% |
| E1VFVN30 (VN30) | +15.492B | +16.470B | +0.978B | +6.31% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -13.133B |
| + ETF net cash flow + MTM | +2.047B |
| + Stock unrealized MTM | +13.528B (cost 13.133B → realized would be +0.395B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +13.1329B |
| + Stock sells (sell_amount - fee in) | +0.0000B |
| - ETF buys (buy_amount + fee out) | +35.0525B |
| + ETF sells (sell_amount - fee in) | +9.8180B |
| = Expected end cash (from transactions only) | +11.6325B |
| Actual end cash (from logs) | +11.6325B |
| **Diff (ETF appreciation rebalanced into cash)** | **+0.0000B** |
| Actual end ETF balance (still in cash_etf) | +27.2818B |
| Open stock positions mark value | +13.5278B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.4422B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +11.8673B |
| Stock buys — fee | +0.0178B |
| Stock sells — gross | +1.0599B |
| Stock sells — fee+tax | +0.0026B |
| **Net stock realized P&L** | **-10.8278B** |
| ETF buys — share cost | +55.0457B |
| ETF buys — friction | +0.0826B |
| ETF sells — gross | +16.5178B |
| ETF sells — friction | +0.0248B |
| **Net ETF cash flow** | **-38.6352B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.506B | +2.490B | -0.015B | -0.46% |
| VHM (BAL) | +2.701B | +2.900B | +0.199B | +7.53% |
| VIC (BAL) | +2.970B | +3.119B | +0.149B | +5.19% |
| VHM (VN30) | +2.544B | +2.732B | +0.188B | +7.53% |
| E1VFVN30 (BAL) | +12.333B | +13.562B | +1.229B | +9.96% |
| E1VFVN30 (BAL) | +0.132B | +0.135B | +0.003B | +2.46% |
| E1VFVN30 (BAL) | +2.109B | +2.128B | +0.019B | +0.92% |
| E1VFVN30 (BAL) | +0.514B | +0.507B | -0.007B | -1.31% |
| E1VFVN30 (BAL) | +2.157B | +2.148B | -0.009B | -0.41% |
| E1VFVN30 (VN30) | +22.503B | +24.746B | +2.242B | +9.96% |
| E1VFVN30 (VN30) | +0.134B | +0.135B | +0.001B | +0.92% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -10.828B |
| + ETF net cash flow + MTM | +4.726B |
| + Stock unrealized MTM | +11.242B (cost 10.721B → realized would be +0.521B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +11.8851B |
| + Stock sells (sell_amount - fee in) | +1.0573B |
| - ETF buys (buy_amount + fee out) | +55.1283B |
| + ETF sells (sell_amount - fee in) | +16.4931B |
| = Expected end cash (from transactions only) | +0.5370B |
| Actual end cash (from logs) | +0.5365B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0005B** |
| Actual end ETF balance (still in cash_etf) | +43.3612B |
| Open stock positions mark value | +11.2418B |
| = **Final NAV (cash + ETF + open stocks)** | **+55.1394B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.4032B |
| Stock buys — fee | +0.0186B |
| Stock sells — gross | +1.0599B |
| Stock sells — fee+tax | +0.0026B |
| **Net stock realized P&L** | **-11.3645B** |
| ETF buys — share cost | +55.0457B |
| ETF buys — friction | +0.0826B |
| ETF sells — gross | +16.5178B |
| ETF sells — friction | +0.0248B |
| **Net ETF cash flow** | **-38.6352B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.506B | +2.551B | +0.046B | +1.98% |
| VHM (BAL) | +2.701B | +2.841B | +0.140B | +5.34% |
| VIC (BAL) | +2.970B | +2.951B | -0.018B | -0.47% |
| TVN (BAL) | +0.274B | +0.274B | -0.000B | +0.00% |
| VHM (VN30) | +2.544B | +2.676B | +0.132B | +5.34% |
| E1VFVN30 (BAL) | +12.333B | +13.562B | +1.229B | +9.96% |
| E1VFVN30 (BAL) | +0.132B | +0.135B | +0.003B | +2.46% |
| E1VFVN30 (BAL) | +2.109B | +2.128B | +0.019B | +0.92% |
| E1VFVN30 (BAL) | +0.514B | +0.507B | -0.007B | -1.31% |
| E1VFVN30 (BAL) | +2.157B | +2.148B | -0.009B | -0.41% |
| E1VFVN30 (VN30) | +22.503B | +24.746B | +2.242B | +9.96% |
| E1VFVN30 (VN30) | +0.134B | +0.135B | +0.001B | +0.92% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -11.364B |
| + ETF net cash flow + MTM | +4.726B |
| + Stock unrealized MTM | +11.294B (cost 10.995B → realized would be +0.299B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.4218B |
| + Stock sells (sell_amount - fee in) | +1.0573B |
| - ETF buys (buy_amount + fee out) | +55.1283B |
| + ETF sells (sell_amount - fee in) | +16.4931B |
| = Expected end cash (from transactions only) | +0.0003B |
| Actual end cash (from logs) | -0.0002B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0005B** |
| Actual end ETF balance (still in cash_etf) | +43.3612B |
| Open stock positions mark value | +11.2939B |
| = **Final NAV (cash + ETF + open stocks)** | **+54.9238B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +13.6753B |
| Stock buys — fee | +0.0205B |
| Stock sells — gross | +1.0599B |
| Stock sells — fee+tax | +0.0026B |
| **Net stock realized P&L** | **-12.6385B** |
| ETF buys — share cost | +59.2230B |
| ETF buys — friction | +0.0888B |
| ETF sells — gross | +21.9818B |
| ETF sells — friction | +0.0330B |
| **Net ETF cash flow** | **-37.3630B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.506B | +2.506B | +0.000B | +0.15% |
| VHM (BAL) | +2.701B | +2.913B | +0.212B | +8.01% |
| VIC (BAL) | +2.970B | +2.921B | -0.049B | -1.50% |
| VHM (VN30) | +2.544B | +2.744B | +0.200B | +8.01% |
| E1VFVN30 (BAL) | +7.331B | +7.971B | +0.639B | +8.72% |
| E1VFVN30 (BAL) | +0.132B | +0.134B | +0.002B | +1.30% |
| E1VFVN30 (BAL) | +2.109B | +2.104B | -0.005B | -0.22% |
| E1VFVN30 (BAL) | +0.514B | +0.502B | -0.012B | -2.43% |
| E1VFVN30 (BAL) | +2.157B | +2.124B | -0.033B | -1.54% |
| E1VFVN30 (BAL) | +0.537B | +0.531B | -0.006B | -1.05% |
| E1VFVN30 (BAL) | +2.484B | +2.477B | -0.007B | -0.28% |
| E1VFVN30 (BAL) | +1.156B | +1.148B | -0.008B | -0.69% |
| E1VFVN30 (VN30) | +22.503B | +24.465B | +1.962B | +8.72% |
| E1VFVN30 (VN30) | +0.134B | +0.134B | -0.000B | -0.22% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.638B |
| + ETF net cash flow + MTM | +4.226B |
| + Stock unrealized MTM | +11.084B (cost 10.721B → realized would be +0.363B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +13.6958B |
| + Stock sells (sell_amount - fee in) | +1.0573B |
| - ETF buys (buy_amount + fee out) | +59.3118B |
| + ETF sells (sell_amount - fee in) | +21.9488B |
| = Expected end cash (from transactions only) | -0.0014B |
| Actual end cash (from logs) | -0.0019B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0005B** |
| Actual end ETF balance (still in cash_etf) | +41.5893B |
| Open stock positions mark value | +11.0840B |
| = **Final NAV (cash + ETF + open stocks)** | **+54.5230B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +13.6753B |
| Stock buys — fee | +0.0205B |
| Stock sells — gross | +1.0599B |
| Stock sells — fee+tax | +0.0026B |
| **Net stock realized P&L** | **-12.6385B** |
| ETF buys — share cost | +59.2230B |
| ETF buys — friction | +0.0888B |
| ETF sells — gross | +21.9818B |
| ETF sells — friction | +0.0330B |
| **Net ETF cash flow** | **-37.3630B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.506B | +2.506B | +0.000B | +0.15% |
| VHM (BAL) | +2.701B | +2.913B | +0.212B | +8.01% |
| VIC (BAL) | +2.970B | +2.921B | -0.049B | -1.50% |
| VHM (VN30) | +2.544B | +2.744B | +0.200B | +8.01% |
| E1VFVN30 (BAL) | +7.331B | +7.971B | +0.639B | +8.72% |
| E1VFVN30 (BAL) | +0.132B | +0.134B | +0.002B | +1.30% |
| E1VFVN30 (BAL) | +2.109B | +2.104B | -0.005B | -0.22% |
| E1VFVN30 (BAL) | +0.514B | +0.502B | -0.012B | -2.43% |
| E1VFVN30 (BAL) | +2.157B | +2.124B | -0.033B | -1.54% |
| E1VFVN30 (BAL) | +0.537B | +0.531B | -0.006B | -1.05% |
| E1VFVN30 (BAL) | +2.484B | +2.477B | -0.007B | -0.28% |
| E1VFVN30 (BAL) | +1.156B | +1.148B | -0.008B | -0.69% |
| E1VFVN30 (VN30) | +22.503B | +24.465B | +1.962B | +8.72% |
| E1VFVN30 (VN30) | +0.134B | +0.134B | -0.000B | -0.22% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.638B |
| + ETF net cash flow + MTM | +4.226B |
| + Stock unrealized MTM | +11.084B (cost 10.721B → realized would be +0.363B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +13.6958B |
| + Stock sells (sell_amount - fee in) | +1.0573B |
| - ETF buys (buy_amount + fee out) | +59.3118B |
| + ETF sells (sell_amount - fee in) | +21.9488B |
| = Expected end cash (from transactions only) | -0.0014B |
| Actual end cash (from logs) | -0.0019B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0005B** |
| Actual end ETF balance (still in cash_etf) | +41.5893B |
| Open stock positions mark value | +11.0840B |
| = **Final NAV (cash + ETF + open stocks)** | **+54.5230B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +13.6753B |
| Stock buys — fee | +0.0205B |
| Stock sells — gross | +1.5696B |
| Stock sells — fee+tax | +0.0039B |
| **Net stock realized P&L** | **-12.1301B** |
| ETF buys — share cost | +59.7296B |
| ETF buys — friction | +0.0896B |
| ETF sells — gross | +21.9818B |
| ETF sells — friction | +0.0330B |
| **Net ETF cash flow** | **-37.8703B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.506B | +1.862B | -0.644B | -25.57% |
| VHM (BAL) | +2.701B | +2.882B | +0.181B | +6.85% |
| VIC (BAL) | +2.970B | +2.928B | -0.042B | -1.26% |
| VHM (VN30) | +2.544B | +2.715B | +0.170B | +6.85% |
| E1VFVN30 (BAL) | +7.331B | +7.962B | +0.630B | +8.60% |
| E1VFVN30 (BAL) | +0.132B | +0.133B | +0.002B | +1.19% |
| E1VFVN30 (BAL) | +2.109B | +2.102B | -0.007B | -0.33% |
| E1VFVN30 (BAL) | +0.514B | +0.501B | -0.013B | -2.54% |
| E1VFVN30 (BAL) | +2.157B | +2.121B | -0.036B | -1.65% |
| E1VFVN30 (BAL) | +0.537B | +0.530B | -0.006B | -1.16% |
| E1VFVN30 (BAL) | +2.484B | +2.474B | -0.010B | -0.39% |
| E1VFVN30 (BAL) | +1.156B | +1.147B | -0.009B | -0.80% |
| E1VFVN30 (BAL) | +0.507B | +0.507B | +0.000B | +0.00% |
| E1VFVN30 (VN30) | +22.503B | +24.438B | +1.935B | +8.60% |
| E1VFVN30 (VN30) | +0.134B | +0.133B | -0.000B | -0.33% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.130B |
| + ETF net cash flow + MTM | +4.179B |
| + Stock unrealized MTM | +10.386B (cost 10.721B → realized would be -0.334B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +13.6958B |
| + Stock sells (sell_amount - fee in) | +1.5656B |
| - ETF buys (buy_amount + fee out) | +59.8192B |
| + ETF sells (sell_amount - fee in) | +21.9488B |
| = Expected end cash (from transactions only) | -0.0005B |
| Actual end cash (from logs) | -0.0010B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0005B** |
| Actual end ETF balance (still in cash_etf) | +42.0494B |
| Open stock positions mark value | +10.3864B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.7875B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.3949B |
| Stock buys — fee | +0.0216B |
| Stock sells — gross | +1.5696B |
| Stock sells — fee+tax | +0.0039B |
| **Net stock realized P&L** | **-12.8509B** |
| ETF buys — share cost | +61.8085B |
| ETF buys — friction | +0.0927B |
| ETF sells — gross | +24.7865B |
| ETF sells — friction | +0.0372B |
| **Net ETF cash flow** | **-37.1520B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.506B | +2.370B | -0.136B | -5.27% |
| VHM (BAL) | +2.701B | +2.786B | +0.085B | +3.29% |
| VIC (BAL) | +2.970B | +2.839B | -0.131B | -4.25% |
| TVN (BAL) | +1.310B | +1.206B | -0.103B | -7.76% |
| VHM (VN30) | +2.544B | +2.624B | +0.080B | +3.29% |
| E1VFVN30 (BAL) | +4.738B | +5.093B | +0.355B | +7.50% |
| E1VFVN30 (BAL) | +0.132B | +0.132B | +0.000B | +0.17% |
| E1VFVN30 (BAL) | +2.109B | +2.080B | -0.028B | -1.34% |
| E1VFVN30 (BAL) | +0.514B | +0.496B | -0.018B | -3.52% |
| E1VFVN30 (BAL) | +2.157B | +2.100B | -0.057B | -2.64% |
| E1VFVN30 (BAL) | +0.537B | +0.525B | -0.012B | -2.16% |
| E1VFVN30 (BAL) | +2.484B | +2.450B | -0.035B | -1.39% |
| E1VFVN30 (BAL) | +1.157B | +1.136B | -0.021B | -1.80% |
| E1VFVN30 (BAL) | +0.507B | +0.502B | -0.005B | -1.01% |
| E1VFVN30 (BAL) | +2.079B | +2.067B | -0.012B | -0.59% |
| E1VFVN30 (VN30) | +22.503B | +24.192B | +1.688B | +7.50% |
| E1VFVN30 (VN30) | +0.134B | +0.132B | -0.002B | -1.34% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.851B |
| + ETF net cash flow + MTM | +3.753B |
| + Stock unrealized MTM | +11.825B (cost 12.030B → realized would be -0.205B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4165B |
| + Stock sells (sell_amount - fee in) | +1.5656B |
| - ETF buys (buy_amount + fee out) | +61.9012B |
| + ETF sells (sell_amount - fee in) | +24.7493B |
| = Expected end cash (from transactions only) | -0.0028B |
| Actual end cash (from logs) | -0.0033B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0005B** |
| Actual end ETF balance (still in cash_etf) | +40.9046B |
| Open stock positions mark value | +11.8253B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.5149B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.3949B |
| Stock buys — fee | +0.0216B |
| Stock sells — gross | +1.5696B |
| Stock sells — fee+tax | +0.0039B |
| **Net stock realized P&L** | **-12.8509B** |
| ETF buys — share cost | +61.8085B |
| ETF buys — friction | +0.0927B |
| ETF sells — gross | +24.7865B |
| ETF sells — friction | +0.0372B |
| **Net ETF cash flow** | **-37.1520B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.506B | +2.315B | -0.191B | -7.48% |
| VHM (BAL) | +2.701B | +2.771B | +0.070B | +2.74% |
| VIC (BAL) | +2.970B | +2.774B | -0.196B | -6.45% |
| TVN (BAL) | +1.310B | +1.263B | -0.047B | -3.45% |
| VHM (VN30) | +2.544B | +2.610B | +0.066B | +2.74% |
| E1VFVN30 (BAL) | +4.738B | +5.108B | +0.370B | +7.81% |
| E1VFVN30 (BAL) | +0.132B | +0.132B | +0.001B | +0.45% |
| E1VFVN30 (BAL) | +2.109B | +2.086B | -0.022B | -1.06% |
| E1VFVN30 (BAL) | +0.514B | +0.498B | -0.017B | -3.24% |
| E1VFVN30 (BAL) | +2.157B | +2.106B | -0.051B | -2.37% |
| E1VFVN30 (BAL) | +0.537B | +0.527B | -0.010B | -1.88% |
| E1VFVN30 (BAL) | +2.484B | +2.456B | -0.028B | -1.11% |
| E1VFVN30 (BAL) | +1.157B | +1.139B | -0.018B | -1.53% |
| E1VFVN30 (BAL) | +0.507B | +0.503B | -0.004B | -0.73% |
| E1VFVN30 (BAL) | +2.079B | +2.072B | -0.006B | -0.31% |
| E1VFVN30 (VN30) | +22.503B | +24.260B | +1.757B | +7.81% |
| E1VFVN30 (VN30) | +0.134B | +0.133B | -0.001B | -1.06% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.851B |
| + ETF net cash flow + MTM | +3.868B |
| + Stock unrealized MTM | +11.732B (cost 12.030B → realized would be -0.298B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4165B |
| + Stock sells (sell_amount - fee in) | +1.5656B |
| - ETF buys (buy_amount + fee out) | +61.9012B |
| + ETF sells (sell_amount - fee in) | +24.7493B |
| = Expected end cash (from transactions only) | -0.0028B |
| Actual end cash (from logs) | -0.0033B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0005B** |
| Actual end ETF balance (still in cash_etf) | +41.0202B |
| Open stock positions mark value | +11.7325B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.4918B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.3949B |
| Stock buys — fee | +0.0216B |
| Stock sells — gross | +1.5696B |
| Stock sells — fee+tax | +0.0039B |
| **Net stock realized P&L** | **-12.8509B** |
| ETF buys — share cost | +61.8085B |
| ETF buys — friction | +0.0927B |
| ETF sells — gross | +24.7865B |
| ETF sells — friction | +0.0372B |
| **Net ETF cash flow** | **-37.1520B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.506B | +2.315B | -0.191B | -7.48% |
| VHM (BAL) | +2.701B | +2.771B | +0.070B | +2.74% |
| VIC (BAL) | +2.970B | +2.774B | -0.196B | -6.45% |
| TVN (BAL) | +1.310B | +1.263B | -0.047B | -3.45% |
| VHM (VN30) | +2.544B | +2.610B | +0.066B | +2.74% |
| E1VFVN30 (BAL) | +4.738B | +5.108B | +0.370B | +7.81% |
| E1VFVN30 (BAL) | +0.132B | +0.132B | +0.001B | +0.45% |
| E1VFVN30 (BAL) | +2.109B | +2.086B | -0.022B | -1.06% |
| E1VFVN30 (BAL) | +0.514B | +0.498B | -0.017B | -3.24% |
| E1VFVN30 (BAL) | +2.157B | +2.106B | -0.051B | -2.37% |
| E1VFVN30 (BAL) | +0.537B | +0.527B | -0.010B | -1.88% |
| E1VFVN30 (BAL) | +2.484B | +2.456B | -0.028B | -1.11% |
| E1VFVN30 (BAL) | +1.157B | +1.139B | -0.018B | -1.53% |
| E1VFVN30 (BAL) | +0.507B | +0.503B | -0.004B | -0.73% |
| E1VFVN30 (BAL) | +2.079B | +2.072B | -0.006B | -0.31% |
| E1VFVN30 (VN30) | +22.503B | +24.260B | +1.757B | +7.81% |
| E1VFVN30 (VN30) | +0.134B | +0.133B | -0.001B | -1.06% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.851B |
| + ETF net cash flow + MTM | +3.868B |
| + Stock unrealized MTM | +11.732B (cost 12.030B → realized would be -0.298B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4165B |
| + Stock sells (sell_amount - fee in) | +1.5656B |
| - ETF buys (buy_amount + fee out) | +61.9012B |
| + ETF sells (sell_amount - fee in) | +24.7493B |
| = Expected end cash (from transactions only) | -0.0028B |
| Actual end cash (from logs) | -0.0033B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0005B** |
| Actual end ETF balance (still in cash_etf) | +41.0202B |
| Open stock positions mark value | +11.7325B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.4918B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.3949B |
| Stock buys — fee | +0.0216B |
| Stock sells — gross | +2.2043B |
| Stock sells — fee+tax | +0.0055B |
| **Net stock realized P&L** | **-12.2177B** |
| ETF buys — share cost | +62.4385B |
| ETF buys — friction | +0.0937B |
| ETF sells — gross | +24.7865B |
| ETF sells — friction | +0.0372B |
| **Net ETF cash flow** | **-37.7829B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.506B | +2.315B | -0.191B | -7.48% |
| VHM (BAL) | +2.701B | +2.808B | +0.107B | +4.11% |
| VIC (BAL) | +2.970B | +2.868B | -0.101B | -3.27% |
| TVN (BAL) | +1.310B | +1.263B | -0.047B | -3.45% |
| VHM (VN30) | +2.544B | +2.645B | +0.101B | +4.11% |
| E1VFVN30 (BAL) | +4.738B | +5.108B | +0.370B | +7.81% |
| E1VFVN30 (BAL) | +0.132B | +0.132B | +0.001B | +0.45% |
| E1VFVN30 (BAL) | +2.109B | +2.086B | -0.022B | -1.06% |
| E1VFVN30 (BAL) | +0.514B | +0.498B | -0.017B | -3.24% |
| E1VFVN30 (BAL) | +2.157B | +2.106B | -0.051B | -2.37% |
| E1VFVN30 (BAL) | +0.537B | +0.527B | -0.010B | -1.88% |
| E1VFVN30 (BAL) | +2.484B | +2.456B | -0.028B | -1.11% |
| E1VFVN30 (BAL) | +1.157B | +1.139B | -0.018B | -1.53% |
| E1VFVN30 (BAL) | +0.507B | +0.503B | -0.004B | -0.73% |
| E1VFVN30 (BAL) | +2.079B | +2.072B | -0.006B | -0.31% |
| E1VFVN30 (BAL) | +0.630B | +0.630B | +0.000B | +0.00% |
| E1VFVN30 (VN30) | +22.503B | +24.260B | +1.757B | +7.81% |
| E1VFVN30 (VN30) | +0.134B | +0.133B | -0.001B | -1.06% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.218B |
| + ETF net cash flow + MTM | +3.867B |
| + Stock unrealized MTM | +11.898B (cost 12.030B → realized would be -0.132B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4165B |
| + Stock sells (sell_amount - fee in) | +2.1988B |
| - ETF buys (buy_amount + fee out) | +62.5322B |
| + ETF sells (sell_amount - fee in) | +24.7493B |
| = Expected end cash (from transactions only) | -0.0006B |
| Actual end cash (from logs) | -0.0011B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0005B** |
| Actual end ETF balance (still in cash_etf) | +41.6502B |
| Open stock positions mark value | +11.8984B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.5474B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.3949B |
| Stock buys — fee | +0.0216B |
| Stock sells — gross | +2.2043B |
| Stock sells — fee+tax | +0.0055B |
| **Net stock realized P&L** | **-12.2177B** |
| ETF buys — share cost | +62.4385B |
| ETF buys — friction | +0.0937B |
| ETF sells — gross | +24.7865B |
| ETF sells — friction | +0.0372B |
| **Net ETF cash flow** | **-37.7829B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.506B | +2.315B | -0.191B | -7.48% |
| VHM (BAL) | +2.701B | +2.808B | +0.107B | +4.11% |
| VIC (BAL) | +2.970B | +2.868B | -0.101B | -3.27% |
| TVN (BAL) | +1.310B | +1.263B | -0.047B | -3.45% |
| VHM (VN30) | +2.544B | +2.645B | +0.101B | +4.11% |
| E1VFVN30 (BAL) | +4.738B | +5.108B | +0.370B | +7.81% |
| E1VFVN30 (BAL) | +0.132B | +0.132B | +0.001B | +0.45% |
| E1VFVN30 (BAL) | +2.109B | +2.086B | -0.022B | -1.06% |
| E1VFVN30 (BAL) | +0.514B | +0.498B | -0.017B | -3.24% |
| E1VFVN30 (BAL) | +2.157B | +2.106B | -0.051B | -2.37% |
| E1VFVN30 (BAL) | +0.537B | +0.527B | -0.010B | -1.88% |
| E1VFVN30 (BAL) | +2.484B | +2.456B | -0.028B | -1.11% |
| E1VFVN30 (BAL) | +1.157B | +1.139B | -0.018B | -1.53% |
| E1VFVN30 (BAL) | +0.507B | +0.503B | -0.004B | -0.73% |
| E1VFVN30 (BAL) | +2.079B | +2.072B | -0.006B | -0.31% |
| E1VFVN30 (BAL) | +0.630B | +0.630B | +0.000B | +0.00% |
| E1VFVN30 (VN30) | +22.503B | +24.260B | +1.757B | +7.81% |
| E1VFVN30 (VN30) | +0.134B | +0.133B | -0.001B | -1.06% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.218B |
| + ETF net cash flow + MTM | +3.867B |
| + Stock unrealized MTM | +11.898B (cost 12.030B → realized would be -0.132B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4165B |
| + Stock sells (sell_amount - fee in) | +2.1988B |
| - ETF buys (buy_amount + fee out) | +62.5322B |
| + ETF sells (sell_amount - fee in) | +24.7493B |
| = Expected end cash (from transactions only) | -0.0006B |
| Actual end cash (from logs) | -0.0011B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0005B** |
| Actual end ETF balance (still in cash_etf) | +41.6502B |
| Open stock positions mark value | +11.8984B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.5474B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.7929B |
| Stock buys — fee | +0.0222B |
| Stock sells — gross | +2.2043B |
| Stock sells — fee+tax | +0.0055B |
| **Net stock realized P&L** | **-12.6164B** |
| ETF buys — share cost | +64.6256B |
| ETF buys — friction | +0.0969B |
| ETF sells — gross | +27.3770B |
| ETF sells — friction | +0.0411B |
| **Net ETF cash flow** | **-37.3866B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.506B | +2.264B | -0.241B | -9.49% |
| VHM (BAL) | +2.701B | +2.710B | +0.009B | +0.48% |
| VIC (BAL) | +2.970B | +2.702B | -0.268B | -8.88% |
| TVN (BAL) | +1.310B | +1.240B | -0.070B | -5.17% |
| VHM (VN30) | +2.544B | +2.553B | +0.008B | +0.48% |
| E1VFVN30 (BAL) | +2.297B | +2.438B | +0.141B | +6.14% |
| E1VFVN30 (BAL) | +0.132B | +0.130B | -0.001B | -1.10% |
| E1VFVN30 (BAL) | +2.109B | +2.054B | -0.055B | -2.59% |
| E1VFVN30 (BAL) | +0.514B | +0.490B | -0.024B | -4.74% |
| E1VFVN30 (BAL) | +2.157B | +2.073B | -0.084B | -3.88% |
| E1VFVN30 (BAL) | +0.537B | +0.518B | -0.018B | -3.40% |
| E1VFVN30 (BAL) | +2.484B | +2.418B | -0.066B | -2.65% |
| E1VFVN30 (BAL) | +1.157B | +1.121B | -0.035B | -3.05% |
| E1VFVN30 (BAL) | +0.507B | +0.495B | -0.011B | -2.27% |
| E1VFVN30 (BAL) | +2.079B | +2.040B | -0.039B | -1.85% |
| E1VFVN30 (BAL) | +0.630B | +0.620B | -0.010B | -1.55% |
| E1VFVN30 (BAL) | +2.187B | +2.187B | +0.000B | +0.00% |
| E1VFVN30 (VN30) | +22.503B | +23.884B | +1.381B | +6.14% |
| E1VFVN30 (VN30) | +0.134B | +0.130B | -0.003B | -2.59% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.616B |
| + ETF net cash flow + MTM | +3.215B |
| + Stock unrealized MTM | +11.469B (cost 12.030B → realized would be -0.561B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.8151B |
| + Stock sells (sell_amount - fee in) | +2.1988B |
| - ETF buys (buy_amount + fee out) | +64.7225B |
| + ETF sells (sell_amount - fee in) | +27.3359B |
| = Expected end cash (from transactions only) | -0.0030B |
| Actual end cash (from logs) | -0.0035B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0005B** |
| Actual end ETF balance (still in cash_etf) | +40.6012B |
| Open stock positions mark value | +11.4692B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.4649B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.7929B |
| Stock buys — fee | +0.0222B |
| Stock sells — gross | +2.2043B |
| Stock sells — fee+tax | +0.0055B |
| **Net stock realized P&L** | **-12.6164B** |
| ETF buys — share cost | +64.6256B |
| ETF buys — friction | +0.0969B |
| ETF sells — gross | +27.3770B |
| ETF sells — friction | +0.0411B |
| **Net ETF cash flow** | **-37.3866B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.506B | +2.300B | -0.206B | -8.09% |
| VHM (BAL) | +2.701B | +2.712B | +0.011B | +0.55% |
| VIC (BAL) | +2.970B | +2.716B | -0.254B | -8.41% |
| TVN (BAL) | +1.310B | +1.263B | -0.047B | -3.45% |
| VHM (VN30) | +2.544B | +2.555B | +0.010B | +0.55% |
| E1VFVN30 (BAL) | +2.297B | +2.442B | +0.145B | +6.32% |
| E1VFVN30 (BAL) | +0.132B | +0.131B | -0.001B | -0.93% |
| E1VFVN30 (BAL) | +2.109B | +2.057B | -0.051B | -2.43% |
| E1VFVN30 (BAL) | +0.514B | +0.491B | -0.024B | -4.58% |
| E1VFVN30 (BAL) | +2.157B | +2.077B | -0.080B | -3.71% |
| E1VFVN30 (BAL) | +0.537B | +0.519B | -0.017B | -3.23% |
| E1VFVN30 (BAL) | +2.484B | +2.423B | -0.062B | -2.48% |
| E1VFVN30 (BAL) | +1.157B | +1.123B | -0.033B | -2.89% |
| E1VFVN30 (BAL) | +0.507B | +0.496B | -0.011B | -2.10% |
| E1VFVN30 (BAL) | +2.079B | +2.044B | -0.035B | -1.69% |
| E1VFVN30 (BAL) | +0.630B | +0.621B | -0.009B | -1.38% |
| E1VFVN30 (BAL) | +2.187B | +2.191B | +0.004B | +0.17% |
| E1VFVN30 (VN30) | +22.503B | +23.925B | +1.422B | +6.32% |
| E1VFVN30 (VN30) | +0.134B | +0.131B | -0.003B | -2.43% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.616B |
| + ETF net cash flow + MTM | +3.284B |
| + Stock unrealized MTM | +11.544B (cost 12.030B → realized would be -0.486B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.8151B |
| + Stock sells (sell_amount - fee in) | +2.1988B |
| - ETF buys (buy_amount + fee out) | +64.7225B |
| + ETF sells (sell_amount - fee in) | +27.3359B |
| = Expected end cash (from transactions only) | -0.0030B |
| Actual end cash (from logs) | -0.0035B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0005B** |
| Actual end ETF balance (still in cash_etf) | +40.6710B |
| Open stock positions mark value | +11.5444B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.6055B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.7929B |
| Stock buys — fee | +0.0222B |
| Stock sells — gross | +2.2043B |
| Stock sells — fee+tax | +0.0055B |
| **Net stock realized P&L** | **-12.6164B** |
| ETF buys — share cost | +64.6256B |
| ETF buys — friction | +0.0969B |
| ETF sells — gross | +27.3770B |
| ETF sells — friction | +0.0411B |
| **Net ETF cash flow** | **-37.3866B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.506B | +2.295B | -0.211B | -8.29% |
| VHM (BAL) | +2.701B | +2.669B | -0.032B | -1.03% |
| VIC (BAL) | +2.970B | +2.716B | -0.254B | -8.41% |
| TVN (BAL) | +1.310B | +1.308B | -0.002B | +0.00% |
| VHM (VN30) | +2.544B | +2.515B | -0.030B | -1.03% |
| E1VFVN30 (BAL) | +2.297B | +2.439B | +0.142B | +6.17% |
| E1VFVN30 (BAL) | +0.132B | +0.130B | -0.001B | -1.08% |
| E1VFVN30 (BAL) | +2.109B | +2.054B | -0.054B | -2.56% |
| E1VFVN30 (BAL) | +0.514B | +0.490B | -0.024B | -4.72% |
| E1VFVN30 (BAL) | +2.157B | +2.074B | -0.083B | -3.85% |
| E1VFVN30 (BAL) | +0.537B | +0.519B | -0.018B | -3.37% |
| E1VFVN30 (BAL) | +2.484B | +2.419B | -0.065B | -2.62% |
| E1VFVN30 (BAL) | +1.157B | +1.122B | -0.035B | -3.02% |
| E1VFVN30 (BAL) | +0.507B | +0.495B | -0.011B | -2.24% |
| E1VFVN30 (BAL) | +2.079B | +2.041B | -0.038B | -1.83% |
| E1VFVN30 (BAL) | +0.630B | +0.620B | -0.010B | -1.52% |
| E1VFVN30 (BAL) | +2.187B | +2.188B | +0.001B | +0.03% |
| E1VFVN30 (VN30) | +22.503B | +23.891B | +1.388B | +6.17% |
| E1VFVN30 (VN30) | +0.134B | +0.130B | -0.003B | -2.56% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.616B |
| + ETF net cash flow + MTM | +3.226B |
| + Stock unrealized MTM | +11.502B (cost 12.030B → realized would be -0.529B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.8151B |
| + Stock sells (sell_amount - fee in) | +2.1988B |
| - ETF buys (buy_amount + fee out) | +64.7225B |
| + ETF sells (sell_amount - fee in) | +27.3359B |
| = Expected end cash (from transactions only) | -0.0030B |
| Actual end cash (from logs) | -0.0035B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0005B** |
| Actual end ETF balance (still in cash_etf) | +40.6129B |
| Open stock positions mark value | +11.5019B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.5093B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.7929B |
| Stock buys — fee | +0.0222B |
| Stock sells — gross | +2.5979B |
| Stock sells — fee+tax | +0.0065B |
| **Net stock realized P&L** | **-12.2237B** |
| ETF buys — share cost | +65.0149B |
| ETF buys — friction | +0.0975B |
| ETF sells — gross | +27.3770B |
| ETF sells — friction | +0.0411B |
| **Net ETF cash flow** | **-37.7765B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.506B | +2.285B | -0.221B | -8.69% |
| VHM (BAL) | +2.701B | +2.562B | -0.139B | -5.00% |
| VIC (BAL) | +2.970B | +2.709B | -0.261B | -8.64% |
| TVN (BAL) | +1.310B | +1.229B | -0.081B | -6.03% |
| VHM (VN30) | +2.544B | +2.414B | -0.131B | -5.00% |
| E1VFVN30 (BAL) | +2.297B | +2.438B | +0.141B | +6.14% |
| E1VFVN30 (BAL) | +0.132B | +0.130B | -0.001B | -1.10% |
| E1VFVN30 (BAL) | +2.109B | +2.054B | -0.055B | -2.59% |
| E1VFVN30 (BAL) | +0.514B | +0.490B | -0.024B | -4.74% |
| E1VFVN30 (BAL) | +2.157B | +2.073B | -0.084B | -3.88% |
| E1VFVN30 (BAL) | +0.537B | +0.518B | -0.018B | -3.40% |
| E1VFVN30 (BAL) | +2.484B | +2.418B | -0.066B | -2.65% |
| E1VFVN30 (BAL) | +1.157B | +1.121B | -0.035B | -3.05% |
| E1VFVN30 (BAL) | +0.507B | +0.495B | -0.011B | -2.27% |
| E1VFVN30 (BAL) | +2.079B | +2.040B | -0.039B | -1.85% |
| E1VFVN30 (BAL) | +0.630B | +0.620B | -0.010B | -1.55% |
| E1VFVN30 (BAL) | +2.187B | +2.187B | +0.000B | +0.00% |
| E1VFVN30 (BAL) | +0.389B | +0.389B | +0.000B | +0.00% |
| E1VFVN30 (VN30) | +22.503B | +23.884B | +1.381B | +6.14% |
| E1VFVN30 (VN30) | +0.134B | +0.130B | -0.003B | -2.59% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.224B |
| + ETF net cash flow + MTM | +3.214B |
| + Stock unrealized MTM | +11.198B (cost 12.030B → realized would be -0.833B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.8151B |
| + Stock sells (sell_amount - fee in) | +2.5914B |
| - ETF buys (buy_amount + fee out) | +65.1125B |
| + ETF sells (sell_amount - fee in) | +27.3359B |
| = Expected end cash (from transactions only) | -0.0003B |
| Actual end cash (from logs) | -0.0008B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0005B** |
| Actual end ETF balance (still in cash_etf) | +40.9906B |
| Open stock positions mark value | +11.1979B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.1877B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.7929B |
| Stock buys — fee | +0.0222B |
| Stock sells — gross | +2.5979B |
| Stock sells — fee+tax | +0.0065B |
| **Net stock realized P&L** | **-12.2237B** |
| ETF buys — share cost | +65.0149B |
| ETF buys — friction | +0.0975B |
| ETF sells — gross | +27.3770B |
| ETF sells — friction | +0.0411B |
| **Net ETF cash flow** | **-37.7765B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.506B | +2.285B | -0.221B | -8.69% |
| VHM (BAL) | +2.701B | +2.562B | -0.139B | -5.00% |
| VIC (BAL) | +2.970B | +2.709B | -0.261B | -8.64% |
| TVN (BAL) | +1.310B | +1.229B | -0.081B | -6.03% |
| VHM (VN30) | +2.544B | +2.414B | -0.131B | -5.00% |
| E1VFVN30 (BAL) | +2.297B | +2.438B | +0.141B | +6.14% |
| E1VFVN30 (BAL) | +0.132B | +0.130B | -0.001B | -1.10% |
| E1VFVN30 (BAL) | +2.109B | +2.054B | -0.055B | -2.59% |
| E1VFVN30 (BAL) | +0.514B | +0.490B | -0.024B | -4.74% |
| E1VFVN30 (BAL) | +2.157B | +2.073B | -0.084B | -3.88% |
| E1VFVN30 (BAL) | +0.537B | +0.518B | -0.018B | -3.40% |
| E1VFVN30 (BAL) | +2.484B | +2.418B | -0.066B | -2.65% |
| E1VFVN30 (BAL) | +1.157B | +1.121B | -0.035B | -3.05% |
| E1VFVN30 (BAL) | +0.507B | +0.495B | -0.011B | -2.27% |
| E1VFVN30 (BAL) | +2.079B | +2.040B | -0.039B | -1.85% |
| E1VFVN30 (BAL) | +0.630B | +0.620B | -0.010B | -1.55% |
| E1VFVN30 (BAL) | +2.187B | +2.187B | +0.000B | +0.00% |
| E1VFVN30 (BAL) | +0.389B | +0.389B | +0.000B | +0.00% |
| E1VFVN30 (VN30) | +22.503B | +23.884B | +1.381B | +6.14% |
| E1VFVN30 (VN30) | +0.134B | +0.130B | -0.003B | -2.59% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.224B |
| + ETF net cash flow + MTM | +3.214B |
| + Stock unrealized MTM | +11.198B (cost 12.030B → realized would be -0.833B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.8151B |
| + Stock sells (sell_amount - fee in) | +2.5914B |
| - ETF buys (buy_amount + fee out) | +65.1125B |
| + ETF sells (sell_amount - fee in) | +27.3359B |
| = Expected end cash (from transactions only) | -0.0003B |
| Actual end cash (from logs) | -0.0008B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0005B** |
| Actual end ETF balance (still in cash_etf) | +40.9906B |
| Open stock positions mark value | +11.1979B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.1877B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.7929B |
| Stock buys — fee | +0.0222B |
| Stock sells — gross | +2.5979B |
| Stock sells — fee+tax | +0.0065B |
| **Net stock realized P&L** | **-12.2237B** |
| ETF buys — share cost | +65.0149B |
| ETF buys — friction | +0.0975B |
| ETF sells — gross | +27.3770B |
| ETF sells — friction | +0.0411B |
| **Net ETF cash flow** | **-37.7765B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.506B | +2.285B | -0.221B | -8.69% |
| VHM (BAL) | +2.701B | +2.562B | -0.139B | -5.00% |
| VIC (BAL) | +2.970B | +2.709B | -0.261B | -8.64% |
| TVN (BAL) | +1.310B | +1.229B | -0.081B | -6.03% |
| VHM (VN30) | +2.544B | +2.414B | -0.131B | -5.00% |
| E1VFVN30 (BAL) | +2.297B | +2.438B | +0.141B | +6.14% |
| E1VFVN30 (BAL) | +0.132B | +0.130B | -0.001B | -1.10% |
| E1VFVN30 (BAL) | +2.109B | +2.054B | -0.055B | -2.59% |
| E1VFVN30 (BAL) | +0.514B | +0.490B | -0.024B | -4.74% |
| E1VFVN30 (BAL) | +2.157B | +2.073B | -0.084B | -3.88% |
| E1VFVN30 (BAL) | +0.537B | +0.518B | -0.018B | -3.40% |
| E1VFVN30 (BAL) | +2.484B | +2.418B | -0.066B | -2.65% |
| E1VFVN30 (BAL) | +1.157B | +1.121B | -0.035B | -3.05% |
| E1VFVN30 (BAL) | +0.507B | +0.495B | -0.011B | -2.27% |
| E1VFVN30 (BAL) | +2.079B | +2.040B | -0.039B | -1.85% |
| E1VFVN30 (BAL) | +0.630B | +0.620B | -0.010B | -1.55% |
| E1VFVN30 (BAL) | +2.187B | +2.187B | +0.000B | +0.00% |
| E1VFVN30 (BAL) | +0.389B | +0.389B | +0.000B | +0.00% |
| E1VFVN30 (VN30) | +22.503B | +23.884B | +1.381B | +6.14% |
| E1VFVN30 (VN30) | +0.134B | +0.130B | -0.003B | -2.59% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.224B |
| + ETF net cash flow + MTM | +3.214B |
| + Stock unrealized MTM | +11.198B (cost 12.030B → realized would be -0.833B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.8151B |
| + Stock sells (sell_amount - fee in) | +2.5914B |
| - ETF buys (buy_amount + fee out) | +65.1125B |
| + ETF sells (sell_amount - fee in) | +27.3359B |
| = Expected end cash (from transactions only) | -0.0003B |
| Actual end cash (from logs) | -0.0008B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0005B** |
| Actual end ETF balance (still in cash_etf) | +40.9906B |
| Open stock positions mark value | +11.1979B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.1877B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.7929B |
| Stock buys — fee | +0.0222B |
| Stock sells — gross | +2.5979B |
| Stock sells — fee+tax | +0.0065B |
| **Net stock realized P&L** | **-12.2237B** |
| ETF buys — share cost | +65.0149B |
| ETF buys — friction | +0.0975B |
| ETF sells — gross | +27.3770B |
| ETF sells — friction | +0.0411B |
| **Net ETF cash flow** | **-37.7765B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.506B | +2.320B | -0.186B | -7.28% |
| VHM (BAL) | +2.701B | +2.514B | -0.187B | -6.78% |
| VIC (BAL) | +2.970B | +2.669B | -0.301B | -10.00% |
| TVN (BAL) | +1.310B | +1.217B | -0.092B | -6.90% |
| VHM (VN30) | +2.544B | +2.368B | -0.176B | -6.78% |
| E1VFVN30 (BAL) | +2.297B | +2.449B | +0.152B | +6.62% |
| E1VFVN30 (BAL) | +0.132B | +0.131B | -0.001B | -0.65% |
| E1VFVN30 (BAL) | +2.109B | +2.063B | -0.045B | -2.15% |
| E1VFVN30 (BAL) | +0.514B | +0.492B | -0.022B | -4.31% |
| E1VFVN30 (BAL) | +2.157B | +2.083B | -0.074B | -3.44% |
| E1VFVN30 (BAL) | +0.537B | +0.521B | -0.016B | -2.96% |
| E1VFVN30 (BAL) | +2.484B | +2.429B | -0.055B | -2.20% |
| E1VFVN30 (BAL) | +1.157B | +1.126B | -0.030B | -2.61% |
| E1VFVN30 (BAL) | +0.507B | +0.497B | -0.009B | -1.82% |
| E1VFVN30 (BAL) | +2.079B | +2.050B | -0.029B | -1.40% |
| E1VFVN30 (BAL) | +0.630B | +0.623B | -0.007B | -1.10% |
| E1VFVN30 (BAL) | +2.187B | +2.197B | +0.010B | +0.46% |
| E1VFVN30 (BAL) | +0.389B | +0.391B | +0.002B | +0.46% |
| E1VFVN30 (VN30) | +22.503B | +23.994B | +1.490B | +6.62% |
| E1VFVN30 (VN30) | +0.134B | +0.131B | -0.003B | -2.15% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.224B |
| + ETF net cash flow + MTM | +3.402B |
| + Stock unrealized MTM | +11.088B (cost 12.030B → realized would be -0.942B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.8151B |
| + Stock sells (sell_amount - fee in) | +2.5914B |
| - ETF buys (buy_amount + fee out) | +65.1125B |
| + ETF sells (sell_amount - fee in) | +27.3359B |
| = Expected end cash (from transactions only) | -0.0003B |
| Actual end cash (from logs) | -0.0008B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0005B** |
| Actual end ETF balance (still in cash_etf) | +41.1783B |
| Open stock positions mark value | +11.0884B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.2659B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.7929B |
| Stock buys — fee | +0.0222B |
| Stock sells — gross | +2.5979B |
| Stock sells — fee+tax | +0.0065B |
| **Net stock realized P&L** | **-12.2237B** |
| ETF buys — share cost | +65.0149B |
| ETF buys — friction | +0.0975B |
| ETF sells — gross | +27.3770B |
| ETF sells — friction | +0.0411B |
| **Net ETF cash flow** | **-37.7765B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.506B | +2.320B | -0.186B | -7.28% |
| VHM (BAL) | +2.701B | +2.514B | -0.187B | -6.78% |
| VIC (BAL) | +2.970B | +2.669B | -0.301B | -10.00% |
| TVN (BAL) | +1.310B | +1.217B | -0.092B | -6.90% |
| VHM (VN30) | +2.544B | +2.368B | -0.176B | -6.78% |
| E1VFVN30 (BAL) | +2.297B | +2.449B | +0.152B | +6.62% |
| E1VFVN30 (BAL) | +0.132B | +0.131B | -0.001B | -0.65% |
| E1VFVN30 (BAL) | +2.109B | +2.063B | -0.045B | -2.15% |
| E1VFVN30 (BAL) | +0.514B | +0.492B | -0.022B | -4.31% |
| E1VFVN30 (BAL) | +2.157B | +2.083B | -0.074B | -3.44% |
| E1VFVN30 (BAL) | +0.537B | +0.521B | -0.016B | -2.96% |
| E1VFVN30 (BAL) | +2.484B | +2.429B | -0.055B | -2.20% |
| E1VFVN30 (BAL) | +1.157B | +1.126B | -0.030B | -2.61% |
| E1VFVN30 (BAL) | +0.507B | +0.497B | -0.009B | -1.82% |
| E1VFVN30 (BAL) | +2.079B | +2.050B | -0.029B | -1.40% |
| E1VFVN30 (BAL) | +0.630B | +0.623B | -0.007B | -1.10% |
| E1VFVN30 (BAL) | +2.187B | +2.197B | +0.010B | +0.46% |
| E1VFVN30 (BAL) | +0.389B | +0.391B | +0.002B | +0.46% |
| E1VFVN30 (VN30) | +22.503B | +23.994B | +1.490B | +6.62% |
| E1VFVN30 (VN30) | +0.134B | +0.131B | -0.003B | -2.15% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.224B |
| + ETF net cash flow + MTM | +3.402B |
| + Stock unrealized MTM | +11.088B (cost 12.030B → realized would be -0.942B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.8151B |
| + Stock sells (sell_amount - fee in) | +2.5914B |
| - ETF buys (buy_amount + fee out) | +65.1125B |
| + ETF sells (sell_amount - fee in) | +27.3359B |
| = Expected end cash (from transactions only) | -0.0003B |
| Actual end cash (from logs) | -0.0008B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0005B** |
| Actual end ETF balance (still in cash_etf) | +41.1783B |
| Open stock positions mark value | +11.0884B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.2659B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.7929B |
| Stock buys — fee | +0.0222B |
| Stock sells — gross | +2.5979B |
| Stock sells — fee+tax | +0.0065B |
| **Net stock realized P&L** | **-12.2237B** |
| ETF buys — share cost | +65.0149B |
| ETF buys — friction | +0.0975B |
| ETF sells — gross | +27.3770B |
| ETF sells — friction | +0.0411B |
| **Net ETF cash flow** | **-37.7765B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.506B | +2.335B | -0.171B | -6.68% |
| VHM (BAL) | +2.701B | +2.522B | -0.180B | -6.51% |
| VIC (BAL) | +2.970B | +2.688B | -0.282B | -9.35% |
| TVN (BAL) | +1.310B | +1.263B | -0.047B | -3.45% |
| VHM (VN30) | +2.544B | +2.375B | -0.169B | -6.51% |
| E1VFVN30 (BAL) | +2.297B | +2.453B | +0.156B | +6.77% |
| E1VFVN30 (BAL) | +0.132B | +0.131B | -0.001B | -0.51% |
| E1VFVN30 (BAL) | +2.109B | +2.066B | -0.042B | -2.01% |
| E1VFVN30 (BAL) | +0.514B | +0.493B | -0.021B | -4.17% |
| E1VFVN30 (BAL) | +2.157B | +2.086B | -0.071B | -3.30% |
| E1VFVN30 (BAL) | +0.537B | +0.522B | -0.015B | -2.82% |
| E1VFVN30 (BAL) | +2.484B | +2.433B | -0.051B | -2.06% |
| E1VFVN30 (BAL) | +1.157B | +1.128B | -0.029B | -2.47% |
| E1VFVN30 (BAL) | +0.507B | +0.498B | -0.009B | -1.68% |
| E1VFVN30 (BAL) | +2.079B | +2.052B | -0.026B | -1.26% |
| E1VFVN30 (BAL) | +0.630B | +0.624B | -0.006B | -0.96% |
| E1VFVN30 (BAL) | +2.187B | +2.200B | +0.013B | +0.60% |
| E1VFVN30 (BAL) | +0.389B | +0.392B | +0.002B | +0.60% |
| E1VFVN30 (VN30) | +22.503B | +24.028B | +1.524B | +6.77% |
| E1VFVN30 (VN30) | +0.134B | +0.131B | -0.003B | -2.01% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.224B |
| + ETF net cash flow + MTM | +3.460B |
| + Stock unrealized MTM | +11.182B (cost 12.030B → realized would be -0.848B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.8151B |
| + Stock sells (sell_amount - fee in) | +2.5914B |
| - ETF buys (buy_amount + fee out) | +65.1125B |
| + ETF sells (sell_amount - fee in) | +27.3359B |
| = Expected end cash (from transactions only) | -0.0003B |
| Actual end cash (from logs) | -0.0008B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0005B** |
| Actual end ETF balance (still in cash_etf) | +41.2369B |
| Open stock positions mark value | +11.1824B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.4185B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.7929B |
| Stock buys — fee | +0.0222B |
| Stock sells — gross | +2.5979B |
| Stock sells — fee+tax | +0.0065B |
| **Net stock realized P&L** | **-12.2237B** |
| ETF buys — share cost | +65.0149B |
| ETF buys — friction | +0.0975B |
| ETF sells — gross | +27.3770B |
| ETF sells — friction | +0.0411B |
| **Net ETF cash flow** | **-37.7765B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.506B | +2.335B | -0.171B | -6.68% |
| VHM (BAL) | +2.701B | +2.494B | -0.207B | -7.53% |
| VIC (BAL) | +2.970B | +2.660B | -0.309B | -10.28% |
| TVN (BAL) | +1.310B | +1.251B | -0.058B | -4.31% |
| VHM (VN30) | +2.544B | +2.349B | -0.195B | -7.53% |
| E1VFVN30 (BAL) | +2.297B | +2.441B | +0.144B | +6.26% |
| E1VFVN30 (BAL) | +0.132B | +0.131B | -0.001B | -0.99% |
| E1VFVN30 (BAL) | +2.109B | +2.056B | -0.052B | -2.48% |
| E1VFVN30 (BAL) | +0.514B | +0.490B | -0.024B | -4.63% |
| E1VFVN30 (BAL) | +2.157B | +2.076B | -0.081B | -3.77% |
| E1VFVN30 (BAL) | +0.537B | +0.519B | -0.018B | -3.29% |
| E1VFVN30 (BAL) | +2.484B | +2.421B | -0.063B | -2.54% |
| E1VFVN30 (BAL) | +1.157B | +1.123B | -0.034B | -2.94% |
| E1VFVN30 (BAL) | +0.507B | +0.496B | -0.011B | -2.15% |
| E1VFVN30 (BAL) | +2.079B | +2.043B | -0.036B | -1.74% |
| E1VFVN30 (BAL) | +0.630B | +0.621B | -0.009B | -1.44% |
| E1VFVN30 (BAL) | +2.187B | +2.190B | +0.003B | +0.11% |
| E1VFVN30 (BAL) | +0.389B | +0.390B | +0.000B | +0.11% |
| E1VFVN30 (VN30) | +22.503B | +23.912B | +1.408B | +6.26% |
| E1VFVN30 (VN30) | +0.134B | +0.131B | -0.003B | -2.48% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.224B |
| + ETF net cash flow + MTM | +3.261B |
| + Stock unrealized MTM | +11.090B (cost 12.030B → realized would be -0.941B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.8151B |
| + Stock sells (sell_amount - fee in) | +2.5914B |
| - ETF buys (buy_amount + fee out) | +65.1125B |
| + ETF sells (sell_amount - fee in) | +27.3359B |
| = Expected end cash (from transactions only) | -0.0003B |
| Actual end cash (from logs) | -0.0008B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0005B** |
| Actual end ETF balance (still in cash_etf) | +41.0375B |
| Open stock positions mark value | +11.0896B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.1263B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +15.1681B |
| Stock buys — fee | +0.0228B |
| Stock sells — gross | +2.5979B |
| Stock sells — fee+tax | +0.0065B |
| **Net stock realized P&L** | **-12.5995B** |
| ETF buys — share cost | +67.2608B |
| ETF buys — friction | +0.1009B |
| ETF sells — gross | +30.0030B |
| ETF sells — friction | +0.0450B |
| **Net ETF cash flow** | **-37.4036B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PAN (BAL) | +2.506B | +2.320B | -0.186B | -7.28% |
| VHM (BAL) | +2.701B | +2.667B | -0.034B | -1.10% |
| VIC (BAL) | +2.970B | +2.846B | -0.124B | -4.02% |
| TVN (BAL) | +1.310B | +1.263B | -0.047B | -3.45% |
| VHM (VN30) | +2.544B | +2.513B | -0.032B | -1.10% |
| E1VFVN30 (BAL) | +2.079B | +2.048B | -0.031B | -1.51% |
| E1VFVN30 (BAL) | +0.514B | +0.495B | -0.019B | -3.68% |
| E1VFVN30 (BAL) | +2.157B | +2.097B | -0.061B | -2.81% |
| E1VFVN30 (BAL) | +0.537B | +0.524B | -0.012B | -2.32% |
| E1VFVN30 (BAL) | +2.484B | +2.445B | -0.039B | -1.56% |
| E1VFVN30 (BAL) | +1.157B | +1.134B | -0.023B | -1.97% |
| E1VFVN30 (BAL) | +0.507B | +0.501B | -0.006B | -1.17% |
| E1VFVN30 (BAL) | +2.079B | +2.063B | -0.016B | -0.76% |
| E1VFVN30 (BAL) | +0.630B | +0.627B | -0.003B | -0.45% |
| E1VFVN30 (BAL) | +2.187B | +2.211B | +0.024B | +1.12% |
| E1VFVN30 (BAL) | +0.389B | +0.394B | +0.004B | +1.12% |
| E1VFVN30 (BAL) | +2.246B | +2.246B | +0.000B | +0.00% |
| E1VFVN30 (VN30) | +22.503B | +24.151B | +1.647B | +7.32% |
| E1VFVN30 (VN30) | +0.134B | +0.132B | -0.002B | -1.51% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.599B |
| + ETF net cash flow + MTM | +3.664B |
| + Stock unrealized MTM | +11.609B (cost 12.030B → realized would be -0.422B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +15.1908B |
| + Stock sells (sell_amount - fee in) | +2.5914B |
| - ETF buys (buy_amount + fee out) | +67.3616B |
| + ETF sells (sell_amount - fee in) | +29.9580B |
| = Expected end cash (from transactions only) | -0.0031B |
| Actual end cash (from logs) | -0.0036B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0005B** |
| Actual end ETF balance (still in cash_etf) | +41.0679B |
| Open stock positions mark value | +11.6087B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.0481B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.5094B |
| Stock buys — fee | +0.0188B |
| Stock sells — gross | +2.5979B |
| Stock sells — fee+tax | +0.0065B |
| **Net stock realized P&L** | **-9.9368B** |
| ETF buys — share cost | +67.2049B |
| ETF buys — friction | +0.1008B |
| ETF sells — gross | +27.2803B |
| ETF sells — friction | +0.0409B |
| **Net ETF cash flow** | **-40.0663B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VHM (BAL) | +2.544B | +2.704B | +0.160B | +6.44% |
| VIC (BAL) | +2.969B | +3.045B | +0.076B | +2.71% |
| TVN (BAL) | +1.310B | +1.308B | -0.002B | +0.00% |
| VHM (VN30) | +2.544B | +2.704B | +0.160B | +6.44% |
| E1VFVN30 (BAL) | +2.386B | +2.571B | +0.185B | +7.75% |
| E1VFVN30 (BAL) | +2.121B | +2.098B | -0.024B | -1.12% |
| E1VFVN30 (BAL) | +0.514B | +0.497B | -0.017B | -3.30% |
| E1VFVN30 (BAL) | +2.174B | +2.122B | -0.053B | -2.42% |
| E1VFVN30 (BAL) | +0.537B | +0.526B | -0.010B | -1.94% |
| E1VFVN30 (BAL) | +2.482B | +2.453B | -0.029B | -1.17% |
| E1VFVN30 (BAL) | +1.157B | +1.138B | -0.018B | -1.58% |
| E1VFVN30 (BAL) | +0.507B | +0.503B | -0.004B | -0.78% |
| E1VFVN30 (BAL) | +2.086B | +2.079B | -0.008B | -0.37% |
| E1VFVN30 (BAL) | +0.630B | +0.630B | -0.000B | -0.06% |
| E1VFVN30 (BAL) | +2.208B | +2.242B | +0.033B | +1.52% |
| E1VFVN30 (BAL) | +0.389B | +0.395B | +0.006B | +1.52% |
| E1VFVN30 (BAL) | +2.265B | +2.274B | +0.009B | +0.40% |
| E1VFVN30 (VN30) | +22.503B | +24.247B | +1.743B | +7.75% |
| E1VFVN30 (VN30) | +0.134B | +0.132B | -0.001B | -1.12% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -9.937B |
| + ETF net cash flow + MTM | +3.840B |
| + Stock unrealized MTM | +9.761B (cost 9.368B → realized would be +0.393B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.5281B |
| + Stock sells (sell_amount - fee in) | +2.5914B |
| - ETF buys (buy_amount + fee out) | +67.3057B |
| + ETF sells (sell_amount - fee in) | +27.2394B |
| = Expected end cash (from transactions only) | -0.0030B |
| Actual end cash (from logs) | -0.0036B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0006B** |
| Actual end ETF balance (still in cash_etf) | +43.9062B |
| Open stock positions mark value | +9.7613B |
| = **Final NAV (cash + ETF + open stocks)** | **+54.0309B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +11.7362B |
| Stock buys — fee | +0.0176B |
| Stock sells — gross | +2.2043B |
| Stock sells — fee+tax | +0.0055B |
| **Net stock realized P&L** | **-9.5550B** |
| ETF buys — share cost | +62.3423B |
| ETF buys — friction | +0.0935B |
| ETF sells — gross | +22.0233B |
| ETF sells — friction | +0.0330B |
| **Net ETF cash flow** | **-40.4455B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VHM (BAL) | +2.544B | +2.715B | +0.170B | +6.85% |
| VIC (BAL) | +2.969B | +3.173B | +0.203B | +7.01% |
| TVN (BAL) | +1.310B | +1.251B | -0.058B | -4.31% |
| VHM (VN30) | +2.544B | +2.715B | +0.170B | +6.85% |
| E1VFVN30 (BAL) | +7.311B | +7.885B | +0.573B | +7.84% |
| E1VFVN30 (BAL) | +2.121B | +2.099B | -0.022B | -1.03% |
| E1VFVN30 (BAL) | +0.514B | +0.498B | -0.017B | -3.22% |
| E1VFVN30 (BAL) | +2.174B | +2.123B | -0.051B | -2.34% |
| E1VFVN30 (BAL) | +0.537B | +0.527B | -0.010B | -1.85% |
| E1VFVN30 (BAL) | +2.482B | +2.455B | -0.027B | -1.09% |
| E1VFVN30 (BAL) | +1.157B | +1.139B | -0.017B | -1.50% |
| E1VFVN30 (BAL) | +0.507B | +0.503B | -0.004B | -0.70% |
| E1VFVN30 (BAL) | +2.086B | +2.081B | -0.006B | -0.28% |
| E1VFVN30 (BAL) | +0.630B | +0.630B | +0.000B | +0.03% |
| E1VFVN30 (VN30) | +22.503B | +24.267B | +1.764B | +7.84% |
| E1VFVN30 (VN30) | +0.134B | +0.133B | -0.001B | -1.03% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -9.555B |
| + ETF net cash flow + MTM | +3.894B |
| + Stock unrealized MTM | +9.853B (cost 9.368B → realized would be +0.485B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +11.7538B |
| + Stock sells (sell_amount - fee in) | +2.1988B |
| - ETF buys (buy_amount + fee out) | +62.4358B |
| + ETF sells (sell_amount - fee in) | +21.9903B |
| = Expected end cash (from transactions only) | -0.0006B |
| Actual end cash (from logs) | -0.0012B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0006B** |
| Actual end ETF balance (still in cash_etf) | +44.3398B |
| Open stock positions mark value | +9.8532B |
| = **Final NAV (cash + ETF + open stocks)** | **+54.1919B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.5094B |
| Stock buys — fee | +0.0188B |
| Stock sells — gross | +2.9609B |
| Stock sells — fee+tax | +0.0074B |
| **Net stock realized P&L** | **-9.5746B** |
| ETF buys — share cost | +67.5636B |
| ETF buys — friction | +0.1013B |
| ETF sells — gross | +27.2803B |
| ETF sells — friction | +0.0409B |
| **Net ETF cash flow** | **-40.4255B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VHM (BAL) | +2.544B | +2.777B | +0.233B | +9.32% |
| VIC (BAL) | +2.969B | +3.193B | +0.224B | +7.71% |
| TVN (BAL) | +1.310B | +1.240B | -0.070B | -5.17% |
| VHM (VN30) | +2.544B | +2.777B | +0.233B | +9.32% |
| E1VFVN30 (BAL) | +2.386B | +2.598B | +0.212B | +8.90% |
| E1VFVN30 (BAL) | +2.121B | +2.120B | -0.001B | -0.06% |
| E1VFVN30 (BAL) | +0.514B | +0.503B | -0.012B | -2.26% |
| E1VFVN30 (BAL) | +2.174B | +2.144B | -0.030B | -1.38% |
| E1VFVN30 (BAL) | +0.537B | +0.532B | -0.005B | -0.88% |
| E1VFVN30 (BAL) | +2.482B | +2.480B | -0.003B | -0.11% |
| E1VFVN30 (BAL) | +1.157B | +1.151B | -0.006B | -0.53% |
| E1VFVN30 (BAL) | +0.507B | +0.508B | +0.001B | +0.28% |
| E1VFVN30 (BAL) | +2.086B | +2.101B | +0.015B | +0.70% |
| E1VFVN30 (BAL) | +0.630B | +0.636B | +0.006B | +1.01% |
| E1VFVN30 (BAL) | +2.208B | +2.266B | +0.058B | +2.60% |
| E1VFVN30 (BAL) | +0.389B | +0.399B | +0.010B | +2.60% |
| E1VFVN30 (BAL) | +2.265B | +2.298B | +0.033B | +1.47% |
| E1VFVN30 (BAL) | +0.359B | +0.359B | +0.000B | +0.00% |
| E1VFVN30 (VN30) | +22.503B | +24.506B | +2.003B | +8.90% |
| E1VFVN30 (VN30) | +0.134B | +0.134B | -0.000B | -0.06% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -9.575B |
| + ETF net cash flow + MTM | +4.310B |
| + Stock unrealized MTM | +9.988B (cost 9.368B → realized would be +0.620B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.5281B |
| + Stock sells (sell_amount - fee in) | +2.9535B |
| - ETF buys (buy_amount + fee out) | +67.6649B |
| + ETF sells (sell_amount - fee in) | +27.2394B |
| = Expected end cash (from transactions only) | -0.0001B |
| Actual end cash (from logs) | -0.0007B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0006B** |
| Actual end ETF balance (still in cash_etf) | +44.7353B |
| Open stock positions mark value | +9.9880B |
| = **Final NAV (cash + ETF + open stocks)** | **+54.7226B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.5094B |
| Stock buys — fee | +0.0188B |
| Stock sells — gross | +2.9609B |
| Stock sells — fee+tax | +0.0074B |
| **Net stock realized P&L** | **-9.5746B** |
| ETF buys — share cost | +67.5636B |
| ETF buys — friction | +0.1013B |
| ETF sells — gross | +27.2803B |
| ETF sells — friction | +0.0409B |
| **Net ETF cash flow** | **-40.4255B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VHM (BAL) | +2.544B | +2.723B | +0.179B | +7.19% |
| VIC (BAL) | +2.969B | +3.117B | +0.148B | +5.14% |
| TVN (BAL) | +1.310B | +1.319B | +0.009B | +0.86% |
| VHM (VN30) | +2.544B | +2.723B | +0.179B | +7.19% |
| E1VFVN30 (BAL) | +2.386B | +2.594B | +0.208B | +8.72% |
| E1VFVN30 (BAL) | +2.121B | +2.117B | -0.005B | -0.22% |
| E1VFVN30 (BAL) | +0.514B | +0.502B | -0.012B | -2.43% |
| E1VFVN30 (BAL) | +2.174B | +2.141B | -0.033B | -1.54% |
| E1VFVN30 (BAL) | +0.537B | +0.531B | -0.006B | -1.05% |
| E1VFVN30 (BAL) | +2.482B | +2.475B | -0.007B | -0.28% |
| E1VFVN30 (BAL) | +1.157B | +1.149B | -0.008B | -0.69% |
| E1VFVN30 (BAL) | +0.507B | +0.507B | +0.001B | +0.11% |
| E1VFVN30 (BAL) | +2.086B | +2.098B | +0.011B | +0.53% |
| E1VFVN30 (BAL) | +0.630B | +0.635B | +0.005B | +0.85% |
| E1VFVN30 (BAL) | +2.208B | +2.262B | +0.054B | +2.43% |
| E1VFVN30 (BAL) | +0.389B | +0.399B | +0.009B | +2.43% |
| E1VFVN30 (BAL) | +2.265B | +2.294B | +0.029B | +1.30% |
| E1VFVN30 (BAL) | +0.359B | +0.358B | -0.001B | -0.17% |
| E1VFVN30 (VN30) | +22.503B | +24.465B | +1.962B | +8.72% |
| E1VFVN30 (VN30) | +0.134B | +0.134B | -0.000B | -0.22% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -9.575B |
| + ETF net cash flow + MTM | +4.235B |
| + Stock unrealized MTM | +9.883B (cost 9.368B → realized would be +0.515B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.5281B |
| + Stock sells (sell_amount - fee in) | +2.9535B |
| - ETF buys (buy_amount + fee out) | +67.6649B |
| + ETF sells (sell_amount - fee in) | +27.2394B |
| = Expected end cash (from transactions only) | -0.0001B |
| Actual end cash (from logs) | -0.0007B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0006B** |
| Actual end ETF balance (still in cash_etf) | +44.6604B |
| Open stock positions mark value | +9.8829B |
| = **Final NAV (cash + ETF + open stocks)** | **+54.5425B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.5094B |
| Stock buys — fee | +0.0188B |
| Stock sells — gross | +2.9609B |
| Stock sells — fee+tax | +0.0074B |
| **Net stock realized P&L** | **-9.5746B** |
| ETF buys — share cost | +67.5636B |
| ETF buys — friction | +0.1013B |
| ETF sells — gross | +27.2803B |
| ETF sells — friction | +0.0409B |
| **Net ETF cash flow** | **-40.4255B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VHM (BAL) | +2.544B | +2.723B | +0.179B | +7.19% |
| VIC (BAL) | +2.969B | +3.117B | +0.148B | +5.14% |
| TVN (BAL) | +1.310B | +1.319B | +0.009B | +0.86% |
| VHM (VN30) | +2.544B | +2.723B | +0.179B | +7.19% |
| E1VFVN30 (BAL) | +2.386B | +2.594B | +0.208B | +8.72% |
| E1VFVN30 (BAL) | +2.121B | +2.117B | -0.005B | -0.22% |
| E1VFVN30 (BAL) | +0.514B | +0.502B | -0.012B | -2.43% |
| E1VFVN30 (BAL) | +2.174B | +2.141B | -0.033B | -1.54% |
| E1VFVN30 (BAL) | +0.537B | +0.531B | -0.006B | -1.05% |
| E1VFVN30 (BAL) | +2.482B | +2.475B | -0.007B | -0.28% |
| E1VFVN30 (BAL) | +1.157B | +1.149B | -0.008B | -0.69% |
| E1VFVN30 (BAL) | +0.507B | +0.507B | +0.001B | +0.11% |
| E1VFVN30 (BAL) | +2.086B | +2.098B | +0.011B | +0.53% |
| E1VFVN30 (BAL) | +0.630B | +0.635B | +0.005B | +0.85% |
| E1VFVN30 (BAL) | +2.208B | +2.262B | +0.054B | +2.43% |
| E1VFVN30 (BAL) | +0.389B | +0.399B | +0.009B | +2.43% |
| E1VFVN30 (BAL) | +2.265B | +2.294B | +0.029B | +1.30% |
| E1VFVN30 (BAL) | +0.359B | +0.358B | -0.001B | -0.17% |
| E1VFVN30 (VN30) | +22.503B | +24.465B | +1.962B | +8.72% |
| E1VFVN30 (VN30) | +0.134B | +0.134B | -0.000B | -0.22% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -9.575B |
| + ETF net cash flow + MTM | +4.235B |
| + Stock unrealized MTM | +9.883B (cost 9.368B → realized would be +0.515B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.5281B |
| + Stock sells (sell_amount - fee in) | +2.9535B |
| - ETF buys (buy_amount + fee out) | +67.6649B |
| + ETF sells (sell_amount - fee in) | +27.2394B |
| = Expected end cash (from transactions only) | -0.0001B |
| Actual end cash (from logs) | -0.0007B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0006B** |
| Actual end ETF balance (still in cash_etf) | +44.6604B |
| Open stock positions mark value | +9.8829B |
| = **Final NAV (cash + ETF + open stocks)** | **+54.5425B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.5094B |
| Stock buys — fee | +0.0188B |
| Stock sells — gross | +2.9609B |
| Stock sells — fee+tax | +0.0074B |
| **Net stock realized P&L** | **-9.5746B** |
| ETF buys — share cost | +67.4963B |
| ETF buys — friction | +0.1012B |
| ETF sells — gross | +27.2128B |
| ETF sells — friction | +0.0408B |
| **Net ETF cash flow** | **-40.4255B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VHM (BAL) | +2.544B | +2.622B | +0.078B | +3.22% |
| VIC (BAL) | +2.969B | +3.117B | +0.148B | +5.14% |
| TVN (BAL) | +1.310B | +1.319B | +0.009B | +0.86% |
| VHM (VN30) | +2.544B | +2.622B | +0.078B | +3.22% |
| E1VFVN30 (BAL) | +2.448B | +2.662B | +0.213B | +8.72% |
| E1VFVN30 (BAL) | +2.112B | +2.108B | -0.005B | -0.22% |
| E1VFVN30 (BAL) | +0.514B | +0.502B | -0.012B | -2.43% |
| E1VFVN30 (BAL) | +2.164B | +2.131B | -0.033B | -1.54% |
| E1VFVN30 (BAL) | +0.537B | +0.531B | -0.006B | -1.05% |
| E1VFVN30 (BAL) | +2.472B | +2.465B | -0.007B | -0.28% |
| E1VFVN30 (BAL) | +1.147B | +1.139B | -0.008B | -0.69% |
| E1VFVN30 (BAL) | +0.507B | +0.507B | +0.001B | +0.11% |
| E1VFVN30 (BAL) | +2.077B | +2.088B | +0.011B | +0.53% |
| E1VFVN30 (BAL) | +0.630B | +0.635B | +0.005B | +0.85% |
| E1VFVN30 (BAL) | +2.199B | +2.252B | +0.053B | +2.43% |
| E1VFVN30 (BAL) | +0.389B | +0.399B | +0.009B | +2.43% |
| E1VFVN30 (BAL) | +2.256B | +2.285B | +0.029B | +1.30% |
| E1VFVN30 (BAL) | +0.359B | +0.358B | -0.001B | -0.17% |
| E1VFVN30 (VN30) | +22.503B | +24.465B | +1.962B | +8.72% |
| E1VFVN30 (VN30) | +0.134B | +0.134B | -0.000B | -0.22% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -9.575B |
| + ETF net cash flow + MTM | +4.235B |
| + Stock unrealized MTM | +9.681B (cost 9.368B → realized would be +0.313B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.5281B |
| + Stock sells (sell_amount - fee in) | +2.9535B |
| - ETF buys (buy_amount + fee out) | +67.5975B |
| + ETF sells (sell_amount - fee in) | +27.1720B |
| = Expected end cash (from transactions only) | -0.0001B |
| Actual end cash (from logs) | -0.0007B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0006B** |
| Actual end ETF balance (still in cash_etf) | +44.6606B |
| Open stock positions mark value | +9.6810B |
| = **Final NAV (cash + ETF + open stocks)** | **+54.3409B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +21.2500B |
| Stock buys — fee | +0.0319B |
| Stock sells — gross | +2.9609B |
| Stock sells — fee+tax | +0.0074B |
| **Net stock realized P&L** | **-18.3284B** |
| ETF buys — share cost | +67.4963B |
| ETF buys — friction | +0.1012B |
| ETF sells — gross | +35.9805B |
| ETF sells — friction | +0.0540B |
| **Net ETF cash flow** | **-31.6710B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VHM (BAL) | +2.544B | +2.642B | +0.097B | +3.97% |
| VIC (BAL) | +2.969B | +3.159B | +0.190B | +6.54% |
| TVN (BAL) | +1.310B | +1.308B | -0.002B | +0.00% |
| PVD (BAL) | +2.720B | +2.716B | -0.004B | +0.00% |
| VCG (BAL) | +2.988B | +2.983B | -0.004B | +0.00% |
| VHM (VN30) | +2.544B | +2.642B | +0.097B | +3.97% |
| PVD (VN30) | +2.725B | +2.721B | -0.004B | +0.00% |
| E1VFVN30 (BAL) | +1.399B | +1.380B | -0.018B | -1.32% |
| E1VFVN30 (BAL) | +0.537B | +0.532B | -0.004B | -0.83% |
| E1VFVN30 (BAL) | +2.472B | +2.471B | -0.001B | -0.06% |
| E1VFVN30 (BAL) | +1.147B | +1.141B | -0.005B | -0.47% |
| E1VFVN30 (BAL) | +0.507B | +0.508B | +0.002B | +0.34% |
| E1VFVN30 (BAL) | +2.077B | +2.092B | +0.016B | +0.76% |
| E1VFVN30 (BAL) | +0.630B | +0.637B | +0.007B | +1.07% |
| E1VFVN30 (BAL) | +2.199B | +2.258B | +0.059B | +2.66% |
| E1VFVN30 (BAL) | +0.389B | +0.400B | +0.010B | +2.66% |
| E1VFVN30 (BAL) | +2.256B | +2.290B | +0.034B | +1.53% |
| E1VFVN30 (BAL) | +0.359B | +0.359B | +0.000B | +0.06% |
| E1VFVN30 (VN30) | +19.998B | +21.790B | +1.792B | +8.96% |
| E1VFVN30 (VN30) | +0.134B | +0.134B | +0.000B | +0.00% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -18.328B |
| + ETF net cash flow + MTM | +4.322B |
| + Stock unrealized MTM | +18.170B (cost 17.801B → realized would be +0.369B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +21.2819B |
| + Stock sells (sell_amount - fee in) | +2.9535B |
| - ETF buys (buy_amount + fee out) | +67.5975B |
| + ETF sells (sell_amount - fee in) | +35.9265B |
| = Expected end cash (from transactions only) | +0.0006B |
| Actual end cash (from logs) | +0.0000B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0006B** |
| Actual end ETF balance (still in cash_etf) | +35.9928B |
| Open stock positions mark value | +18.1703B |
| = **Final NAV (cash + ETF + open stocks)** | **+54.4830B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +24.3207B |
| Stock buys — fee | +0.0365B |
| Stock sells — gross | +2.9609B |
| Stock sells — fee+tax | +0.0074B |
| **Net stock realized P&L** | **-21.4036B** |
| ETF buys — share cost | +70.1473B |
| ETF buys — friction | +0.1052B |
| ETF sells — gross | +41.7154B |
| ETF sells — friction | +0.0626B |
| **Net ETF cash flow** | **-28.5998B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VHM (BAL) | +2.544B | +2.588B | +0.043B | +1.85% |
| VIC (BAL) | +2.969B | +3.159B | +0.190B | +6.54% |
| TVN (BAL) | +1.310B | +1.341B | +0.032B | +2.59% |
| PVD (BAL) | +2.720B | +2.779B | +0.058B | +2.29% |
| VCG (BAL) | +2.988B | +2.983B | -0.004B | +0.00% |
| TPB (BAL) | +2.728B | +2.724B | -0.004B | +0.00% |
| VHM (VN30) | +2.544B | +2.588B | +0.043B | +1.85% |
| PVD (VN30) | +2.725B | +2.784B | +0.058B | +2.29% |
| E1VFVN30 (BAL) | +0.330B | +0.333B | +0.003B | +0.92% |
| E1VFVN30 (BAL) | +2.077B | +2.105B | +0.028B | +1.35% |
| E1VFVN30 (BAL) | +0.630B | +0.640B | +0.010B | +1.66% |
| E1VFVN30 (BAL) | +2.199B | +2.271B | +0.072B | +3.26% |
| E1VFVN30 (BAL) | +0.389B | +0.402B | +0.013B | +3.26% |
| E1VFVN30 (BAL) | +2.256B | +2.303B | +0.048B | +2.12% |
| E1VFVN30 (BAL) | +0.359B | +0.361B | +0.002B | +0.64% |
| E1VFVN30 (BAL) | +2.651B | +2.651B | +0.000B | +0.00% |
| E1VFVN30 (VN30) | +19.998B | +21.918B | +1.920B | +9.60% |
| E1VFVN30 (VN30) | +0.134B | +0.135B | +0.001B | +0.59% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -21.404B |
| + ETF net cash flow + MTM | +4.520B |
| + Stock unrealized MTM | +20.945B (cost 20.529B → realized would be +0.416B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +24.3571B |
| + Stock sells (sell_amount - fee in) | +2.9535B |
| - ETF buys (buy_amount + fee out) | +70.2526B |
| + ETF sells (sell_amount - fee in) | +41.6528B |
| = Expected end cash (from transactions only) | -0.0034B |
| Actual end cash (from logs) | -0.0040B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0006B** |
| Actual end ETF balance (still in cash_etf) | +33.1197B |
| Open stock positions mark value | +20.9448B |
| = **Final NAV (cash + ETF + open stocks)** | **+54.7196B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +24.3207B |
| Stock buys — fee | +0.0365B |
| Stock sells — gross | +2.9609B |
| Stock sells — fee+tax | +0.0074B |
| **Net stock realized P&L** | **-21.4036B** |
| ETF buys — share cost | +70.1473B |
| ETF buys — friction | +0.1052B |
| ETF sells — gross | +41.7154B |
| ETF sells — friction | +0.0626B |
| **Net ETF cash flow** | **-28.5998B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VHM (BAL) | +2.544B | +2.617B | +0.073B | +3.01% |
| VIC (BAL) | +2.969B | +3.159B | +0.190B | +6.54% |
| TVN (BAL) | +1.310B | +1.319B | +0.009B | +0.86% |
| PVD (BAL) | +2.720B | +2.721B | +0.000B | +0.15% |
| VCG (BAL) | +2.988B | +3.012B | +0.024B | +0.95% |
| TPB (BAL) | +2.728B | +2.707B | -0.020B | -0.60% |
| VHM (VN30) | +2.544B | +2.617B | +0.073B | +3.01% |
| PVD (VN30) | +2.725B | +2.725B | +0.000B | +0.15% |
| E1VFVN30 (BAL) | +0.330B | +0.333B | +0.002B | +0.70% |
| E1VFVN30 (BAL) | +2.077B | +2.100B | +0.023B | +1.12% |
| E1VFVN30 (BAL) | +0.630B | +0.639B | +0.009B | +1.44% |
| E1VFVN30 (BAL) | +2.199B | +2.266B | +0.067B | +3.03% |
| E1VFVN30 (BAL) | +0.389B | +0.401B | +0.012B | +3.03% |
| E1VFVN30 (BAL) | +2.256B | +2.298B | +0.043B | +1.90% |
| E1VFVN30 (BAL) | +0.359B | +0.360B | +0.002B | +0.42% |
| E1VFVN30 (BAL) | +2.651B | +2.645B | -0.006B | -0.22% |
| E1VFVN30 (VN30) | +19.998B | +21.869B | +1.871B | +9.36% |
| E1VFVN30 (VN30) | +0.134B | +0.134B | +0.000B | +0.36% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -21.404B |
| + ETF net cash flow + MTM | +4.446B |
| + Stock unrealized MTM | +20.877B (cost 20.529B → realized would be +0.348B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +24.3571B |
| + Stock sells (sell_amount - fee in) | +2.9535B |
| - ETF buys (buy_amount + fee out) | +70.2526B |
| + ETF sells (sell_amount - fee in) | +41.6528B |
| = Expected end cash (from transactions only) | -0.0034B |
| Actual end cash (from logs) | -0.0040B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0006B** |
| Actual end ETF balance (still in cash_etf) | +33.0462B |
| Open stock positions mark value | +20.8770B |
| = **Final NAV (cash + ETF + open stocks)** | **+54.5963B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.5094B |
| Stock buys — fee | +0.0188B |
| Stock sells — gross | +2.9609B |
| Stock sells — fee+tax | +0.0074B |
| **Net stock realized P&L** | **-9.5746B** |
| ETF buys — share cost | +67.5636B |
| ETF buys — friction | +0.1013B |
| ETF sells — gross | +27.2803B |
| ETF sells — friction | +0.0409B |
| **Net ETF cash flow** | **-40.4255B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VHM (BAL) | +2.544B | +2.723B | +0.179B | +7.19% |
| VIC (BAL) | +2.969B | +3.117B | +0.148B | +5.14% |
| TVN (BAL) | +1.310B | +1.319B | +0.009B | +0.86% |
| VHM (VN30) | +2.544B | +2.723B | +0.179B | +7.19% |
| E1VFVN30 (BAL) | +2.386B | +2.594B | +0.208B | +8.72% |
| E1VFVN30 (BAL) | +2.121B | +2.117B | -0.005B | -0.22% |
| E1VFVN30 (BAL) | +0.514B | +0.502B | -0.012B | -2.43% |
| E1VFVN30 (BAL) | +2.174B | +2.141B | -0.033B | -1.54% |
| E1VFVN30 (BAL) | +0.537B | +0.531B | -0.006B | -1.05% |
| E1VFVN30 (BAL) | +2.482B | +2.475B | -0.007B | -0.28% |
| E1VFVN30 (BAL) | +1.157B | +1.149B | -0.008B | -0.69% |
| E1VFVN30 (BAL) | +0.507B | +0.507B | +0.001B | +0.11% |
| E1VFVN30 (BAL) | +2.086B | +2.098B | +0.011B | +0.53% |
| E1VFVN30 (BAL) | +0.630B | +0.635B | +0.005B | +0.85% |
| E1VFVN30 (BAL) | +2.208B | +2.262B | +0.054B | +2.43% |
| E1VFVN30 (BAL) | +0.389B | +0.399B | +0.009B | +2.43% |
| E1VFVN30 (BAL) | +2.265B | +2.294B | +0.029B | +1.30% |
| E1VFVN30 (BAL) | +0.359B | +0.358B | -0.001B | -0.17% |
| E1VFVN30 (VN30) | +22.503B | +24.465B | +1.962B | +8.72% |
| E1VFVN30 (VN30) | +0.134B | +0.134B | -0.000B | -0.22% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -9.575B |
| + ETF net cash flow + MTM | +4.235B |
| + Stock unrealized MTM | +9.883B (cost 9.368B → realized would be +0.515B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.5281B |
| + Stock sells (sell_amount - fee in) | +2.9535B |
| - ETF buys (buy_amount + fee out) | +67.6649B |
| + ETF sells (sell_amount - fee in) | +27.2394B |
| = Expected end cash (from transactions only) | -0.0001B |
| Actual end cash (from logs) | -0.0007B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0006B** |
| Actual end ETF balance (still in cash_etf) | +44.6604B |
| Open stock positions mark value | +9.8829B |
| = **Final NAV (cash + ETF + open stocks)** | **+54.5425B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +24.9730B |
| Stock buys — fee | +0.0375B |
| Stock sells — gross | +12.1922B |
| Stock sells — fee+tax | +0.0305B |
| **Net stock realized P&L** | **-12.8487B** |
| ETF buys — share cost | +78.6983B |
| ETF buys — friction | +0.1180B |
| ETF sells — gross | +41.7154B |
| ETF sells — friction | +0.0626B |
| **Net ETF cash flow** | **-37.1635B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TVN (BAL) | +1.310B | +1.251B | -0.058B | -4.31% |
| PVD (BAL) | +2.720B | +2.621B | -0.100B | -3.52% |
| VCG (BAL) | +2.988B | +2.869B | -0.118B | -3.82% |
| TPB (BAL) | +2.728B | +2.658B | -0.070B | -2.41% |
| PVD (VN30) | +2.725B | +2.625B | -0.100B | -3.52% |
| E1VFVN30 (BAL) | +0.330B | +0.330B | +0.000B | +0.00% |
| E1VFVN30 (BAL) | +2.077B | +2.085B | +0.009B | +0.42% |
| E1VFVN30 (BAL) | +0.630B | +0.635B | +0.005B | +0.73% |
| E1VFVN30 (BAL) | +2.199B | +2.250B | +0.051B | +2.32% |
| E1VFVN30 (BAL) | +0.389B | +0.398B | +0.009B | +2.32% |
| E1VFVN30 (BAL) | +2.256B | +2.282B | +0.027B | +1.19% |
| E1VFVN30 (BAL) | +0.359B | +0.358B | -0.001B | -0.28% |
| E1VFVN30 (BAL) | +2.651B | +2.627B | -0.024B | -0.91% |
| E1VFVN30 (BAL) | +5.796B | +5.796B | +0.000B | +0.00% |
| E1VFVN30 (VN30) | +19.998B | +21.718B | +1.719B | +8.60% |
| E1VFVN30 (VN30) | +0.134B | +0.133B | -0.000B | -0.33% |
| E1VFVN30 (VN30) | +2.755B | +2.755B | +0.000B | +0.00% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.849B |
| + ETF net cash flow + MTM | +4.204B |
| + Stock unrealized MTM | +12.025B (cost 12.471B → realized would be -0.446B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +25.0105B |
| + Stock sells (sell_amount - fee in) | +12.1617B |
| - ETF buys (buy_amount + fee out) | +78.8163B |
| + ETF sells (sell_amount - fee in) | +41.6528B |
| = Expected end cash (from transactions only) | -0.0122B |
| Actual end cash (from logs) | -0.0128B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0006B** |
| Actual end ETF balance (still in cash_etf) | +41.3677B |
| Open stock positions mark value | +12.0250B |
| = **Final NAV (cash + ETF + open stocks)** | **+54.0685B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +24.9730B |
| Stock buys — fee | +0.0375B |
| Stock sells — gross | +12.1922B |
| Stock sells — fee+tax | +0.0305B |
| **Net stock realized P&L** | **-12.8487B** |
| ETF buys — share cost | +78.6983B |
| ETF buys — friction | +0.1180B |
| ETF sells — gross | +41.7154B |
| ETF sells — friction | +0.0626B |
| **Net ETF cash flow** | **-37.1635B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TVN (BAL) | +1.310B | +1.251B | -0.058B | -4.31% |
| PVD (BAL) | +2.720B | +2.621B | -0.100B | -3.52% |
| VCG (BAL) | +2.988B | +2.869B | -0.118B | -3.82% |
| TPB (BAL) | +2.728B | +2.658B | -0.070B | -2.41% |
| PVD (VN30) | +2.725B | +2.625B | -0.100B | -3.52% |
| E1VFVN30 (BAL) | +0.330B | +0.330B | +0.000B | +0.00% |
| E1VFVN30 (BAL) | +2.077B | +2.085B | +0.009B | +0.42% |
| E1VFVN30 (BAL) | +0.630B | +0.635B | +0.005B | +0.73% |
| E1VFVN30 (BAL) | +2.199B | +2.250B | +0.051B | +2.32% |
| E1VFVN30 (BAL) | +0.389B | +0.398B | +0.009B | +2.32% |
| E1VFVN30 (BAL) | +2.256B | +2.282B | +0.027B | +1.19% |
| E1VFVN30 (BAL) | +0.359B | +0.358B | -0.001B | -0.28% |
| E1VFVN30 (BAL) | +2.651B | +2.627B | -0.024B | -0.91% |
| E1VFVN30 (BAL) | +5.796B | +5.796B | +0.000B | +0.00% |
| E1VFVN30 (VN30) | +19.998B | +21.718B | +1.719B | +8.60% |
| E1VFVN30 (VN30) | +0.134B | +0.133B | -0.000B | -0.33% |
| E1VFVN30 (VN30) | +2.755B | +2.755B | +0.000B | +0.00% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.849B |
| + ETF net cash flow + MTM | +4.204B |
| + Stock unrealized MTM | +12.025B (cost 12.471B → realized would be -0.446B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +25.0105B |
| + Stock sells (sell_amount - fee in) | +12.1617B |
| - ETF buys (buy_amount + fee out) | +78.8163B |
| + ETF sells (sell_amount - fee in) | +41.6528B |
| = Expected end cash (from transactions only) | -0.0122B |
| Actual end cash (from logs) | -0.0128B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0006B** |
| Actual end ETF balance (still in cash_etf) | +41.3677B |
| Open stock positions mark value | +12.0250B |
| = **Final NAV (cash + ETF + open stocks)** | **+54.0685B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +24.9730B |
| Stock buys — fee | +0.0375B |
| Stock sells — gross | +12.8809B |
| Stock sells — fee+tax | +0.0322B |
| **Net stock realized P&L** | **-12.1618B** |
| ETF buys — share cost | +79.3765B |
| ETF buys — friction | +0.1191B |
| ETF sells — gross | +41.7154B |
| ETF sells — friction | +0.0626B |
| **Net ETF cash flow** | **-37.8427B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TVN (BAL) | +1.310B | +1.251B | -0.058B | -4.31% |
| PVD (BAL) | +2.720B | +2.621B | -0.100B | -3.52% |
| VCG (BAL) | +2.988B | +2.912B | -0.076B | -2.39% |
| TPB (BAL) | +2.728B | +2.658B | -0.070B | -2.41% |
| PVD (VN30) | +2.725B | +2.625B | -0.100B | -3.52% |
| E1VFVN30 (BAL) | +0.330B | +0.331B | +0.000B | +0.06% |
| E1VFVN30 (BAL) | +2.077B | +2.087B | +0.010B | +0.48% |
| E1VFVN30 (BAL) | +0.630B | +0.635B | +0.005B | +0.79% |
| E1VFVN30 (BAL) | +2.199B | +2.251B | +0.052B | +2.38% |
| E1VFVN30 (BAL) | +0.389B | +0.399B | +0.009B | +2.38% |
| E1VFVN30 (BAL) | +2.256B | +2.284B | +0.028B | +1.25% |
| E1VFVN30 (BAL) | +0.359B | +0.358B | -0.001B | -0.22% |
| E1VFVN30 (BAL) | +2.651B | +2.628B | -0.023B | -0.86% |
| E1VFVN30 (BAL) | +5.796B | +5.799B | +0.003B | +0.06% |
| E1VFVN30 (BAL) | +0.678B | +0.678B | +0.000B | +0.00% |
| E1VFVN30 (VN30) | +19.998B | +21.730B | +1.731B | +8.66% |
| E1VFVN30 (VN30) | +0.134B | +0.134B | -0.000B | -0.28% |
| E1VFVN30 (VN30) | +2.755B | +2.756B | +0.002B | +0.06% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.162B |
| + ETF net cash flow + MTM | +4.226B |
| + Stock unrealized MTM | +12.068B (cost 12.471B → realized would be -0.403B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +25.0105B |
| + Stock sells (sell_amount - fee in) | +12.8487B |
| - ETF buys (buy_amount + fee out) | +79.4955B |
| + ETF sells (sell_amount - fee in) | +41.6528B |
| = Expected end cash (from transactions only) | -0.0045B |
| Actual end cash (from logs) | -0.0052B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0006B** |
| Actual end ETF balance (still in cash_etf) | +42.0690B |
| Open stock positions mark value | +12.0677B |
| = **Final NAV (cash + ETF + open stocks)** | **+54.1316B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +24.9730B |
| Stock buys — fee | +0.0375B |
| Stock sells — gross | +12.8809B |
| Stock sells — fee+tax | +0.0322B |
| **Net stock realized P&L** | **-12.1618B** |
| ETF buys — share cost | +79.3765B |
| ETF buys — friction | +0.1191B |
| ETF sells — gross | +41.7154B |
| ETF sells — friction | +0.0626B |
| **Net ETF cash flow** | **-37.8427B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TVN (BAL) | +1.310B | +1.251B | -0.058B | -4.31% |
| PVD (BAL) | +2.720B | +2.621B | -0.100B | -3.52% |
| VCG (BAL) | +2.988B | +2.940B | -0.047B | -1.43% |
| TPB (BAL) | +2.728B | +2.675B | -0.053B | -1.81% |
| PVD (VN30) | +2.725B | +2.625B | -0.100B | -3.52% |
| E1VFVN30 (BAL) | +0.330B | +0.331B | +0.000B | +0.14% |
| E1VFVN30 (BAL) | +2.077B | +2.088B | +0.012B | +0.56% |
| E1VFVN30 (BAL) | +0.630B | +0.636B | +0.006B | +0.87% |
| E1VFVN30 (BAL) | +2.199B | +2.253B | +0.054B | +2.46% |
| E1VFVN30 (BAL) | +0.389B | +0.399B | +0.010B | +2.46% |
| E1VFVN30 (BAL) | +2.256B | +2.286B | +0.030B | +1.33% |
| E1VFVN30 (BAL) | +0.359B | +0.358B | -0.001B | -0.14% |
| E1VFVN30 (BAL) | +2.651B | +2.630B | -0.021B | -0.78% |
| E1VFVN30 (BAL) | +5.796B | +5.804B | +0.008B | +0.14% |
| E1VFVN30 (BAL) | +0.678B | +0.679B | +0.001B | +0.08% |
| E1VFVN30 (VN30) | +19.998B | +21.748B | +1.750B | +8.75% |
| E1VFVN30 (VN30) | +0.134B | +0.134B | -0.000B | -0.20% |
| E1VFVN30 (VN30) | +2.755B | +2.759B | +0.004B | +0.14% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.162B |
| + ETF net cash flow + MTM | +4.262B |
| + Stock unrealized MTM | +12.113B (cost 12.471B → realized would be -0.358B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +25.0105B |
| + Stock sells (sell_amount - fee in) | +12.8487B |
| - ETF buys (buy_amount + fee out) | +79.4955B |
| + ETF sells (sell_amount - fee in) | +41.6528B |
| = Expected end cash (from transactions only) | -0.0045B |
| Actual end cash (from logs) | -0.0052B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0006B** |
| Actual end ETF balance (still in cash_etf) | +42.1043B |
| Open stock positions mark value | +12.1126B |
| = **Final NAV (cash + ETF + open stocks)** | **+54.2118B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +24.9730B |
| Stock buys — fee | +0.0375B |
| Stock sells — gross | +12.8809B |
| Stock sells — fee+tax | +0.0322B |
| **Net stock realized P&L** | **-12.1618B** |
| ETF buys — share cost | +79.3765B |
| ETF buys — friction | +0.1191B |
| ETF sells — gross | +41.7154B |
| ETF sells — friction | +0.0626B |
| **Net ETF cash flow** | **-37.8427B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TVN (BAL) | +1.310B | +1.251B | -0.058B | -4.31% |
| PVD (BAL) | +2.720B | +2.621B | -0.100B | -3.52% |
| VCG (BAL) | +2.988B | +2.955B | -0.033B | -0.95% |
| TPB (BAL) | +2.728B | +2.658B | -0.070B | -2.41% |
| PVD (VN30) | +2.725B | +2.625B | -0.100B | -3.52% |
| E1VFVN30 (BAL) | +0.330B | +0.330B | -0.000B | -0.03% |
| E1VFVN30 (BAL) | +2.077B | +2.085B | +0.008B | +0.39% |
| E1VFVN30 (BAL) | +0.630B | +0.634B | +0.004B | +0.70% |
| E1VFVN30 (BAL) | +2.199B | +2.249B | +0.050B | +2.29% |
| E1VFVN30 (BAL) | +0.389B | +0.398B | +0.009B | +2.29% |
| E1VFVN30 (BAL) | +2.256B | +2.282B | +0.026B | +1.16% |
| E1VFVN30 (BAL) | +0.359B | +0.358B | -0.001B | -0.31% |
| E1VFVN30 (BAL) | +2.651B | +2.626B | -0.025B | -0.94% |
| E1VFVN30 (BAL) | +5.796B | +5.795B | -0.002B | -0.03% |
| E1VFVN30 (BAL) | +0.678B | +0.678B | -0.001B | -0.08% |
| E1VFVN30 (VN30) | +19.998B | +21.712B | +1.713B | +8.57% |
| E1VFVN30 (VN30) | +0.134B | +0.133B | -0.000B | -0.36% |
| E1VFVN30 (VN30) | +2.755B | +2.754B | -0.001B | -0.03% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -12.162B |
| + ETF net cash flow + MTM | +4.191B |
| + Stock unrealized MTM | +12.110B (cost 12.471B → realized would be -0.360B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +25.0105B |
| + Stock sells (sell_amount - fee in) | +12.8487B |
| - ETF buys (buy_amount + fee out) | +79.4955B |
| + ETF sells (sell_amount - fee in) | +41.6528B |
| = Expected end cash (from transactions only) | -0.0045B |
| Actual end cash (from logs) | -0.0052B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0006B** |
| Actual end ETF balance (still in cash_etf) | +42.0337B |
| Open stock positions mark value | +12.1105B |
| = **Final NAV (cash + ETF + open stocks)** | **+54.1390B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +27.6393B |
| Stock buys — fee | +0.0415B |
| Stock sells — gross | +12.8809B |
| Stock sells — fee+tax | +0.0322B |
| **Net stock realized P&L** | **-14.8321B** |
| ETF buys — share cost | +79.3765B |
| ETF buys — friction | +0.1191B |
| ETF sells — gross | +44.3907B |
| ETF sells — friction | +0.0666B |
| **Net ETF cash flow** | **-35.1714B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TVN (BAL) | +1.310B | +1.274B | -0.036B | -2.59% |
| PVD (BAL) | +2.720B | +2.621B | -0.100B | -3.52% |
| VCG (BAL) | +2.988B | +2.891B | -0.097B | -3.10% |
| TPB (BAL) | +2.728B | +2.617B | -0.111B | -3.92% |
| MBS (BAL) | +2.670B | +2.666B | -0.004B | +0.00% |
| PVD (VN30) | +2.725B | +2.625B | -0.100B | -3.52% |
| E1VFVN30 (BAL) | +0.359B | +0.360B | +0.001B | +0.23% |
| E1VFVN30 (BAL) | +2.199B | +2.239B | +0.040B | +1.80% |
| E1VFVN30 (BAL) | +0.389B | +0.396B | +0.007B | +1.80% |
| E1VFVN30 (BAL) | +2.256B | +2.271B | +0.015B | +0.68% |
| E1VFVN30 (BAL) | +0.359B | +0.356B | -0.003B | -0.78% |
| E1VFVN30 (BAL) | +2.651B | +2.614B | -0.037B | -1.41% |
| E1VFVN30 (BAL) | +5.796B | +5.767B | -0.029B | -0.50% |
| E1VFVN30 (BAL) | +0.678B | +0.674B | -0.004B | -0.56% |
| E1VFVN30 (VN30) | +19.998B | +21.608B | +1.610B | +8.05% |
| E1VFVN30 (VN30) | +0.134B | +0.133B | -0.001B | -0.84% |
| E1VFVN30 (VN30) | +2.755B | +2.741B | -0.014B | -0.50% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -14.832B |
| + ETF net cash flow + MTM | +3.987B |
| + Stock unrealized MTM | +14.694B (cost 15.141B → realized would be -0.447B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +27.6808B |
| + Stock sells (sell_amount - fee in) | +12.8487B |
| - ETF buys (buy_amount + fee out) | +79.4955B |
| + ETF sells (sell_amount - fee in) | +44.3241B |
| = Expected end cash (from transactions only) | -0.0035B |
| Actual end cash (from logs) | -0.0041B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0006B** |
| Actual end ETF balance (still in cash_etf) | +39.1585B |
| Open stock positions mark value | +14.6942B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.8485B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +25.1732B |
| Stock buys — fee | +0.0378B |
| Stock sells — gross | +6.9165B |
| Stock sells — fee+tax | +0.0173B |
| **Net stock realized P&L** | **-18.3117B** |
| ETF buys — share cost | +73.5778B |
| ETF buys — friction | +0.1104B |
| ETF sells — gross | +42.0640B |
| ETF sells — friction | +0.0631B |
| **Net ETF cash flow** | **-31.6872B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TVN (BAL) | +1.310B | +1.195B | -0.115B | -8.62% |
| NAB (BAL) | +2.705B | +2.660B | -0.045B | -1.52% |
| PVD (BAL) | +2.978B | +2.823B | -0.154B | -5.05% |
| VCG (BAL) | +3.270B | +3.086B | -0.184B | -5.49% |
| TPB (BAL) | +2.720B | +2.544B | -0.176B | -6.33% |
| MBS (BAL) | +2.659B | +2.488B | -0.171B | -6.31% |
| PVD (VN30) | +2.544B | +2.412B | -0.132B | -5.05% |
| E1VFVN30 (BAL) | +0.098B | +0.097B | -0.001B | -1.41% |
| E1VFVN30 (BAL) | +2.204B | +2.207B | +0.003B | +0.14% |
| E1VFVN30 (BAL) | +0.389B | +0.390B | +0.001B | +0.14% |
| E1VFVN30 (BAL) | +2.266B | +2.244B | -0.022B | -0.96% |
| E1VFVN30 (BAL) | +0.359B | +0.350B | -0.009B | -2.40% |
| E1VFVN30 (BAL) | +2.642B | +2.562B | -0.080B | -3.02% |
| E1VFVN30 (BAL) | +2.602B | +2.546B | -0.055B | -2.13% |
| E1VFVN30 (BAL) | +0.683B | +0.668B | -0.015B | -2.18% |
| E1VFVN30 (VN30) | +22.504B | +23.919B | +1.415B | +6.29% |
| E1VFVN30 (VN30) | +0.134B | +0.131B | -0.003B | -2.45% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -18.312B |
| + ETF net cash flow + MTM | +3.426B |
| + Stock unrealized MTM | +17.207B (cost 18.185B → realized would be -0.978B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +25.2110B |
| + Stock sells (sell_amount - fee in) | +6.8992B |
| - ETF buys (buy_amount + fee out) | +73.6881B |
| + ETF sells (sell_amount - fee in) | +42.0009B |
| = Expected end cash (from transactions only) | +0.0010B |
| Actual end cash (from logs) | -0.0002B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0012B** |
| Actual end ETF balance (still in cash_etf) | +35.1137B |
| Open stock positions mark value | +17.2074B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.3209B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +7.0039B |
| Stock buys — fee | +0.0105B |
| Stock sells — gross | +5.6025B |
| Stock sells — fee+tax | +0.0140B |
| **Net stock realized P&L** | **-1.4259B** |
| ETF buys — share cost | +70.1517B |
| ETF buys — friction | +0.1052B |
| ETF sells — gross | +21.6742B |
| ETF sells — friction | +0.0325B |
| **Net ETF cash flow** | **-48.6152B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TVN (BAL) | +1.310B | +1.161B | -0.149B | -11.21% |
| E1VFVN30 (BAL) | +5.034B | +5.342B | +0.307B | +6.11% |
| E1VFVN30 (BAL) | +0.134B | +0.130B | -0.004B | -2.62% |
| E1VFVN30 (BAL) | +2.129B | +2.074B | -0.056B | -2.62% |
| E1VFVN30 (BAL) | +0.514B | +0.490B | -0.025B | -4.77% |
| E1VFVN30 (BAL) | +2.166B | +2.082B | -0.085B | -3.91% |
| E1VFVN30 (BAL) | +0.537B | +0.518B | -0.018B | -3.43% |
| E1VFVN30 (BAL) | +2.460B | +2.394B | -0.066B | -2.67% |
| E1VFVN30 (BAL) | +1.146B | +1.110B | -0.035B | -3.08% |
| E1VFVN30 (BAL) | +0.507B | +0.495B | -0.012B | -2.29% |
| E1VFVN30 (BAL) | +2.076B | +2.037B | -0.039B | -1.88% |
| E1VFVN30 (BAL) | +0.630B | +0.620B | -0.010B | -1.58% |
| E1VFVN30 (BAL) | +2.204B | +2.203B | -0.001B | -0.03% |
| E1VFVN30 (BAL) | +0.389B | +0.389B | -0.000B | -0.03% |
| E1VFVN30 (BAL) | +2.266B | +2.240B | -0.026B | -1.13% |
| E1VFVN30 (BAL) | +0.359B | +0.350B | -0.009B | -2.57% |
| E1VFVN30 (BAL) | +2.634B | +2.574B | -0.060B | -2.29% |
| E1VFVN30 (VN30) | +25.000B | +26.526B | +1.526B | +6.11% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -1.426B |
| + ETF net cash flow + MTM | +2.960B |
| + Stock unrealized MTM | +1.161B (cost 1.310B → realized would be -0.149B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +7.0144B |
| + Stock sells (sell_amount - fee in) | +5.5885B |
| - ETF buys (buy_amount + fee out) | +70.2569B |
| + ETF sells (sell_amount - fee in) | +21.6417B |
| = Expected end cash (from transactions only) | -0.0411B |
| Actual end cash (from logs) | -0.0425B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0014B** |
| Actual end ETF balance (still in cash_etf) | +51.5754B |
| Open stock positions mark value | +1.1611B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.6939B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +7.0039B |
| Stock buys — fee | +0.0105B |
| Stock sells — gross | +5.6025B |
| Stock sells — fee+tax | +0.0140B |
| **Net stock realized P&L** | **-1.4259B** |
| ETF buys — share cost | +70.1517B |
| ETF buys — friction | +0.1052B |
| ETF sells — gross | +21.6742B |
| ETF sells — friction | +0.0325B |
| **Net ETF cash flow** | **-48.6152B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TVN (BAL) | +1.310B | +1.172B | -0.137B | -10.34% |
| E1VFVN30 (BAL) | +5.034B | +5.304B | +0.269B | +5.35% |
| E1VFVN30 (BAL) | +0.134B | +0.129B | -0.004B | -3.32% |
| E1VFVN30 (BAL) | +2.129B | +2.059B | -0.071B | -3.32% |
| E1VFVN30 (BAL) | +0.514B | +0.486B | -0.028B | -5.45% |
| E1VFVN30 (BAL) | +2.166B | +2.067B | -0.100B | -4.59% |
| E1VFVN30 (BAL) | +0.537B | +0.515B | -0.022B | -4.12% |
| E1VFVN30 (BAL) | +2.460B | +2.377B | -0.083B | -3.37% |
| E1VFVN30 (BAL) | +1.146B | +1.102B | -0.043B | -3.77% |
| E1VFVN30 (BAL) | +0.507B | +0.491B | -0.015B | -2.99% |
| E1VFVN30 (BAL) | +2.076B | +2.023B | -0.054B | -2.58% |
| E1VFVN30 (BAL) | +0.630B | +0.616B | -0.014B | -2.28% |
| E1VFVN30 (BAL) | +2.204B | +2.188B | -0.016B | -0.74% |
| E1VFVN30 (BAL) | +0.389B | +0.386B | -0.003B | -0.74% |
| E1VFVN30 (BAL) | +2.266B | +2.224B | -0.042B | -1.84% |
| E1VFVN30 (BAL) | +0.359B | +0.347B | -0.012B | -3.26% |
| E1VFVN30 (BAL) | +2.634B | +2.556B | -0.079B | -2.99% |
| E1VFVN30 (VN30) | +25.000B | +26.337B | +1.337B | +5.35% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -1.426B |
| + ETF net cash flow + MTM | +2.591B |
| + Stock unrealized MTM | +1.172B (cost 1.310B → realized would be -0.137B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +7.0144B |
| + Stock sells (sell_amount - fee in) | +5.5885B |
| - ETF buys (buy_amount + fee out) | +70.2569B |
| + ETF sells (sell_amount - fee in) | +21.6417B |
| = Expected end cash (from transactions only) | -0.0411B |
| Actual end cash (from logs) | -0.0425B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0014B** |
| Actual end ETF balance (still in cash_etf) | +51.2062B |
| Open stock positions mark value | +1.1723B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.3360B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +7.0039B |
| Stock buys — fee | +0.0105B |
| Stock sells — gross | +5.6025B |
| Stock sells — fee+tax | +0.0140B |
| **Net stock realized P&L** | **-1.4259B** |
| ETF buys — share cost | +70.1517B |
| ETF buys — friction | +0.1052B |
| ETF sells — gross | +21.6742B |
| ETF sells — friction | +0.0325B |
| **Net ETF cash flow** | **-48.6152B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TVN (BAL) | +1.310B | +1.184B | -0.126B | -9.48% |
| E1VFVN30 (BAL) | +5.034B | +5.330B | +0.295B | +5.86% |
| E1VFVN30 (BAL) | +0.134B | +0.130B | -0.004B | -2.84% |
| E1VFVN30 (BAL) | +2.129B | +2.069B | -0.061B | -2.84% |
| E1VFVN30 (BAL) | +0.514B | +0.489B | -0.026B | -4.99% |
| E1VFVN30 (BAL) | +2.166B | +2.077B | -0.089B | -4.13% |
| E1VFVN30 (BAL) | +0.537B | +0.517B | -0.020B | -3.65% |
| E1VFVN30 (BAL) | +2.460B | +2.389B | -0.071B | -2.90% |
| E1VFVN30 (BAL) | +1.146B | +1.108B | -0.038B | -3.30% |
| E1VFVN30 (BAL) | +0.507B | +0.494B | -0.013B | -2.52% |
| E1VFVN30 (BAL) | +2.076B | +2.033B | -0.044B | -2.11% |
| E1VFVN30 (BAL) | +0.630B | +0.619B | -0.011B | -1.80% |
| E1VFVN30 (BAL) | +2.204B | +2.198B | -0.006B | -0.26% |
| E1VFVN30 (BAL) | +0.389B | +0.388B | -0.001B | -0.26% |
| E1VFVN30 (BAL) | +2.266B | +2.235B | -0.031B | -1.36% |
| E1VFVN30 (BAL) | +0.359B | +0.349B | -0.010B | -2.79% |
| E1VFVN30 (BAL) | +2.634B | +2.568B | -0.066B | -2.52% |
| E1VFVN30 (VN30) | +25.000B | +26.466B | +1.466B | +5.86% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -1.426B |
| + ETF net cash flow + MTM | +2.842B |
| + Stock unrealized MTM | +1.184B (cost 1.310B → realized would be -0.126B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +7.0144B |
| + Stock sells (sell_amount - fee in) | +5.5885B |
| - ETF buys (buy_amount + fee out) | +70.2569B |
| + ETF sells (sell_amount - fee in) | +21.6417B |
| = Expected end cash (from transactions only) | -0.0411B |
| Actual end cash (from logs) | -0.0426B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0014B** |
| Actual end ETF balance (still in cash_etf) | +51.4573B |
| Open stock positions mark value | +1.1836B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.5983B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +7.0039B |
| Stock buys — fee | +0.0105B |
| Stock sells — gross | +5.6025B |
| Stock sells — fee+tax | +0.0140B |
| **Net stock realized P&L** | **-1.4259B** |
| ETF buys — share cost | +70.1517B |
| ETF buys — friction | +0.1052B |
| ETF sells — gross | +21.6742B |
| ETF sells — friction | +0.0325B |
| **Net ETF cash flow** | **-48.6152B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TVN (BAL) | +1.310B | +1.139B | -0.171B | -12.93% |
| E1VFVN30 (BAL) | +5.034B | +5.302B | +0.268B | +5.32% |
| E1VFVN30 (BAL) | +0.134B | +0.129B | -0.004B | -3.35% |
| E1VFVN30 (BAL) | +2.129B | +2.058B | -0.071B | -3.35% |
| E1VFVN30 (BAL) | +0.514B | +0.486B | -0.028B | -5.48% |
| E1VFVN30 (BAL) | +2.166B | +2.066B | -0.100B | -4.62% |
| E1VFVN30 (BAL) | +0.537B | +0.514B | -0.022B | -4.15% |
| E1VFVN30 (BAL) | +2.460B | +2.377B | -0.084B | -3.40% |
| E1VFVN30 (BAL) | +1.146B | +1.102B | -0.044B | -3.80% |
| E1VFVN30 (BAL) | +0.507B | +0.491B | -0.015B | -3.02% |
| E1VFVN30 (BAL) | +2.076B | +2.022B | -0.054B | -2.61% |
| E1VFVN30 (BAL) | +0.630B | +0.615B | -0.015B | -2.31% |
| E1VFVN30 (BAL) | +2.204B | +2.187B | -0.017B | -0.77% |
| E1VFVN30 (BAL) | +0.389B | +0.386B | -0.003B | -0.77% |
| E1VFVN30 (BAL) | +2.266B | +2.223B | -0.042B | -1.87% |
| E1VFVN30 (BAL) | +0.359B | +0.347B | -0.012B | -3.29% |
| E1VFVN30 (BAL) | +2.634B | +2.555B | -0.080B | -3.02% |
| E1VFVN30 (VN30) | +25.000B | +26.329B | +1.329B | +5.32% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -1.426B |
| + ETF net cash flow + MTM | +2.576B |
| + Stock unrealized MTM | +1.139B (cost 1.310B → realized would be -0.171B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +7.0144B |
| + Stock sells (sell_amount - fee in) | +5.5885B |
| - ETF buys (buy_amount + fee out) | +70.2569B |
| + ETF sells (sell_amount - fee in) | +21.6417B |
| = Expected end cash (from transactions only) | -0.0411B |
| Actual end cash (from logs) | -0.0426B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0014B** |
| Actual end ETF balance (still in cash_etf) | +51.1915B |
| Open stock positions mark value | +1.1385B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.2874B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +7.0039B |
| Stock buys — fee | +0.0105B |
| Stock sells — gross | +5.6025B |
| Stock sells — fee+tax | +0.0140B |
| **Net stock realized P&L** | **-1.4259B** |
| ETF buys — share cost | +70.1517B |
| ETF buys — friction | +0.1052B |
| ETF sells — gross | +21.6742B |
| ETF sells — friction | +0.0325B |
| **Net ETF cash flow** | **-48.6152B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TVN (BAL) | +1.310B | +1.048B | -0.261B | -19.83% |
| E1VFVN30 (BAL) | +5.034B | +5.215B | +0.180B | +3.58% |
| E1VFVN30 (BAL) | +0.134B | +0.127B | -0.007B | -4.93% |
| E1VFVN30 (BAL) | +2.129B | +2.024B | -0.105B | -4.93% |
| E1VFVN30 (BAL) | +0.514B | +0.478B | -0.036B | -7.03% |
| E1VFVN30 (BAL) | +2.166B | +2.032B | -0.134B | -6.19% |
| E1VFVN30 (BAL) | +0.537B | +0.506B | -0.031B | -5.72% |
| E1VFVN30 (BAL) | +2.460B | +2.338B | -0.123B | -4.99% |
| E1VFVN30 (BAL) | +1.146B | +1.084B | -0.062B | -5.38% |
| E1VFVN30 (BAL) | +0.507B | +0.483B | -0.023B | -4.62% |
| E1VFVN30 (BAL) | +2.076B | +1.989B | -0.087B | -4.21% |
| E1VFVN30 (BAL) | +0.630B | +0.605B | -0.025B | -3.92% |
| E1VFVN30 (BAL) | +2.204B | +2.151B | -0.053B | -2.40% |
| E1VFVN30 (BAL) | +0.389B | +0.380B | -0.009B | -2.40% |
| E1VFVN30 (BAL) | +2.266B | +2.187B | -0.079B | -3.48% |
| E1VFVN30 (BAL) | +0.359B | +0.341B | -0.018B | -4.88% |
| E1VFVN30 (BAL) | +2.634B | +2.513B | -0.122B | -4.62% |
| E1VFVN30 (VN30) | +25.000B | +25.896B | +0.896B | +3.58% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -1.426B |
| + ETF net cash flow + MTM | +1.735B |
| + Stock unrealized MTM | +1.048B (cost 1.310B → realized would be -0.261B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +7.0144B |
| + Stock sells (sell_amount - fee in) | +5.5885B |
| - ETF buys (buy_amount + fee out) | +70.2569B |
| + ETF sells (sell_amount - fee in) | +21.6417B |
| = Expected end cash (from transactions only) | -0.0411B |
| Actual end cash (from logs) | -0.0426B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0015B** |
| Actual end ETF balance (still in cash_etf) | +50.3499B |
| Open stock positions mark value | +1.0484B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.3556B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +7.0039B |
| Stock buys — fee | +0.0105B |
| Stock sells — gross | +5.6025B |
| Stock sells — fee+tax | +0.0140B |
| **Net stock realized P&L** | **-1.4259B** |
| ETF buys — share cost | +70.1517B |
| ETF buys — friction | +0.1052B |
| ETF sells — gross | +21.6742B |
| ETF sells — friction | +0.0325B |
| **Net ETF cash flow** | **-48.6152B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TVN (BAL) | +1.310B | +1.071B | -0.239B | -18.10% |
| E1VFVN30 (BAL) | +5.034B | +5.200B | +0.165B | +3.28% |
| E1VFVN30 (BAL) | +0.134B | +0.127B | -0.007B | -5.21% |
| E1VFVN30 (BAL) | +2.129B | +2.018B | -0.111B | -5.21% |
| E1VFVN30 (BAL) | +0.514B | +0.477B | -0.038B | -7.31% |
| E1VFVN30 (BAL) | +2.166B | +2.026B | -0.140B | -6.46% |
| E1VFVN30 (BAL) | +0.537B | +0.504B | -0.032B | -6.00% |
| E1VFVN30 (BAL) | +2.460B | +2.331B | -0.130B | -5.27% |
| E1VFVN30 (BAL) | +1.146B | +1.081B | -0.065B | -5.66% |
| E1VFVN30 (BAL) | +0.507B | +0.482B | -0.025B | -4.90% |
| E1VFVN30 (BAL) | +2.076B | +1.983B | -0.093B | -4.49% |
| E1VFVN30 (BAL) | +0.630B | +0.604B | -0.026B | -4.20% |
| E1VFVN30 (BAL) | +2.204B | +2.145B | -0.059B | -2.69% |
| E1VFVN30 (BAL) | +0.389B | +0.379B | -0.010B | -2.69% |
| E1VFVN30 (BAL) | +2.266B | +2.180B | -0.085B | -3.76% |
| E1VFVN30 (BAL) | +0.359B | +0.340B | -0.019B | -5.16% |
| E1VFVN30 (BAL) | +2.634B | +2.505B | -0.129B | -4.90% |
| E1VFVN30 (VN30) | +25.000B | +25.820B | +0.820B | +3.28% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -1.426B |
| + ETF net cash flow + MTM | +1.587B |
| + Stock unrealized MTM | +1.071B (cost 1.310B → realized would be -0.239B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +7.0144B |
| + Stock sells (sell_amount - fee in) | +5.5885B |
| - ETF buys (buy_amount + fee out) | +70.2569B |
| + ETF sells (sell_amount - fee in) | +21.6417B |
| = Expected end cash (from transactions only) | -0.0411B |
| Actual end cash (from logs) | -0.0426B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0015B** |
| Actual end ETF balance (still in cash_etf) | +50.2022B |
| Open stock positions mark value | +1.0709B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.2305B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +24.6060B |
| Stock buys — fee | +0.0369B |
| Stock sells — gross | +6.9165B |
| Stock sells — fee+tax | +0.0173B |
| **Net stock realized P&L** | **-17.7436B** |
| ETF buys — share cost | +73.5859B |
| ETF buys — friction | +0.1104B |
| ETF sells — gross | +41.5032B |
| ETF sells — friction | +0.0623B |
| **Net ETF cash flow** | **-32.2553B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TVN (BAL) | +1.310B | +0.969B | -0.340B | -25.86% |
| PVD (BAL) | +2.708B | +2.416B | -0.293B | -10.67% |
| VCG (BAL) | +2.974B | +2.472B | -0.502B | -16.76% |
| TPB (BAL) | +2.723B | +2.310B | -0.414B | -15.06% |
| PVS (BAL) | +2.708B | +2.307B | -0.401B | -14.69% |
| MBS (BAL) | +2.640B | +2.220B | -0.420B | -15.77% |
| PVS (VN30) | +2.553B | +2.175B | -0.378B | -14.69% |
| E1VFVN30 (BAL) | +0.043B | +0.040B | -0.003B | -6.74% |
| E1VFVN30 (BAL) | +0.630B | +0.589B | -0.041B | -6.45% |
| E1VFVN30 (BAL) | +2.204B | +2.094B | -0.110B | -4.98% |
| E1VFVN30 (BAL) | +0.389B | +0.370B | -0.019B | -4.98% |
| E1VFVN30 (BAL) | +2.266B | +2.129B | -0.137B | -6.03% |
| E1VFVN30 (BAL) | +0.359B | +0.332B | -0.027B | -7.39% |
| E1VFVN30 (BAL) | +2.646B | +2.435B | -0.211B | -7.98% |
| E1VFVN30 (BAL) | +2.605B | +2.420B | -0.186B | -7.13% |
| E1VFVN30 (BAL) | +0.683B | +0.634B | -0.049B | -7.18% |
| E1VFVN30 (VN30) | +22.504B | +22.695B | +0.191B | +0.85% |
| E1VFVN30 (VN30) | +0.134B | +0.124B | -0.010B | -7.78% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -17.744B |
| + ETF net cash flow + MTM | +1.607B |
| + Stock unrealized MTM | +14.869B (cost 17.617B → realized would be -2.748B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +24.6429B |
| + Stock sells (sell_amount - fee in) | +6.8992B |
| - ETF buys (buy_amount + fee out) | +73.6962B |
| + ETF sells (sell_amount - fee in) | +41.4409B |
| = Expected end cash (from transactions only) | +0.0011B |
| Actual end cash (from logs) | -0.0002B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0013B** |
| Actual end ETF balance (still in cash_etf) | +33.8619B |
| Open stock positions mark value | +14.8694B |
| = **Final NAV (cash + ETF + open stocks)** | **+48.7310B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +24.6060B |
| Stock buys — fee | +0.0369B |
| Stock sells — gross | +7.8860B |
| Stock sells — fee+tax | +0.0226B |
| **Net stock realized P&L** | **-16.7795B** |
| ETF buys — share cost | +74.5500B |
| ETF buys — friction | +0.1118B |
| ETF sells — gross | +41.5032B |
| ETF sells — friction | +0.0623B |
| **Net ETF cash flow** | **-33.2209B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| PVD (BAL) | +2.708B | +2.554B | -0.155B | -5.56% |
| VCG (BAL) | +2.974B | +2.520B | -0.454B | -15.15% |
| TPB (BAL) | +2.723B | +2.293B | -0.430B | -15.66% |
| PVS (BAL) | +2.708B | +2.391B | -0.318B | -11.60% |
| MBS (BAL) | +2.640B | +2.304B | -0.336B | -12.61% |
| PVS (VN30) | +2.553B | +2.254B | -0.299B | -11.60% |
| E1VFVN30 (BAL) | +0.043B | +0.040B | -0.003B | -6.60% |
| E1VFVN30 (BAL) | +0.630B | +0.590B | -0.040B | -6.31% |
| E1VFVN30 (BAL) | +2.204B | +2.098B | -0.107B | -4.84% |
| E1VFVN30 (BAL) | +0.389B | +0.370B | -0.019B | -4.84% |
| E1VFVN30 (BAL) | +2.266B | +2.132B | -0.133B | -5.89% |
| E1VFVN30 (BAL) | +0.359B | +0.333B | -0.026B | -7.25% |
| E1VFVN30 (BAL) | +2.646B | +2.438B | -0.208B | -7.84% |
| E1VFVN30 (BAL) | +2.605B | +2.423B | -0.182B | -6.99% |
| E1VFVN30 (BAL) | +0.683B | +0.635B | -0.048B | -7.05% |
| E1VFVN30 (BAL) | +0.964B | +0.964B | +0.000B | +0.00% |
| E1VFVN30 (VN30) | +22.504B | +22.729B | +0.226B | +1.00% |
| E1VFVN30 (VN30) | +0.134B | +0.124B | -0.010B | -7.64% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -16.780B |
| + ETF net cash flow + MTM | +1.656B |
| + Stock unrealized MTM | +14.315B (cost 16.307B → realized would be -1.992B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +24.6429B |
| + Stock sells (sell_amount - fee in) | +7.8634B |
| - ETF buys (buy_amount + fee out) | +74.6618B |
| + ETF sells (sell_amount - fee in) | +41.4409B |
| = Expected end cash (from transactions only) | -0.0004B |
| Actual end cash (from logs) | -0.0016B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0013B** |
| Actual end ETF balance (still in cash_etf) | +34.8770B |
| Open stock positions mark value | +14.3150B |
| = **Final NAV (cash + ETF + open stocks)** | **+49.1904B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +7.0039B |
| Stock buys — fee | +0.0105B |
| Stock sells — gross | +6.5719B |
| Stock sells — fee+tax | +0.0193B |
| **Net stock realized P&L** | **-0.4618B** |
| ETF buys — share cost | +71.1119B |
| ETF buys — friction | +0.1067B |
| ETF sells — gross | +21.6742B |
| ETF sells — friction | +0.0325B |
| **Net ETF cash flow** | **-49.5768B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| E1VFVN30 (BAL) | +5.034B | +5.047B | +0.012B | +0.24% |
| E1VFVN30 (BAL) | +0.134B | +0.123B | -0.011B | -8.00% |
| E1VFVN30 (BAL) | +2.129B | +1.959B | -0.170B | -8.00% |
| E1VFVN30 (BAL) | +0.514B | +0.463B | -0.052B | -10.03% |
| E1VFVN30 (BAL) | +2.166B | +1.967B | -0.200B | -9.22% |
| E1VFVN30 (BAL) | +0.537B | +0.490B | -0.047B | -8.76% |
| E1VFVN30 (BAL) | +2.460B | +2.262B | -0.198B | -8.05% |
| E1VFVN30 (BAL) | +1.146B | +1.049B | -0.097B | -8.44% |
| E1VFVN30 (BAL) | +0.507B | +0.468B | -0.039B | -7.69% |
| E1VFVN30 (BAL) | +2.076B | +1.925B | -0.152B | -7.30% |
| E1VFVN30 (BAL) | +0.630B | +0.586B | -0.044B | -7.02% |
| E1VFVN30 (BAL) | +2.204B | +2.082B | -0.122B | -5.55% |
| E1VFVN30 (BAL) | +0.389B | +0.368B | -0.022B | -5.55% |
| E1VFVN30 (BAL) | +2.266B | +2.116B | -0.149B | -6.59% |
| E1VFVN30 (BAL) | +0.359B | +0.330B | -0.029B | -7.95% |
| E1VFVN30 (BAL) | +2.634B | +2.432B | -0.203B | -7.69% |
| E1VFVN30 (BAL) | +0.960B | +0.953B | -0.007B | -0.75% |
| E1VFVN30 (VN30) | +25.000B | +25.061B | +0.061B | +0.24% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -0.462B |
| + ETF net cash flow + MTM | +0.102B |
| + Stock unrealized MTM | +0.000B (cost 0.000B → realized would be +0.000B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +7.0144B |
| + Stock sells (sell_amount - fee in) | +6.5526B |
| - ETF buys (buy_amount + fee out) | +71.2185B |
| + ETF sells (sell_amount - fee in) | +21.6417B |
| = Expected end cash (from transactions only) | -0.0386B |
| Actual end cash (from logs) | -0.0401B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0015B** |
| Actual end ETF balance (still in cash_etf) | +49.6786B |
| Open stock positions mark value | +0.0000B |
| = **Final NAV (cash + ETF + open stocks)** | **+49.6385B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +7.0039B |
| Stock buys — fee | +0.0105B |
| Stock sells — gross | +6.5719B |
| Stock sells — fee+tax | +0.0193B |
| **Net stock realized P&L** | **-0.4618B** |
| ETF buys — share cost | +71.1119B |
| ETF buys — friction | +0.1067B |
| ETF sells — gross | +21.6742B |
| ETF sells — friction | +0.0325B |
| **Net ETF cash flow** | **-49.5768B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| E1VFVN30 (BAL) | +5.034B | +4.999B | -0.035B | -0.70% |
| E1VFVN30 (BAL) | +0.134B | +0.122B | -0.012B | -8.87% |
| E1VFVN30 (BAL) | +2.129B | +1.941B | -0.189B | -8.87% |
| E1VFVN30 (BAL) | +0.514B | +0.458B | -0.056B | -10.88% |
| E1VFVN30 (BAL) | +2.166B | +1.948B | -0.218B | -10.07% |
| E1VFVN30 (BAL) | +0.537B | +0.485B | -0.052B | -9.62% |
| E1VFVN30 (BAL) | +2.460B | +2.241B | -0.219B | -8.92% |
| E1VFVN30 (BAL) | +1.146B | +1.039B | -0.106B | -9.30% |
| E1VFVN30 (BAL) | +0.507B | +0.463B | -0.043B | -8.56% |
| E1VFVN30 (BAL) | +2.076B | +1.907B | -0.170B | -8.17% |
| E1VFVN30 (BAL) | +0.630B | +0.580B | -0.050B | -7.89% |
| E1VFVN30 (BAL) | +2.204B | +2.062B | -0.142B | -6.44% |
| E1VFVN30 (BAL) | +0.389B | +0.364B | -0.025B | -6.44% |
| E1VFVN30 (BAL) | +2.266B | +2.096B | -0.169B | -7.47% |
| E1VFVN30 (BAL) | +0.359B | +0.327B | -0.032B | -8.81% |
| E1VFVN30 (BAL) | +2.634B | +2.409B | -0.225B | -8.56% |
| E1VFVN30 (BAL) | +0.960B | +0.944B | -0.016B | -1.68% |
| E1VFVN30 (VN30) | +25.000B | +24.825B | -0.175B | -0.70% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -0.462B |
| + ETF net cash flow + MTM | -0.365B |
| + Stock unrealized MTM | +0.000B (cost 0.000B → realized would be +0.000B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +7.0144B |
| + Stock sells (sell_amount - fee in) | +6.5526B |
| - ETF buys (buy_amount + fee out) | +71.2185B |
| + ETF sells (sell_amount - fee in) | +21.6417B |
| = Expected end cash (from transactions only) | -0.0386B |
| Actual end cash (from logs) | -0.0402B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0015B** |
| Actual end ETF balance (still in cash_etf) | +49.2119B |
| Open stock positions mark value | +0.0000B |
| = **Final NAV (cash + ETF + open stocks)** | **+49.1718B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +6.2307B |
| Stock buys — fee | +0.0093B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-0.4422B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +16.4207B |
| ETF sells — friction | +0.0246B |
| **Net ETF cash flow** | **-49.5964B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| E1VFVN30 (BAL) | +9.957B | +9.945B | -0.012B | -0.12% |
| E1VFVN30 (BAL) | +0.134B | +0.123B | -0.011B | -8.34% |
| E1VFVN30 (BAL) | +2.129B | +1.952B | -0.177B | -8.34% |
| E1VFVN30 (BAL) | +0.514B | +0.461B | -0.053B | -10.36% |
| E1VFVN30 (BAL) | +2.166B | +1.960B | -0.207B | -9.55% |
| E1VFVN30 (BAL) | +0.537B | +0.488B | -0.049B | -9.10% |
| E1VFVN30 (BAL) | +2.460B | +2.254B | -0.206B | -8.39% |
| E1VFVN30 (BAL) | +1.146B | +1.045B | -0.100B | -8.77% |
| E1VFVN30 (BAL) | +0.507B | +0.466B | -0.041B | -8.03% |
| E1VFVN30 (BAL) | +2.076B | +1.918B | -0.159B | -7.64% |
| E1VFVN30 (BAL) | +0.630B | +0.584B | -0.046B | -7.35% |
| E1VFVN30 (BAL) | +2.634B | +2.423B | -0.211B | -8.03% |
| E1VFVN30 (BAL) | +0.960B | +0.949B | -0.011B | -1.11% |
| E1VFVN30 (VN30) | +25.000B | +24.970B | -0.030B | -0.12% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -0.442B |
| + ETF net cash flow + MTM | -0.061B |
| + Stock unrealized MTM | +0.000B (cost 0.000B → realized would be +0.000B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +6.2400B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +16.3960B |
| = Expected end cash (from transactions only) | -0.0386B |
| Actual end cash (from logs) | -0.0402B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0016B** |
| Actual end ETF balance (still in cash_etf) | +49.5358B |
| Open stock positions mark value | +0.0000B |
| = **Final NAV (cash + ETF + open stocks)** | **+49.4956B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +6.2307B |
| Stock buys — fee | +0.0093B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-0.4422B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +16.4207B |
| ETF sells — friction | +0.0246B |
| **Net ETF cash flow** | **-49.5964B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| E1VFVN30 (BAL) | +9.957B | +10.075B | +0.118B | +1.18% |
| E1VFVN30 (BAL) | +0.134B | +0.124B | -0.010B | -7.14% |
| E1VFVN30 (BAL) | +2.129B | +1.977B | -0.152B | -7.14% |
| E1VFVN30 (BAL) | +0.514B | +0.467B | -0.047B | -9.19% |
| E1VFVN30 (BAL) | +2.166B | +1.985B | -0.181B | -8.36% |
| E1VFVN30 (BAL) | +0.537B | +0.494B | -0.042B | -7.91% |
| E1VFVN30 (BAL) | +2.460B | +2.283B | -0.177B | -7.19% |
| E1VFVN30 (BAL) | +1.146B | +1.059B | -0.087B | -7.57% |
| E1VFVN30 (BAL) | +0.507B | +0.472B | -0.035B | -6.83% |
| E1VFVN30 (BAL) | +2.076B | +1.943B | -0.134B | -6.43% |
| E1VFVN30 (BAL) | +0.630B | +0.591B | -0.039B | -6.14% |
| E1VFVN30 (BAL) | +2.634B | +2.454B | -0.180B | -6.83% |
| E1VFVN30 (BAL) | +0.960B | +0.962B | +0.002B | +0.18% |
| E1VFVN30 (VN30) | +25.000B | +25.296B | +0.296B | +1.18% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -0.442B |
| + ETF net cash flow + MTM | +0.587B |
| + Stock unrealized MTM | +0.000B (cost 0.000B → realized would be +0.000B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +6.2400B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +16.3960B |
| = Expected end cash (from transactions only) | -0.0386B |
| Actual end cash (from logs) | -0.0402B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0016B** |
| Actual end ETF balance (still in cash_etf) | +50.1836B |
| Open stock positions mark value | +0.0000B |
| = **Final NAV (cash + ETF + open stocks)** | **+50.1434B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +6.2307B |
| Stock buys — fee | +0.0093B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-0.4422B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +16.4207B |
| ETF sells — friction | +0.0246B |
| **Net ETF cash flow** | **-49.5964B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| E1VFVN30 (BAL) | +9.957B | +10.283B | +0.327B | +3.28% |
| E1VFVN30 (BAL) | +0.134B | +0.127B | -0.007B | -5.21% |
| E1VFVN30 (BAL) | +2.129B | +2.018B | -0.111B | -5.21% |
| E1VFVN30 (BAL) | +0.514B | +0.477B | -0.038B | -7.31% |
| E1VFVN30 (BAL) | +2.166B | +2.026B | -0.140B | -6.46% |
| E1VFVN30 (BAL) | +0.537B | +0.504B | -0.032B | -6.00% |
| E1VFVN30 (BAL) | +2.460B | +2.331B | -0.130B | -5.27% |
| E1VFVN30 (BAL) | +1.146B | +1.081B | -0.065B | -5.66% |
| E1VFVN30 (BAL) | +0.507B | +0.482B | -0.025B | -4.90% |
| E1VFVN30 (BAL) | +2.076B | +1.983B | -0.093B | -4.49% |
| E1VFVN30 (BAL) | +0.630B | +0.604B | -0.026B | -4.20% |
| E1VFVN30 (BAL) | +2.634B | +2.505B | -0.129B | -4.90% |
| E1VFVN30 (BAL) | +0.960B | +0.982B | +0.022B | +2.26% |
| E1VFVN30 (VN30) | +25.000B | +25.820B | +0.820B | +3.28% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -0.442B |
| + ETF net cash flow + MTM | +1.627B |
| + Stock unrealized MTM | +0.000B (cost 0.000B → realized would be +0.000B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +6.2400B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +16.3960B |
| = Expected end cash (from transactions only) | -0.0386B |
| Actual end cash (from logs) | -0.0402B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0016B** |
| Actual end ETF balance (still in cash_etf) | +51.2231B |
| Open stock positions mark value | +0.0000B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.1829B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +6.2307B |
| Stock buys — fee | +0.0093B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-0.4422B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +16.4207B |
| ETF sells — friction | +0.0246B |
| **Net ETF cash flow** | **-49.5964B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| E1VFVN30 (BAL) | +9.957B | +10.193B | +0.236B | +2.37% |
| E1VFVN30 (BAL) | +0.134B | +0.126B | -0.008B | -6.05% |
| E1VFVN30 (BAL) | +2.129B | +2.001B | -0.129B | -6.05% |
| E1VFVN30 (BAL) | +0.514B | +0.472B | -0.042B | -8.12% |
| E1VFVN30 (BAL) | +2.166B | +2.008B | -0.158B | -7.29% |
| E1VFVN30 (BAL) | +0.537B | +0.500B | -0.037B | -6.83% |
| E1VFVN30 (BAL) | +2.460B | +2.310B | -0.150B | -6.10% |
| E1VFVN30 (BAL) | +1.146B | +1.071B | -0.074B | -6.49% |
| E1VFVN30 (BAL) | +0.507B | +0.478B | -0.029B | -5.73% |
| E1VFVN30 (BAL) | +2.076B | +1.966B | -0.111B | -5.34% |
| E1VFVN30 (BAL) | +0.630B | +0.598B | -0.032B | -5.04% |
| E1VFVN30 (BAL) | +2.634B | +2.483B | -0.151B | -5.73% |
| E1VFVN30 (BAL) | +0.960B | +0.973B | +0.013B | +1.35% |
| E1VFVN30 (VN30) | +25.000B | +25.592B | +0.592B | +2.37% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -0.442B |
| + ETF net cash flow + MTM | +1.175B |
| + Stock unrealized MTM | +0.000B (cost 0.000B → realized would be +0.000B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +6.2400B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +16.3960B |
| = Expected end cash (from transactions only) | -0.0386B |
| Actual end cash (from logs) | -0.0402B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0016B** |
| Actual end ETF balance (still in cash_etf) | +50.7712B |
| Open stock positions mark value | +0.0000B |
| = **Final NAV (cash + ETF + open stocks)** | **+50.7309B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +6.2307B |
| Stock buys — fee | +0.0093B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-0.4422B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +16.4207B |
| ETF sells — friction | +0.0246B |
| **Net ETF cash flow** | **-49.5964B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| E1VFVN30 (BAL) | +9.957B | +10.404B | +0.448B | +4.50% |
| E1VFVN30 (BAL) | +0.134B | +0.128B | -0.005B | -4.10% |
| E1VFVN30 (BAL) | +2.129B | +2.042B | -0.087B | -4.10% |
| E1VFVN30 (BAL) | +0.514B | +0.482B | -0.032B | -6.22% |
| E1VFVN30 (BAL) | +2.166B | +2.050B | -0.116B | -5.36% |
| E1VFVN30 (BAL) | +0.537B | +0.510B | -0.026B | -4.89% |
| E1VFVN30 (BAL) | +2.460B | +2.358B | -0.102B | -4.15% |
| E1VFVN30 (BAL) | +1.146B | +1.093B | -0.052B | -4.55% |
| E1VFVN30 (BAL) | +0.507B | +0.487B | -0.019B | -3.78% |
| E1VFVN30 (BAL) | +2.076B | +2.006B | -0.070B | -3.37% |
| E1VFVN30 (BAL) | +0.630B | +0.611B | -0.019B | -3.07% |
| E1VFVN30 (BAL) | +2.634B | +2.535B | -0.099B | -3.78% |
| E1VFVN30 (BAL) | +0.960B | +0.993B | +0.033B | +3.46% |
| E1VFVN30 (VN30) | +25.000B | +26.124B | +1.124B | +4.50% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -0.442B |
| + ETF net cash flow + MTM | +2.229B |
| + Stock unrealized MTM | +0.000B (cost 0.000B → realized would be +0.000B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +6.2400B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +16.3960B |
| = Expected end cash (from transactions only) | -0.0386B |
| Actual end cash (from logs) | -0.0402B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0016B** |
| Actual end ETF balance (still in cash_etf) | +51.8258B |
| Open stock positions mark value | +0.0000B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.7855B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +6.2307B |
| Stock buys — fee | +0.0093B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-0.4422B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +16.4207B |
| ETF sells — friction | +0.0246B |
| **Net ETF cash flow** | **-49.5964B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| E1VFVN30 (BAL) | +9.957B | +10.444B | +0.487B | +4.89% |
| E1VFVN30 (BAL) | +0.134B | +0.129B | -0.005B | -3.74% |
| E1VFVN30 (BAL) | +2.129B | +2.050B | -0.080B | -3.74% |
| E1VFVN30 (BAL) | +0.514B | +0.484B | -0.030B | -5.86% |
| E1VFVN30 (BAL) | +2.166B | +2.058B | -0.108B | -5.01% |
| E1VFVN30 (BAL) | +0.537B | +0.512B | -0.024B | -4.53% |
| E1VFVN30 (BAL) | +2.460B | +2.367B | -0.093B | -3.79% |
| E1VFVN30 (BAL) | +1.146B | +1.098B | -0.048B | -4.19% |
| E1VFVN30 (BAL) | +0.507B | +0.489B | -0.017B | -3.41% |
| E1VFVN30 (BAL) | +2.076B | +2.014B | -0.062B | -3.01% |
| E1VFVN30 (BAL) | +0.630B | +0.613B | -0.017B | -2.70% |
| E1VFVN30 (BAL) | +2.634B | +2.544B | -0.090B | -3.41% |
| E1VFVN30 (BAL) | +0.960B | +0.997B | +0.037B | +3.85% |
| E1VFVN30 (VN30) | +25.000B | +26.223B | +1.223B | +4.89% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -0.442B |
| + ETF net cash flow + MTM | +2.425B |
| + Stock unrealized MTM | +0.000B (cost 0.000B → realized would be +0.000B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +6.2400B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +16.3960B |
| = Expected end cash (from transactions only) | -0.0386B |
| Actual end cash (from logs) | -0.0402B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0016B** |
| Actual end ETF balance (still in cash_etf) | +52.0216B |
| Open stock positions mark value | +0.0000B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.9814B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +6.2307B |
| Stock buys — fee | +0.0093B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-0.4422B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +16.4207B |
| ETF sells — friction | +0.0246B |
| **Net ETF cash flow** | **-49.5964B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| E1VFVN30 (BAL) | +9.957B | +10.404B | +0.448B | +4.50% |
| E1VFVN30 (BAL) | +0.134B | +0.128B | -0.005B | -4.10% |
| E1VFVN30 (BAL) | +2.129B | +2.042B | -0.087B | -4.10% |
| E1VFVN30 (BAL) | +0.514B | +0.482B | -0.032B | -6.22% |
| E1VFVN30 (BAL) | +2.166B | +2.050B | -0.116B | -5.36% |
| E1VFVN30 (BAL) | +0.537B | +0.510B | -0.026B | -4.89% |
| E1VFVN30 (BAL) | +2.460B | +2.358B | -0.102B | -4.15% |
| E1VFVN30 (BAL) | +1.146B | +1.093B | -0.052B | -4.55% |
| E1VFVN30 (BAL) | +0.507B | +0.487B | -0.019B | -3.78% |
| E1VFVN30 (BAL) | +2.076B | +2.006B | -0.070B | -3.37% |
| E1VFVN30 (BAL) | +0.630B | +0.611B | -0.019B | -3.07% |
| E1VFVN30 (BAL) | +2.634B | +2.535B | -0.099B | -3.78% |
| E1VFVN30 (BAL) | +0.960B | +0.993B | +0.033B | +3.46% |
| E1VFVN30 (VN30) | +25.000B | +26.124B | +1.124B | +4.50% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -0.442B |
| + ETF net cash flow + MTM | +2.229B |
| + Stock unrealized MTM | +0.000B (cost 0.000B → realized would be +0.000B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +6.2400B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +16.3960B |
| = Expected end cash (from transactions only) | -0.0386B |
| Actual end cash (from logs) | -0.0403B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0017B** |
| Actual end ETF balance (still in cash_etf) | +51.8258B |
| Open stock positions mark value | +0.0000B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.7855B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +6.2307B |
| Stock buys — fee | +0.0093B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-0.4422B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +16.4207B |
| ETF sells — friction | +0.0246B |
| **Net ETF cash flow** | **-49.5964B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| E1VFVN30 (BAL) | +9.957B | +10.371B | +0.414B | +4.16% |
| E1VFVN30 (BAL) | +0.134B | +0.128B | -0.006B | -4.40% |
| E1VFVN30 (BAL) | +2.129B | +2.036B | -0.094B | -4.40% |
| E1VFVN30 (BAL) | +0.514B | +0.481B | -0.034B | -6.52% |
| E1VFVN30 (BAL) | +2.166B | +2.044B | -0.123B | -5.67% |
| E1VFVN30 (BAL) | +0.537B | +0.509B | -0.028B | -5.20% |
| E1VFVN30 (BAL) | +2.460B | +2.351B | -0.110B | -4.46% |
| E1VFVN30 (BAL) | +1.146B | +1.090B | -0.056B | -4.86% |
| E1VFVN30 (BAL) | +0.507B | +0.486B | -0.021B | -4.08% |
| E1VFVN30 (BAL) | +2.076B | +2.000B | -0.076B | -3.68% |
| E1VFVN30 (BAL) | +0.630B | +0.609B | -0.021B | -3.38% |
| E1VFVN30 (BAL) | +2.634B | +2.526B | -0.108B | -4.08% |
| E1VFVN30 (BAL) | +0.960B | +0.990B | +0.030B | +3.13% |
| E1VFVN30 (VN30) | +25.000B | +26.040B | +1.040B | +4.16% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -0.442B |
| + ETF net cash flow + MTM | +2.064B |
| + Stock unrealized MTM | +0.000B (cost 0.000B → realized would be +0.000B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +6.2400B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +16.3960B |
| = Expected end cash (from transactions only) | -0.0386B |
| Actual end cash (from logs) | -0.0403B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0017B** |
| Actual end ETF balance (still in cash_etf) | +51.6600B |
| Open stock positions mark value | +0.0000B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.6198B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +6.2307B |
| Stock buys — fee | +0.0093B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-0.4422B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +16.4207B |
| ETF sells — friction | +0.0246B |
| **Net ETF cash flow** | **-49.5964B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| E1VFVN30 (BAL) | +9.957B | +10.359B | +0.402B | +4.04% |
| E1VFVN30 (BAL) | +0.134B | +0.128B | -0.006B | -4.52% |
| E1VFVN30 (BAL) | +2.129B | +2.033B | -0.096B | -4.52% |
| E1VFVN30 (BAL) | +0.514B | +0.480B | -0.034B | -6.62% |
| E1VFVN30 (BAL) | +2.166B | +2.041B | -0.125B | -5.78% |
| E1VFVN30 (BAL) | +0.537B | +0.508B | -0.028B | -5.31% |
| E1VFVN30 (BAL) | +2.460B | +2.348B | -0.112B | -4.57% |
| E1VFVN30 (BAL) | +1.146B | +1.089B | -0.057B | -4.97% |
| E1VFVN30 (BAL) | +0.507B | +0.485B | -0.021B | -4.20% |
| E1VFVN30 (BAL) | +2.076B | +1.998B | -0.079B | -3.79% |
| E1VFVN30 (BAL) | +0.630B | +0.608B | -0.022B | -3.49% |
| E1VFVN30 (BAL) | +2.634B | +2.523B | -0.111B | -4.20% |
| E1VFVN30 (BAL) | +0.960B | +0.989B | +0.029B | +3.01% |
| E1VFVN30 (VN30) | +25.000B | +26.010B | +1.010B | +4.04% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -0.442B |
| + ETF net cash flow + MTM | +2.003B |
| + Stock unrealized MTM | +0.000B (cost 0.000B → realized would be +0.000B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +6.2400B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +16.3960B |
| = Expected end cash (from transactions only) | -0.0386B |
| Actual end cash (from logs) | -0.0403B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0017B** |
| Actual end ETF balance (still in cash_etf) | +51.5998B |
| Open stock positions mark value | +0.0000B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.5595B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +6.2307B |
| Stock buys — fee | +0.0093B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-0.4422B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +16.4207B |
| ETF sells — friction | +0.0246B |
| **Net ETF cash flow** | **-49.5964B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| E1VFVN30 (BAL) | +9.957B | +10.432B | +0.475B | +4.77% |
| E1VFVN30 (BAL) | +0.134B | +0.129B | -0.005B | -3.85% |
| E1VFVN30 (BAL) | +2.129B | +2.047B | -0.082B | -3.85% |
| E1VFVN30 (BAL) | +0.514B | +0.483B | -0.031B | -5.97% |
| E1VFVN30 (BAL) | +2.166B | +2.056B | -0.111B | -5.12% |
| E1VFVN30 (BAL) | +0.537B | +0.512B | -0.025B | -4.64% |
| E1VFVN30 (BAL) | +2.460B | +2.364B | -0.096B | -3.90% |
| E1VFVN30 (BAL) | +1.146B | +1.096B | -0.049B | -4.30% |
| E1VFVN30 (BAL) | +0.507B | +0.489B | -0.018B | -3.52% |
| E1VFVN30 (BAL) | +2.076B | +2.012B | -0.065B | -3.12% |
| E1VFVN30 (BAL) | +0.630B | +0.612B | -0.018B | -2.82% |
| E1VFVN30 (BAL) | +2.634B | +2.541B | -0.093B | -3.52% |
| E1VFVN30 (BAL) | +0.960B | +0.996B | +0.036B | +3.73% |
| E1VFVN30 (VN30) | +25.000B | +26.192B | +1.192B | +4.77% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -0.442B |
| + ETF net cash flow + MTM | +2.365B |
| + Stock unrealized MTM | +0.000B (cost 0.000B → realized would be +0.000B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +6.2400B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +16.3960B |
| = Expected end cash (from transactions only) | -0.0386B |
| Actual end cash (from logs) | -0.0403B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0017B** |
| Actual end ETF balance (still in cash_etf) | +51.9613B |
| Open stock positions mark value | +0.0000B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.9210B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +6.2307B |
| Stock buys — fee | +0.0093B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-0.4422B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +16.4207B |
| ETF sells — friction | +0.0246B |
| **Net ETF cash flow** | **-49.5964B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| E1VFVN30 (BAL) | +9.957B | +10.435B | +0.478B | +4.80% |
| E1VFVN30 (BAL) | +0.134B | +0.129B | -0.005B | -3.82% |
| E1VFVN30 (BAL) | +2.129B | +2.048B | -0.081B | -3.82% |
| E1VFVN30 (BAL) | +0.514B | +0.484B | -0.031B | -5.94% |
| E1VFVN30 (BAL) | +2.166B | +2.056B | -0.110B | -5.09% |
| E1VFVN30 (BAL) | +0.537B | +0.512B | -0.025B | -4.62% |
| E1VFVN30 (BAL) | +2.460B | +2.365B | -0.095B | -3.87% |
| E1VFVN30 (BAL) | +1.146B | +1.097B | -0.049B | -4.27% |
| E1VFVN30 (BAL) | +0.507B | +0.489B | -0.018B | -3.50% |
| E1VFVN30 (BAL) | +2.076B | +2.012B | -0.064B | -3.09% |
| E1VFVN30 (BAL) | +0.630B | +0.612B | -0.018B | -2.79% |
| E1VFVN30 (BAL) | +2.634B | +2.542B | -0.092B | -3.50% |
| E1VFVN30 (BAL) | +0.960B | +0.996B | +0.036B | +3.76% |
| E1VFVN30 (VN30) | +25.000B | +26.200B | +1.200B | +4.80% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -0.442B |
| + ETF net cash flow + MTM | +2.380B |
| + Stock unrealized MTM | +0.000B (cost 0.000B → realized would be +0.000B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +6.2400B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +16.3960B |
| = Expected end cash (from transactions only) | -0.0386B |
| Actual end cash (from logs) | -0.0403B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0017B** |
| Actual end ETF balance (still in cash_etf) | +51.9764B |
| Open stock positions mark value | +0.0000B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.9361B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +6.2307B |
| Stock buys — fee | +0.0093B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-0.4422B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +16.4207B |
| ETF sells — friction | +0.0246B |
| **Net ETF cash flow** | **-49.5964B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| E1VFVN30 (BAL) | +9.957B | +10.498B | +0.541B | +5.44% |
| E1VFVN30 (BAL) | +0.134B | +0.130B | -0.004B | -3.23% |
| E1VFVN30 (BAL) | +2.129B | +2.060B | -0.069B | -3.23% |
| E1VFVN30 (BAL) | +0.514B | +0.487B | -0.028B | -5.37% |
| E1VFVN30 (BAL) | +2.166B | +2.069B | -0.098B | -4.51% |
| E1VFVN30 (BAL) | +0.537B | +0.515B | -0.022B | -4.04% |
| E1VFVN30 (BAL) | +2.460B | +2.379B | -0.081B | -3.29% |
| E1VFVN30 (BAL) | +1.146B | +1.103B | -0.042B | -3.69% |
| E1VFVN30 (BAL) | +0.507B | +0.492B | -0.015B | -2.91% |
| E1VFVN30 (BAL) | +2.076B | +2.025B | -0.052B | -2.50% |
| E1VFVN30 (BAL) | +0.630B | +0.616B | -0.014B | -2.20% |
| E1VFVN30 (BAL) | +2.634B | +2.557B | -0.077B | -2.91% |
| E1VFVN30 (BAL) | +0.960B | +1.002B | +0.042B | +4.39% |
| E1VFVN30 (VN30) | +25.000B | +26.359B | +1.359B | +5.44% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -0.442B |
| + ETF net cash flow + MTM | +2.696B |
| + Stock unrealized MTM | +0.000B (cost 0.000B → realized would be +0.000B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +6.2400B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +16.3960B |
| = Expected end cash (from transactions only) | -0.0386B |
| Actual end cash (from logs) | -0.0403B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0017B** |
| Actual end ETF balance (still in cash_etf) | +52.2928B |
| Open stock positions mark value | +0.0000B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.2524B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +6.2307B |
| Stock buys — fee | +0.0093B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-0.4422B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +16.4207B |
| ETF sells — friction | +0.0246B |
| **Net ETF cash flow** | **-49.5964B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| E1VFVN30 (BAL) | +9.957B | +10.447B | +0.490B | +4.92% |
| E1VFVN30 (BAL) | +0.134B | +0.129B | -0.005B | -3.71% |
| E1VFVN30 (BAL) | +2.129B | +2.050B | -0.079B | -3.71% |
| E1VFVN30 (BAL) | +0.514B | +0.484B | -0.030B | -5.83% |
| E1VFVN30 (BAL) | +2.166B | +2.059B | -0.108B | -4.98% |
| E1VFVN30 (BAL) | +0.537B | +0.512B | -0.024B | -4.51% |
| E1VFVN30 (BAL) | +2.460B | +2.368B | -0.093B | -3.76% |
| E1VFVN30 (BAL) | +1.146B | +1.098B | -0.048B | -4.16% |
| E1VFVN30 (BAL) | +0.507B | +0.489B | -0.017B | -3.38% |
| E1VFVN30 (BAL) | +2.076B | +2.015B | -0.062B | -2.98% |
| E1VFVN30 (BAL) | +0.630B | +0.613B | -0.017B | -2.68% |
| E1VFVN30 (BAL) | +2.634B | +2.545B | -0.089B | -3.38% |
| E1VFVN30 (BAL) | +0.960B | +0.997B | +0.037B | +3.88% |
| E1VFVN30 (VN30) | +25.000B | +26.230B | +1.230B | +4.92% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -0.442B |
| + ETF net cash flow + MTM | +2.440B |
| + Stock unrealized MTM | +0.000B (cost 0.000B → realized would be +0.000B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +6.2400B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +16.3960B |
| = Expected end cash (from transactions only) | -0.0386B |
| Actual end cash (from logs) | -0.0404B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0017B** |
| Actual end ETF balance (still in cash_etf) | +52.0367B |
| Open stock positions mark value | +0.0000B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.9963B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +6.2307B |
| Stock buys — fee | +0.0093B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-0.4422B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +16.4207B |
| ETF sells — friction | +0.0246B |
| **Net ETF cash flow** | **-49.5964B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| E1VFVN30 (BAL) | +9.957B | +10.253B | +0.296B | +2.98% |
| E1VFVN30 (BAL) | +0.134B | +0.127B | -0.007B | -5.49% |
| E1VFVN30 (BAL) | +2.129B | +2.012B | -0.117B | -5.49% |
| E1VFVN30 (BAL) | +0.514B | +0.475B | -0.039B | -7.58% |
| E1VFVN30 (BAL) | +2.166B | +2.020B | -0.146B | -6.74% |
| E1VFVN30 (BAL) | +0.537B | +0.503B | -0.034B | -6.28% |
| E1VFVN30 (BAL) | +2.460B | +2.324B | -0.136B | -5.54% |
| E1VFVN30 (BAL) | +1.146B | +1.078B | -0.068B | -5.94% |
| E1VFVN30 (BAL) | +0.507B | +0.480B | -0.026B | -5.17% |
| E1VFVN30 (BAL) | +2.076B | +1.977B | -0.099B | -4.78% |
| E1VFVN30 (BAL) | +0.630B | +0.602B | -0.028B | -4.48% |
| E1VFVN30 (BAL) | +2.634B | +2.498B | -0.136B | -5.17% |
| E1VFVN30 (BAL) | +0.960B | +0.979B | +0.019B | +1.95% |
| E1VFVN30 (VN30) | +25.000B | +25.744B | +0.744B | +2.98% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -0.442B |
| + ETF net cash flow + MTM | +1.476B |
| + Stock unrealized MTM | +0.000B (cost 0.000B → realized would be +0.000B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +6.2400B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +16.3960B |
| = Expected end cash (from transactions only) | -0.0386B |
| Actual end cash (from logs) | -0.0404B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0018B** |
| Actual end ETF balance (still in cash_etf) | +51.0725B |
| Open stock positions mark value | +0.0000B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.0321B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +6.2307B |
| Stock buys — fee | +0.0093B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-0.4422B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +16.4207B |
| ETF sells — friction | +0.0246B |
| **Net ETF cash flow** | **-49.5964B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| E1VFVN30 (BAL) | +9.957B | +10.223B | +0.266B | +2.67% |
| E1VFVN30 (BAL) | +0.134B | +0.126B | -0.008B | -5.77% |
| E1VFVN30 (BAL) | +2.129B | +2.006B | -0.123B | -5.77% |
| E1VFVN30 (BAL) | +0.514B | +0.474B | -0.040B | -7.85% |
| E1VFVN30 (BAL) | +2.166B | +2.014B | -0.152B | -7.02% |
| E1VFVN30 (BAL) | +0.537B | +0.501B | -0.035B | -6.55% |
| E1VFVN30 (BAL) | +2.460B | +2.317B | -0.143B | -5.82% |
| E1VFVN30 (BAL) | +1.146B | +1.074B | -0.071B | -6.22% |
| E1VFVN30 (BAL) | +0.507B | +0.479B | -0.028B | -5.45% |
| E1VFVN30 (BAL) | +2.076B | +1.971B | -0.105B | -5.06% |
| E1VFVN30 (BAL) | +0.630B | +0.600B | -0.030B | -4.76% |
| E1VFVN30 (BAL) | +2.634B | +2.490B | -0.144B | -5.45% |
| E1VFVN30 (BAL) | +0.960B | +0.976B | +0.016B | +1.65% |
| E1VFVN30 (VN30) | +25.000B | +25.668B | +0.668B | +2.67% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -0.442B |
| + ETF net cash flow + MTM | +1.325B |
| + Stock unrealized MTM | +0.000B (cost 0.000B → realized would be +0.000B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +6.2400B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +16.3960B |
| = Expected end cash (from transactions only) | -0.0386B |
| Actual end cash (from logs) | -0.0404B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0018B** |
| Actual end ETF balance (still in cash_etf) | +50.9218B |
| Open stock positions mark value | +0.0000B |
| = **Final NAV (cash + ETF + open stocks)** | **+50.8814B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +6.2307B |
| Stock buys — fee | +0.0093B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-0.4422B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +16.4207B |
| ETF sells — friction | +0.0246B |
| **Net ETF cash flow** | **-49.5964B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| E1VFVN30 (BAL) | +9.957B | +10.223B | +0.266B | +2.67% |
| E1VFVN30 (BAL) | +0.134B | +0.126B | -0.008B | -5.77% |
| E1VFVN30 (BAL) | +2.129B | +2.006B | -0.123B | -5.77% |
| E1VFVN30 (BAL) | +0.514B | +0.474B | -0.040B | -7.85% |
| E1VFVN30 (BAL) | +2.166B | +2.014B | -0.152B | -7.02% |
| E1VFVN30 (BAL) | +0.537B | +0.501B | -0.035B | -6.55% |
| E1VFVN30 (BAL) | +2.460B | +2.317B | -0.143B | -5.82% |
| E1VFVN30 (BAL) | +1.146B | +1.074B | -0.071B | -6.22% |
| E1VFVN30 (BAL) | +0.507B | +0.479B | -0.028B | -5.45% |
| E1VFVN30 (BAL) | +2.076B | +1.971B | -0.105B | -5.06% |
| E1VFVN30 (BAL) | +0.630B | +0.600B | -0.030B | -4.76% |
| E1VFVN30 (BAL) | +2.634B | +2.490B | -0.144B | -5.45% |
| E1VFVN30 (BAL) | +0.960B | +0.976B | +0.016B | +1.65% |
| E1VFVN30 (VN30) | +25.000B | +25.668B | +0.668B | +2.67% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -0.442B |
| + ETF net cash flow + MTM | +1.325B |
| + Stock unrealized MTM | +0.000B (cost 0.000B → realized would be +0.000B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +6.2400B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +16.3960B |
| = Expected end cash (from transactions only) | -0.0386B |
| Actual end cash (from logs) | -0.0404B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0018B** |
| Actual end ETF balance (still in cash_etf) | +50.9218B |
| Open stock positions mark value | +0.0000B |
| = **Final NAV (cash + ETF + open stocks)** | **+50.8814B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +6.2307B |
| Stock buys — fee | +0.0093B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-0.4422B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +16.4207B |
| ETF sells — friction | +0.0246B |
| **Net ETF cash flow** | **-49.5964B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| E1VFVN30 (BAL) | +9.957B | +10.217B | +0.260B | +2.61% |
| E1VFVN30 (BAL) | +0.134B | +0.126B | -0.008B | -5.83% |
| E1VFVN30 (BAL) | +2.129B | +2.005B | -0.124B | -5.83% |
| E1VFVN30 (BAL) | +0.514B | +0.474B | -0.041B | -7.91% |
| E1VFVN30 (BAL) | +2.166B | +2.013B | -0.153B | -7.07% |
| E1VFVN30 (BAL) | +0.537B | +0.501B | -0.035B | -6.61% |
| E1VFVN30 (BAL) | +2.460B | +2.316B | -0.145B | -5.88% |
| E1VFVN30 (BAL) | +1.146B | +1.074B | -0.072B | -6.27% |
| E1VFVN30 (BAL) | +0.507B | +0.479B | -0.028B | -5.51% |
| E1VFVN30 (BAL) | +2.076B | +1.970B | -0.106B | -5.11% |
| E1VFVN30 (BAL) | +0.630B | +0.600B | -0.030B | -4.82% |
| E1VFVN30 (BAL) | +2.634B | +2.489B | -0.145B | -5.51% |
| E1VFVN30 (BAL) | +0.960B | +0.975B | +0.015B | +1.59% |
| E1VFVN30 (VN30) | +25.000B | +25.653B | +0.653B | +2.61% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -0.442B |
| + ETF net cash flow + MTM | +1.295B |
| + Stock unrealized MTM | +0.000B (cost 0.000B → realized would be +0.000B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +6.2400B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +16.3960B |
| = Expected end cash (from transactions only) | -0.0386B |
| Actual end cash (from logs) | -0.0404B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0018B** |
| Actual end ETF balance (still in cash_etf) | +50.8917B |
| Open stock positions mark value | +0.0000B |
| = **Final NAV (cash + ETF + open stocks)** | **+50.8513B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +8.7469B |
| Stock buys — fee | +0.0131B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-2.9622B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +18.9459B |
| ETF sells — friction | +0.0284B |
| **Net ETF cash flow** | **-47.0750B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.516B | -0.004B | +0.00% |
| E1VFVN30 (BAL) | +7.497B | +7.698B | +0.200B | +2.67% |
| E1VFVN30 (BAL) | +0.134B | +0.126B | -0.008B | -5.77% |
| E1VFVN30 (BAL) | +2.129B | +2.006B | -0.123B | -5.77% |
| E1VFVN30 (BAL) | +0.514B | +0.474B | -0.040B | -7.85% |
| E1VFVN30 (BAL) | +2.166B | +2.014B | -0.152B | -7.02% |
| E1VFVN30 (BAL) | +0.537B | +0.501B | -0.035B | -6.55% |
| E1VFVN30 (BAL) | +2.460B | +2.317B | -0.143B | -5.82% |
| E1VFVN30 (BAL) | +1.146B | +1.074B | -0.071B | -6.22% |
| E1VFVN30 (BAL) | +0.507B | +0.479B | -0.028B | -5.45% |
| E1VFVN30 (BAL) | +2.076B | +1.971B | -0.105B | -5.06% |
| E1VFVN30 (BAL) | +0.630B | +0.600B | -0.030B | -4.76% |
| E1VFVN30 (BAL) | +2.634B | +2.490B | -0.144B | -5.45% |
| E1VFVN30 (BAL) | +0.960B | +0.976B | +0.016B | +1.65% |
| E1VFVN30 (VN30) | +25.000B | +25.668B | +0.668B | +2.67% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.962B |
| + ETF net cash flow + MTM | +1.322B |
| + Stock unrealized MTM | +2.516B (cost 2.520B → realized would be -0.004B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +8.7600B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +18.9175B |
| = Expected end cash (from transactions only) | -0.0372B |
| Actual end cash (from logs) | -0.0390B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0018B** |
| Actual end ETF balance (still in cash_etf) | +48.3966B |
| Open stock positions mark value | +2.5162B |
| = **Final NAV (cash + ETF + open stocks)** | **+50.8738B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +8.7469B |
| Stock buys — fee | +0.0131B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-2.9622B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +18.9459B |
| ETF sells — friction | +0.0284B |
| **Net ETF cash flow** | **-47.0750B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.613B | +0.093B | +3.83% |
| E1VFVN30 (BAL) | +7.497B | +7.914B | +0.417B | +5.56% |
| E1VFVN30 (BAL) | +0.134B | +0.130B | -0.004B | -3.12% |
| E1VFVN30 (BAL) | +2.129B | +2.063B | -0.066B | -3.12% |
| E1VFVN30 (BAL) | +0.514B | +0.487B | -0.027B | -5.26% |
| E1VFVN30 (BAL) | +2.166B | +2.071B | -0.095B | -4.40% |
| E1VFVN30 (BAL) | +0.537B | +0.516B | -0.021B | -3.93% |
| E1VFVN30 (BAL) | +2.460B | +2.382B | -0.078B | -3.18% |
| E1VFVN30 (BAL) | +1.146B | +1.105B | -0.041B | -3.58% |
| E1VFVN30 (BAL) | +0.507B | +0.492B | -0.014B | -2.80% |
| E1VFVN30 (BAL) | +2.076B | +2.027B | -0.050B | -2.39% |
| E1VFVN30 (BAL) | +0.630B | +0.617B | -0.013B | -2.09% |
| E1VFVN30 (BAL) | +2.634B | +2.560B | -0.074B | -2.80% |
| E1VFVN30 (BAL) | +0.960B | +1.003B | +0.043B | +4.51% |
| E1VFVN30 (VN30) | +25.000B | +26.390B | +1.390B | +5.56% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.962B |
| + ETF net cash flow + MTM | +2.682B |
| + Stock unrealized MTM | +2.613B (cost 2.520B → realized would be +0.093B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +8.7600B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +18.9175B |
| = Expected end cash (from transactions only) | -0.0372B |
| Actual end cash (from logs) | -0.0390B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0018B** |
| Actual end ETF balance (still in cash_etf) | +49.7569B |
| Open stock positions mark value | +2.6127B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.3305B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +8.7469B |
| Stock buys — fee | +0.0131B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-2.9622B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +18.9459B |
| ETF sells — friction | +0.0284B |
| **Net ETF cash flow** | **-47.0750B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.593B | +0.073B | +3.04% |
| E1VFVN30 (BAL) | +7.497B | +7.937B | +0.440B | +5.86% |
| E1VFVN30 (BAL) | +0.134B | +0.130B | -0.004B | -2.84% |
| E1VFVN30 (BAL) | +2.129B | +2.069B | -0.061B | -2.84% |
| E1VFVN30 (BAL) | +0.514B | +0.489B | -0.026B | -4.99% |
| E1VFVN30 (BAL) | +2.166B | +2.077B | -0.089B | -4.13% |
| E1VFVN30 (BAL) | +0.537B | +0.517B | -0.020B | -3.65% |
| E1VFVN30 (BAL) | +2.460B | +2.389B | -0.071B | -2.90% |
| E1VFVN30 (BAL) | +1.146B | +1.108B | -0.038B | -3.30% |
| E1VFVN30 (BAL) | +0.507B | +0.494B | -0.013B | -2.52% |
| E1VFVN30 (BAL) | +2.076B | +2.033B | -0.044B | -2.11% |
| E1VFVN30 (BAL) | +0.630B | +0.619B | -0.011B | -1.80% |
| E1VFVN30 (BAL) | +2.634B | +2.568B | -0.066B | -2.52% |
| E1VFVN30 (BAL) | +0.960B | +1.006B | +0.046B | +4.81% |
| E1VFVN30 (VN30) | +25.000B | +26.466B | +1.466B | +5.86% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.962B |
| + ETF net cash flow + MTM | +2.825B |
| + Stock unrealized MTM | +2.593B (cost 2.520B → realized would be +0.073B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +8.7600B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +18.9175B |
| = Expected end cash (from transactions only) | -0.0372B |
| Actual end cash (from logs) | -0.0390B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0019B** |
| Actual end ETF balance (still in cash_etf) | +49.9001B |
| Open stock positions mark value | +2.5926B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.4536B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +8.7469B |
| Stock buys — fee | +0.0131B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-2.9622B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +18.9459B |
| ETF sells — friction | +0.0284B |
| **Net ETF cash flow** | **-47.0750B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.617B | +0.097B | +3.99% |
| E1VFVN30 (BAL) | +7.497B | +7.957B | +0.460B | +6.14% |
| E1VFVN30 (BAL) | +0.134B | +0.130B | -0.003B | -2.59% |
| E1VFVN30 (BAL) | +2.129B | +2.074B | -0.055B | -2.59% |
| E1VFVN30 (BAL) | +0.514B | +0.490B | -0.024B | -4.74% |
| E1VFVN30 (BAL) | +2.166B | +2.082B | -0.084B | -3.88% |
| E1VFVN30 (BAL) | +0.537B | +0.518B | -0.018B | -3.40% |
| E1VFVN30 (BAL) | +2.460B | +2.395B | -0.065B | -2.65% |
| E1VFVN30 (BAL) | +1.146B | +1.111B | -0.035B | -3.05% |
| E1VFVN30 (BAL) | +0.507B | +0.495B | -0.011B | -2.27% |
| E1VFVN30 (BAL) | +2.076B | +2.038B | -0.038B | -1.85% |
| E1VFVN30 (BAL) | +0.630B | +0.620B | -0.010B | -1.55% |
| E1VFVN30 (BAL) | +2.634B | +2.574B | -0.060B | -2.27% |
| E1VFVN30 (BAL) | +0.960B | +1.009B | +0.049B | +5.08% |
| E1VFVN30 (VN30) | +25.000B | +26.534B | +1.534B | +6.14% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.962B |
| + ETF net cash flow + MTM | +2.954B |
| + Stock unrealized MTM | +2.617B (cost 2.520B → realized would be +0.097B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +8.7600B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +18.9175B |
| = Expected end cash (from transactions only) | -0.0372B |
| Actual end cash (from logs) | -0.0390B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0019B** |
| Actual end ETF balance (still in cash_etf) | +50.0289B |
| Open stock positions mark value | +2.6167B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.6066B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +8.7469B |
| Stock buys — fee | +0.0131B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-2.9622B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +18.9459B |
| ETF sells — friction | +0.0284B |
| **Net ETF cash flow** | **-47.0750B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.725B | +0.205B | +8.31% |
| E1VFVN30 (BAL) | +7.497B | +8.037B | +0.540B | +7.20% |
| E1VFVN30 (BAL) | +0.134B | +0.132B | -0.002B | -1.62% |
| E1VFVN30 (BAL) | +2.129B | +2.095B | -0.034B | -1.62% |
| E1VFVN30 (BAL) | +0.514B | +0.495B | -0.019B | -3.79% |
| E1VFVN30 (BAL) | +2.166B | +2.103B | -0.063B | -2.92% |
| E1VFVN30 (BAL) | +0.537B | +0.524B | -0.013B | -2.43% |
| E1VFVN30 (BAL) | +2.460B | +2.419B | -0.041B | -1.67% |
| E1VFVN30 (BAL) | +1.146B | +1.122B | -0.024B | -2.08% |
| E1VFVN30 (BAL) | +0.507B | +0.500B | -0.007B | -1.29% |
| E1VFVN30 (BAL) | +2.076B | +2.058B | -0.018B | -0.87% |
| E1VFVN30 (BAL) | +0.630B | +0.626B | -0.004B | -0.56% |
| E1VFVN30 (BAL) | +2.634B | +2.600B | -0.034B | -1.29% |
| E1VFVN30 (BAL) | +0.960B | +1.019B | +0.059B | +6.14% |
| E1VFVN30 (VN30) | +25.000B | +26.800B | +1.800B | +7.20% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.962B |
| + ETF net cash flow + MTM | +3.455B |
| + Stock unrealized MTM | +2.725B (cost 2.520B → realized would be +0.205B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +8.7600B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +18.9175B |
| = Expected end cash (from transactions only) | -0.0372B |
| Actual end cash (from logs) | -0.0390B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0019B** |
| Actual end ETF balance (still in cash_etf) | +50.5301B |
| Open stock positions mark value | +2.7252B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.2162B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +11.3974B |
| Stock buys — fee | +0.0171B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-5.6167B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +21.6043B |
| ETF sells — friction | +0.0324B |
| **Net ETF cash flow** | **-44.4205B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.713B | +0.193B | +7.83% |
| VIC (BAL) | +2.654B | +2.650B | -0.004B | +0.00% |
| E1VFVN30 (BAL) | +5.032B | +5.426B | +0.394B | +7.84% |
| E1VFVN30 (BAL) | +0.134B | +0.133B | -0.001B | -1.03% |
| E1VFVN30 (BAL) | +2.129B | +2.107B | -0.022B | -1.03% |
| E1VFVN30 (BAL) | +0.514B | +0.498B | -0.017B | -3.22% |
| E1VFVN30 (BAL) | +2.166B | +2.116B | -0.051B | -2.34% |
| E1VFVN30 (BAL) | +0.537B | +0.527B | -0.010B | -1.85% |
| E1VFVN30 (BAL) | +2.460B | +2.434B | -0.027B | -1.09% |
| E1VFVN30 (BAL) | +1.146B | +1.128B | -0.017B | -1.50% |
| E1VFVN30 (BAL) | +0.507B | +0.503B | -0.004B | -0.70% |
| E1VFVN30 (BAL) | +2.076B | +2.071B | -0.006B | -0.28% |
| E1VFVN30 (BAL) | +0.630B | +0.630B | +0.000B | +0.03% |
| E1VFVN30 (BAL) | +2.634B | +2.616B | -0.018B | -0.70% |
| E1VFVN30 (BAL) | +0.960B | +1.025B | +0.065B | +6.77% |
| E1VFVN30 (VN30) | +25.000B | +26.959B | +1.959B | +7.84% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.617B |
| + ETF net cash flow + MTM | +3.752B |
| + Stock unrealized MTM | +5.364B (cost 5.174B → realized would be +0.189B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +11.4145B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +21.5719B |
| = Expected end cash (from transactions only) | -0.0372B |
| Actual end cash (from logs) | -0.0391B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0019B** |
| Actual end ETF balance (still in cash_etf) | +48.1723B |
| Open stock positions mark value | +5.3636B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.4969B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +11.3974B |
| Stock buys — fee | +0.0171B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-5.6167B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +21.6043B |
| ETF sells — friction | +0.0324B |
| **Net ETF cash flow** | **-44.4205B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.737B | +0.217B | +8.79% |
| VIC (BAL) | +2.654B | +2.733B | +0.078B | +3.10% |
| E1VFVN30 (BAL) | +5.032B | +5.452B | +0.420B | +8.35% |
| E1VFVN30 (BAL) | +0.134B | +0.133B | -0.001B | -0.56% |
| E1VFVN30 (BAL) | +2.129B | +2.117B | -0.012B | -0.56% |
| E1VFVN30 (BAL) | +0.514B | +0.500B | -0.014B | -2.75% |
| E1VFVN30 (BAL) | +2.166B | +2.126B | -0.041B | -1.87% |
| E1VFVN30 (BAL) | +0.537B | +0.529B | -0.007B | -1.38% |
| E1VFVN30 (BAL) | +2.460B | +2.445B | -0.015B | -0.61% |
| E1VFVN30 (BAL) | +1.146B | +1.134B | -0.012B | -1.03% |
| E1VFVN30 (BAL) | +0.507B | +0.505B | -0.001B | -0.22% |
| E1VFVN30 (BAL) | +2.076B | +2.081B | +0.004B | +0.20% |
| E1VFVN30 (BAL) | +0.630B | +0.633B | +0.003B | +0.51% |
| E1VFVN30 (BAL) | +2.634B | +2.628B | -0.006B | -0.22% |
| E1VFVN30 (BAL) | +0.960B | +1.030B | +0.070B | +7.28% |
| E1VFVN30 (VN30) | +25.000B | +27.088B | +2.088B | +8.35% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.617B |
| + ETF net cash flow + MTM | +3.982B |
| + Stock unrealized MTM | +5.470B (cost 5.174B → realized would be +0.296B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +11.4145B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +21.5719B |
| = Expected end cash (from transactions only) | -0.0372B |
| Actual end cash (from logs) | -0.0391B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0019B** |
| Actual end ETF balance (still in cash_etf) | +48.4030B |
| Open stock positions mark value | +5.4700B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.8339B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +11.3974B |
| Stock buys — fee | +0.0171B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-5.6167B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +21.6043B |
| ETF sells — friction | +0.0324B |
| **Net ETF cash flow** | **-44.4205B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.737B | +0.217B | +8.79% |
| VIC (BAL) | +2.654B | +2.733B | +0.078B | +3.10% |
| E1VFVN30 (BAL) | +5.032B | +5.452B | +0.420B | +8.35% |
| E1VFVN30 (BAL) | +0.134B | +0.133B | -0.001B | -0.56% |
| E1VFVN30 (BAL) | +2.129B | +2.117B | -0.012B | -0.56% |
| E1VFVN30 (BAL) | +0.514B | +0.500B | -0.014B | -2.75% |
| E1VFVN30 (BAL) | +2.166B | +2.126B | -0.041B | -1.87% |
| E1VFVN30 (BAL) | +0.537B | +0.529B | -0.007B | -1.38% |
| E1VFVN30 (BAL) | +2.460B | +2.445B | -0.015B | -0.61% |
| E1VFVN30 (BAL) | +1.146B | +1.134B | -0.012B | -1.03% |
| E1VFVN30 (BAL) | +0.507B | +0.505B | -0.001B | -0.22% |
| E1VFVN30 (BAL) | +2.076B | +2.081B | +0.004B | +0.20% |
| E1VFVN30 (BAL) | +0.630B | +0.633B | +0.003B | +0.51% |
| E1VFVN30 (BAL) | +2.634B | +2.628B | -0.006B | -0.22% |
| E1VFVN30 (BAL) | +0.960B | +1.030B | +0.070B | +7.28% |
| E1VFVN30 (VN30) | +25.000B | +27.088B | +2.088B | +8.35% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.617B |
| + ETF net cash flow + MTM | +3.982B |
| + Stock unrealized MTM | +5.470B (cost 5.174B → realized would be +0.296B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +11.4145B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +21.5719B |
| = Expected end cash (from transactions only) | -0.0372B |
| Actual end cash (from logs) | -0.0391B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0019B** |
| Actual end ETF balance (still in cash_etf) | +48.4030B |
| Open stock positions mark value | +5.4700B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.8339B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +11.3974B |
| Stock buys — fee | +0.0171B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-5.6167B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +21.6043B |
| ETF sells — friction | +0.0324B |
| **Net ETF cash flow** | **-44.4205B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.737B | +0.217B | +8.79% |
| VIC (BAL) | +2.654B | +2.733B | +0.078B | +3.10% |
| E1VFVN30 (BAL) | +5.032B | +5.452B | +0.420B | +8.35% |
| E1VFVN30 (BAL) | +0.134B | +0.133B | -0.001B | -0.56% |
| E1VFVN30 (BAL) | +2.129B | +2.117B | -0.012B | -0.56% |
| E1VFVN30 (BAL) | +0.514B | +0.500B | -0.014B | -2.75% |
| E1VFVN30 (BAL) | +2.166B | +2.126B | -0.041B | -1.87% |
| E1VFVN30 (BAL) | +0.537B | +0.529B | -0.007B | -1.38% |
| E1VFVN30 (BAL) | +2.460B | +2.445B | -0.015B | -0.61% |
| E1VFVN30 (BAL) | +1.146B | +1.134B | -0.012B | -1.03% |
| E1VFVN30 (BAL) | +0.507B | +0.505B | -0.001B | -0.22% |
| E1VFVN30 (BAL) | +2.076B | +2.081B | +0.004B | +0.20% |
| E1VFVN30 (BAL) | +0.630B | +0.633B | +0.003B | +0.51% |
| E1VFVN30 (BAL) | +2.634B | +2.628B | -0.006B | -0.22% |
| E1VFVN30 (BAL) | +0.960B | +1.030B | +0.070B | +7.28% |
| E1VFVN30 (VN30) | +25.000B | +27.088B | +2.088B | +8.35% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.617B |
| + ETF net cash flow + MTM | +3.982B |
| + Stock unrealized MTM | +5.470B (cost 5.174B → realized would be +0.296B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +11.4145B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +21.5719B |
| = Expected end cash (from transactions only) | -0.0372B |
| Actual end cash (from logs) | -0.0391B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0019B** |
| Actual end ETF balance (still in cash_etf) | +48.4030B |
| Open stock positions mark value | +5.4700B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.8339B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +11.3974B |
| Stock buys — fee | +0.0171B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-5.6167B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +21.6043B |
| ETF sells — friction | +0.0324B |
| **Net ETF cash flow** | **-44.4205B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.737B | +0.217B | +8.79% |
| VIC (BAL) | +2.654B | +2.733B | +0.078B | +3.10% |
| E1VFVN30 (BAL) | +5.032B | +5.452B | +0.420B | +8.35% |
| E1VFVN30 (BAL) | +0.134B | +0.133B | -0.001B | -0.56% |
| E1VFVN30 (BAL) | +2.129B | +2.117B | -0.012B | -0.56% |
| E1VFVN30 (BAL) | +0.514B | +0.500B | -0.014B | -2.75% |
| E1VFVN30 (BAL) | +2.166B | +2.126B | -0.041B | -1.87% |
| E1VFVN30 (BAL) | +0.537B | +0.529B | -0.007B | -1.38% |
| E1VFVN30 (BAL) | +2.460B | +2.445B | -0.015B | -0.61% |
| E1VFVN30 (BAL) | +1.146B | +1.134B | -0.012B | -1.03% |
| E1VFVN30 (BAL) | +0.507B | +0.505B | -0.001B | -0.22% |
| E1VFVN30 (BAL) | +2.076B | +2.081B | +0.004B | +0.20% |
| E1VFVN30 (BAL) | +0.630B | +0.633B | +0.003B | +0.51% |
| E1VFVN30 (BAL) | +2.634B | +2.628B | -0.006B | -0.22% |
| E1VFVN30 (BAL) | +0.960B | +1.030B | +0.070B | +7.28% |
| E1VFVN30 (VN30) | +25.000B | +27.088B | +2.088B | +8.35% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.617B |
| + ETF net cash flow + MTM | +3.982B |
| + Stock unrealized MTM | +5.470B (cost 5.174B → realized would be +0.296B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +11.4145B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +21.5719B |
| = Expected end cash (from transactions only) | -0.0372B |
| Actual end cash (from logs) | -0.0391B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0019B** |
| Actual end ETF balance (still in cash_etf) | +48.4030B |
| Open stock positions mark value | +5.4700B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.8339B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +11.3974B |
| Stock buys — fee | +0.0171B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-5.6167B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +21.6043B |
| ETF sells — friction | +0.0324B |
| **Net ETF cash flow** | **-44.4205B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.765B | +0.245B | +9.90% |
| VIC (BAL) | +2.654B | +2.831B | +0.177B | +6.82% |
| E1VFVN30 (BAL) | +5.032B | +5.387B | +0.355B | +7.05% |
| E1VFVN30 (BAL) | +0.134B | +0.132B | -0.002B | -1.76% |
| E1VFVN30 (BAL) | +2.129B | +2.092B | -0.037B | -1.76% |
| E1VFVN30 (BAL) | +0.514B | +0.494B | -0.020B | -3.93% |
| E1VFVN30 (BAL) | +2.166B | +2.100B | -0.066B | -3.05% |
| E1VFVN30 (BAL) | +0.537B | +0.523B | -0.014B | -2.57% |
| E1VFVN30 (BAL) | +2.460B | +2.416B | -0.045B | -1.81% |
| E1VFVN30 (BAL) | +1.146B | +1.120B | -0.025B | -2.22% |
| E1VFVN30 (BAL) | +0.507B | +0.499B | -0.007B | -1.43% |
| E1VFVN30 (BAL) | +2.076B | +2.055B | -0.021B | -1.01% |
| E1VFVN30 (BAL) | +0.630B | +0.626B | -0.004B | -0.70% |
| E1VFVN30 (BAL) | +2.634B | +2.596B | -0.038B | -1.43% |
| E1VFVN30 (BAL) | +0.960B | +1.018B | +0.057B | +5.98% |
| E1VFVN30 (VN30) | +25.000B | +26.762B | +1.762B | +7.05% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.617B |
| + ETF net cash flow + MTM | +3.399B |
| + Stock unrealized MTM | +5.597B (cost 5.174B → realized would be +0.422B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +11.4145B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +21.5719B |
| = Expected end cash (from transactions only) | -0.0372B |
| Actual end cash (from logs) | -0.0391B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0019B** |
| Actual end ETF balance (still in cash_etf) | +47.8195B |
| Open stock positions mark value | +5.5965B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.3769B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +11.3974B |
| Stock buys — fee | +0.0171B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-5.6167B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +21.6043B |
| ETF sells — friction | +0.0324B |
| **Net ETF cash flow** | **-44.4205B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.769B | +0.249B | +10.06% |
| VIC (BAL) | +2.654B | +2.965B | +0.311B | +11.88% |
| E1VFVN30 (BAL) | +5.032B | +5.402B | +0.370B | +7.35% |
| E1VFVN30 (BAL) | +0.134B | +0.132B | -0.002B | -1.48% |
| E1VFVN30 (BAL) | +2.129B | +2.098B | -0.031B | -1.48% |
| E1VFVN30 (BAL) | +0.514B | +0.495B | -0.019B | -3.65% |
| E1VFVN30 (BAL) | +2.166B | +2.106B | -0.060B | -2.78% |
| E1VFVN30 (BAL) | +0.537B | +0.524B | -0.012B | -2.29% |
| E1VFVN30 (BAL) | +2.460B | +2.423B | -0.038B | -1.53% |
| E1VFVN30 (BAL) | +1.146B | +1.123B | -0.022B | -1.94% |
| E1VFVN30 (BAL) | +0.507B | +0.501B | -0.006B | -1.15% |
| E1VFVN30 (BAL) | +2.076B | +2.061B | -0.015B | -0.73% |
| E1VFVN30 (BAL) | +0.630B | +0.627B | -0.003B | -0.42% |
| E1VFVN30 (BAL) | +2.634B | +2.604B | -0.030B | -1.15% |
| E1VFVN30 (BAL) | +0.960B | +1.020B | +0.060B | +6.29% |
| E1VFVN30 (VN30) | +25.000B | +26.838B | +1.838B | +7.35% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.617B |
| + ETF net cash flow + MTM | +3.535B |
| + Stock unrealized MTM | +5.735B (cost 5.174B → realized would be +0.560B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +11.4145B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +21.5719B |
| = Expected end cash (from transactions only) | -0.0372B |
| Actual end cash (from logs) | -0.0391B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0020B** |
| Actual end ETF balance (still in cash_etf) | +47.9552B |
| Open stock positions mark value | +5.7349B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.6509B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +11.3974B |
| Stock buys — fee | +0.0171B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-5.6166B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +21.6043B |
| ETF sells — friction | +0.0324B |
| **Net ETF cash flow** | **-44.4205B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.675B | +0.155B | +6.31% |
| VIC (BAL) | +2.654B | +2.837B | +0.182B | +7.03% |
| E1VFVN30 (BAL) | +5.032B | +5.411B | +0.379B | +7.53% |
| E1VFVN30 (BAL) | +0.134B | +0.132B | -0.002B | -1.31% |
| E1VFVN30 (BAL) | +2.129B | +2.101B | -0.028B | -1.31% |
| E1VFVN30 (BAL) | +0.514B | +0.496B | -0.018B | -3.49% |
| E1VFVN30 (BAL) | +2.166B | +2.110B | -0.057B | -2.61% |
| E1VFVN30 (BAL) | +0.537B | +0.525B | -0.011B | -2.13% |
| E1VFVN30 (BAL) | +2.460B | +2.427B | -0.034B | -1.37% |
| E1VFVN30 (BAL) | +1.146B | +1.125B | -0.020B | -1.78% |
| E1VFVN30 (BAL) | +0.507B | +0.502B | -0.005B | -0.98% |
| E1VFVN30 (BAL) | +2.076B | +2.065B | -0.012B | -0.56% |
| E1VFVN30 (BAL) | +0.630B | +0.628B | -0.002B | -0.25% |
| E1VFVN30 (BAL) | +2.634B | +2.608B | -0.026B | -0.98% |
| E1VFVN30 (BAL) | +0.960B | +1.022B | +0.062B | +6.47% |
| E1VFVN30 (VN30) | +25.000B | +26.883B | +1.883B | +7.53% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.617B |
| + ETF net cash flow + MTM | +3.616B |
| + Stock unrealized MTM | +5.512B (cost 5.174B → realized would be +0.337B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +11.4145B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +21.5719B |
| = Expected end cash (from transactions only) | -0.0372B |
| Actual end cash (from logs) | -0.0391B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0020B** |
| Actual end ETF balance (still in cash_etf) | +48.0366B |
| Open stock positions mark value | +5.5118B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.5093B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +11.3974B |
| Stock buys — fee | +0.0171B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-5.6166B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +21.6043B |
| ETF sells — friction | +0.0324B |
| **Net ETF cash flow** | **-44.4205B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.591B | +0.071B | +2.97% |
| VIC (BAL) | +2.654B | +2.890B | +0.236B | +9.04% |
| E1VFVN30 (BAL) | +5.032B | +5.388B | +0.356B | +7.08% |
| E1VFVN30 (BAL) | +0.134B | +0.132B | -0.002B | -1.73% |
| E1VFVN30 (BAL) | +2.129B | +2.093B | -0.037B | -1.73% |
| E1VFVN30 (BAL) | +0.514B | +0.494B | -0.020B | -3.90% |
| E1VFVN30 (BAL) | +2.166B | +2.101B | -0.066B | -3.03% |
| E1VFVN30 (BAL) | +0.537B | +0.523B | -0.014B | -2.54% |
| E1VFVN30 (BAL) | +2.460B | +2.416B | -0.044B | -1.78% |
| E1VFVN30 (BAL) | +1.146B | +1.120B | -0.025B | -2.19% |
| E1VFVN30 (BAL) | +0.507B | +0.500B | -0.007B | -1.40% |
| E1VFVN30 (BAL) | +2.076B | +2.056B | -0.020B | -0.98% |
| E1VFVN30 (BAL) | +0.630B | +0.626B | -0.004B | -0.68% |
| E1VFVN30 (BAL) | +2.634B | +2.597B | -0.037B | -1.40% |
| E1VFVN30 (BAL) | +0.960B | +1.018B | +0.058B | +6.02% |
| E1VFVN30 (VN30) | +25.000B | +26.769B | +1.769B | +7.08% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.617B |
| + ETF net cash flow + MTM | +3.413B |
| + Stock unrealized MTM | +5.481B (cost 5.174B → realized would be +0.307B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +11.4145B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +21.5719B |
| = Expected end cash (from transactions only) | -0.0372B |
| Actual end cash (from logs) | -0.0391B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0020B** |
| Actual end ETF balance (still in cash_etf) | +47.8331B |
| Open stock positions mark value | +5.4811B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.2750B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +11.3974B |
| Stock buys — fee | +0.0171B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-5.6166B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +21.6043B |
| ETF sells — friction | +0.0324B |
| **Net ETF cash flow** | **-44.4205B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.595B | +0.075B | +3.15% |
| VIC (BAL) | +2.654B | +2.868B | +0.214B | +8.21% |
| E1VFVN30 (BAL) | +5.032B | +5.410B | +0.378B | +7.50% |
| E1VFVN30 (BAL) | +0.134B | +0.132B | -0.002B | -1.34% |
| E1VFVN30 (BAL) | +2.129B | +2.101B | -0.028B | -1.34% |
| E1VFVN30 (BAL) | +0.514B | +0.496B | -0.018B | -3.52% |
| E1VFVN30 (BAL) | +2.166B | +2.109B | -0.057B | -2.64% |
| E1VFVN30 (BAL) | +0.537B | +0.525B | -0.012B | -2.16% |
| E1VFVN30 (BAL) | +2.460B | +2.426B | -0.034B | -1.39% |
| E1VFVN30 (BAL) | +1.146B | +1.125B | -0.021B | -1.80% |
| E1VFVN30 (BAL) | +0.507B | +0.502B | -0.005B | -1.01% |
| E1VFVN30 (BAL) | +2.076B | +2.064B | -0.012B | -0.59% |
| E1VFVN30 (BAL) | +0.630B | +0.628B | -0.002B | -0.28% |
| E1VFVN30 (BAL) | +2.634B | +2.607B | -0.027B | -1.01% |
| E1VFVN30 (BAL) | +0.960B | +1.022B | +0.062B | +6.44% |
| E1VFVN30 (VN30) | +25.000B | +26.876B | +1.876B | +7.50% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.617B |
| + ETF net cash flow + MTM | +3.603B |
| + Stock unrealized MTM | +5.464B (cost 5.174B → realized would be +0.289B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +11.4145B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +21.5719B |
| = Expected end cash (from transactions only) | -0.0372B |
| Actual end cash (from logs) | -0.0392B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0020B** |
| Actual end ETF balance (still in cash_etf) | +48.0231B |
| Open stock positions mark value | +5.4635B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.4474B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +11.3974B |
| Stock buys — fee | +0.0171B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-5.6166B** |
| ETF buys — share cost | +65.8936B |
| ETF buys — friction | +0.0988B |
| ETF sells — gross | +21.6043B |
| ETF sells — friction | +0.0324B |
| **Net ETF cash flow** | **-44.4205B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.715B | +0.195B | +7.89% |
| VIC (BAL) | +2.654B | +2.868B | +0.214B | +8.21% |
| E1VFVN30 (BAL) | +5.032B | +5.419B | +0.387B | +7.69% |
| E1VFVN30 (BAL) | +0.134B | +0.132B | -0.002B | -1.17% |
| E1VFVN30 (BAL) | +2.129B | +2.104B | -0.025B | -1.17% |
| E1VFVN30 (BAL) | +0.514B | +0.497B | -0.017B | -3.35% |
| E1VFVN30 (BAL) | +2.166B | +2.113B | -0.054B | -2.48% |
| E1VFVN30 (BAL) | +0.537B | +0.526B | -0.011B | -1.99% |
| E1VFVN30 (BAL) | +2.460B | +2.430B | -0.030B | -1.23% |
| E1VFVN30 (BAL) | +1.146B | +1.127B | -0.019B | -1.64% |
| E1VFVN30 (BAL) | +0.507B | +0.502B | -0.004B | -0.84% |
| E1VFVN30 (BAL) | +2.076B | +2.068B | -0.009B | -0.42% |
| E1VFVN30 (BAL) | +0.630B | +0.629B | -0.001B | -0.11% |
| E1VFVN30 (BAL) | +2.634B | +2.612B | -0.022B | -0.84% |
| E1VFVN30 (BAL) | +0.960B | +1.024B | +0.064B | +6.62% |
| E1VFVN30 (VN30) | +25.000B | +26.921B | +1.921B | +7.69% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.617B |
| + ETF net cash flow + MTM | +3.684B |
| + Stock unrealized MTM | +5.583B (cost 5.174B → realized would be +0.408B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +11.4145B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +65.9924B |
| + ETF sells (sell_amount - fee in) | +21.5719B |
| = Expected end cash (from transactions only) | -0.0372B |
| Actual end cash (from logs) | -0.0392B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0020B** |
| Actual end ETF balance (still in cash_etf) | +48.1045B |
| Open stock positions mark value | +5.5829B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.6482B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0088B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-6.2290B** |
| ETF buys — share cost | +67.9050B |
| ETF buys — friction | +0.1019B |
| ETF sells — gross | +24.2320B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-43.8112B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.635B | +0.115B | +4.73% |
| VIC (BAL) | +2.654B | +2.817B | +0.163B | +6.29% |
| E1VFVN30 (BAL) | +2.550B | +2.699B | +0.149B | +5.86% |
| E1VFVN30 (BAL) | +0.134B | +0.130B | -0.004B | -2.84% |
| E1VFVN30 (BAL) | +2.129B | +2.069B | -0.061B | -2.84% |
| E1VFVN30 (BAL) | +0.514B | +0.489B | -0.026B | -4.99% |
| E1VFVN30 (BAL) | +2.166B | +2.077B | -0.089B | -4.13% |
| E1VFVN30 (BAL) | +0.537B | +0.517B | -0.020B | -3.65% |
| E1VFVN30 (BAL) | +2.460B | +2.389B | -0.071B | -2.90% |
| E1VFVN30 (BAL) | +1.146B | +1.108B | -0.038B | -3.30% |
| E1VFVN30 (BAL) | +0.507B | +0.494B | -0.013B | -2.52% |
| E1VFVN30 (BAL) | +2.076B | +2.033B | -0.044B | -2.11% |
| E1VFVN30 (BAL) | +0.630B | +0.619B | -0.011B | -1.80% |
| E1VFVN30 (BAL) | +2.634B | +2.568B | -0.066B | -2.52% |
| E1VFVN30 (BAL) | +0.960B | +1.006B | +0.046B | +4.81% |
| E1VFVN30 (BAL) | +2.011B | +2.011B | +0.000B | +0.00% |
| E1VFVN30 (VN30) | +25.000B | +26.466B | +1.466B | +5.86% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -6.229B |
| + ETF net cash flow + MTM | +2.863B |
| + Stock unrealized MTM | +5.452B (cost 5.174B → realized would be +0.278B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0268B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +68.0069B |
| + ETF sells (sell_amount - fee in) | +24.1957B |
| = Expected end cash (from transactions only) | -0.0402B |
| Actual end cash (from logs) | -0.0422B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0020B** |
| Actual end ETF balance (still in cash_etf) | +46.6740B |
| Open stock positions mark value | +5.4523B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.6956B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0088B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-6.2290B** |
| ETF buys — share cost | +67.9050B |
| ETF buys — friction | +0.1019B |
| ETF sells — gross | +24.2320B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-43.8112B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.635B | +0.115B | +4.73% |
| VIC (BAL) | +2.654B | +2.817B | +0.163B | +6.29% |
| E1VFVN30 (BAL) | +2.550B | +2.699B | +0.149B | +5.86% |
| E1VFVN30 (BAL) | +0.134B | +0.130B | -0.004B | -2.84% |
| E1VFVN30 (BAL) | +2.129B | +2.069B | -0.061B | -2.84% |
| E1VFVN30 (BAL) | +0.514B | +0.489B | -0.026B | -4.99% |
| E1VFVN30 (BAL) | +2.166B | +2.077B | -0.089B | -4.13% |
| E1VFVN30 (BAL) | +0.537B | +0.517B | -0.020B | -3.65% |
| E1VFVN30 (BAL) | +2.460B | +2.389B | -0.071B | -2.90% |
| E1VFVN30 (BAL) | +1.146B | +1.108B | -0.038B | -3.30% |
| E1VFVN30 (BAL) | +0.507B | +0.494B | -0.013B | -2.52% |
| E1VFVN30 (BAL) | +2.076B | +2.033B | -0.044B | -2.11% |
| E1VFVN30 (BAL) | +0.630B | +0.619B | -0.011B | -1.80% |
| E1VFVN30 (BAL) | +2.634B | +2.568B | -0.066B | -2.52% |
| E1VFVN30 (BAL) | +0.960B | +1.006B | +0.046B | +4.81% |
| E1VFVN30 (BAL) | +2.011B | +2.011B | +0.000B | +0.00% |
| E1VFVN30 (VN30) | +25.000B | +26.466B | +1.466B | +5.86% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -6.229B |
| + ETF net cash flow + MTM | +2.863B |
| + Stock unrealized MTM | +5.452B (cost 5.174B → realized would be +0.278B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0268B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +68.0069B |
| + ETF sells (sell_amount - fee in) | +24.1957B |
| = Expected end cash (from transactions only) | -0.0402B |
| Actual end cash (from logs) | -0.0422B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0020B** |
| Actual end ETF balance (still in cash_etf) | +46.6740B |
| Open stock positions mark value | +5.4523B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.6956B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0088B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-6.2290B** |
| ETF buys — share cost | +67.9051B |
| ETF buys — friction | +0.1019B |
| ETF sells — gross | +24.2322B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-43.8112B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.698B | +0.178B | +7.24% |
| VIC (BAL) | +2.654B | +2.794B | +0.140B | +5.42% |
| E1VFVN30 (BAL) | +2.550B | +2.711B | +0.161B | +6.32% |
| E1VFVN30 (BAL) | +0.134B | +0.131B | -0.003B | -2.43% |
| E1VFVN30 (BAL) | +2.129B | +2.078B | -0.052B | -2.43% |
| E1VFVN30 (BAL) | +0.514B | +0.491B | -0.024B | -4.58% |
| E1VFVN30 (BAL) | +2.166B | +2.086B | -0.080B | -3.71% |
| E1VFVN30 (BAL) | +0.537B | +0.519B | -0.017B | -3.23% |
| E1VFVN30 (BAL) | +2.460B | +2.399B | -0.061B | -2.48% |
| E1VFVN30 (BAL) | +1.146B | +1.113B | -0.033B | -2.89% |
| E1VFVN30 (BAL) | +0.507B | +0.496B | -0.011B | -2.10% |
| E1VFVN30 (BAL) | +2.076B | +2.041B | -0.035B | -1.69% |
| E1VFVN30 (BAL) | +0.630B | +0.621B | -0.009B | -1.38% |
| E1VFVN30 (BAL) | +2.634B | +2.579B | -0.055B | -2.10% |
| E1VFVN30 (BAL) | +0.960B | +1.011B | +0.051B | +5.26% |
| E1VFVN30 (BAL) | +2.012B | +2.020B | +0.009B | +0.43% |
| E1VFVN30 (VN30) | +25.000B | +26.580B | +1.580B | +6.32% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -6.229B |
| + ETF net cash flow + MTM | +3.064B |
| + Stock unrealized MTM | +5.493B (cost 5.174B → realized would be +0.318B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0268B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +68.0070B |
| + ETF sells (sell_amount - fee in) | +24.1958B |
| = Expected end cash (from transactions only) | -0.0402B |
| Actual end cash (from logs) | -0.0422B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0021B** |
| Actual end ETF balance (still in cash_etf) | +46.8749B |
| Open stock positions mark value | +5.4925B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.9854B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0088B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +5.8153B |
| Stock sells — fee+tax | +0.0174B |
| **Net stock realized P&L** | **-6.2290B** |
| ETF buys — share cost | +67.9051B |
| ETF buys — friction | +0.1019B |
| ETF sells — gross | +24.2322B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-43.8112B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.743B | +0.223B | +9.00% |
| VIC (BAL) | +2.654B | +2.793B | +0.138B | +5.37% |
| E1VFVN30 (BAL) | +2.550B | +2.711B | +0.161B | +6.32% |
| E1VFVN30 (BAL) | +0.134B | +0.131B | -0.003B | -2.43% |
| E1VFVN30 (BAL) | +2.129B | +2.078B | -0.052B | -2.43% |
| E1VFVN30 (BAL) | +0.514B | +0.491B | -0.024B | -4.58% |
| E1VFVN30 (BAL) | +2.166B | +2.086B | -0.080B | -3.71% |
| E1VFVN30 (BAL) | +0.537B | +0.519B | -0.017B | -3.23% |
| E1VFVN30 (BAL) | +2.460B | +2.399B | -0.061B | -2.48% |
| E1VFVN30 (BAL) | +1.146B | +1.113B | -0.033B | -2.89% |
| E1VFVN30 (BAL) | +0.507B | +0.496B | -0.011B | -2.10% |
| E1VFVN30 (BAL) | +2.076B | +2.041B | -0.035B | -1.69% |
| E1VFVN30 (BAL) | +0.630B | +0.621B | -0.009B | -1.38% |
| E1VFVN30 (BAL) | +2.634B | +2.579B | -0.055B | -2.10% |
| E1VFVN30 (BAL) | +0.960B | +1.011B | +0.051B | +5.26% |
| E1VFVN30 (BAL) | +2.012B | +2.020B | +0.009B | +0.43% |
| E1VFVN30 (VN30) | +25.000B | +26.580B | +1.580B | +6.32% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -6.229B |
| + ETF net cash flow + MTM | +3.064B |
| + Stock unrealized MTM | +5.536B (cost 5.174B → realized would be +0.361B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0268B |
| + Stock sells (sell_amount - fee in) | +5.7978B |
| - ETF buys (buy_amount + fee out) | +68.0070B |
| + ETF sells (sell_amount - fee in) | +24.1958B |
| = Expected end cash (from transactions only) | -0.0402B |
| Actual end cash (from logs) | -0.0423B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0021B** |
| Actual end ETF balance (still in cash_etf) | +46.8749B |
| Open stock positions mark value | +5.5356B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.9911B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0088B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4353B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6105B** |
| ETF buys — share cost | +68.5206B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2322B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4276B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.791B | +0.271B | +10.94% |
| VIC (BAL) | +2.654B | +2.793B | +0.138B | +5.37% |
| E1VFVN30 (BAL) | +2.550B | +2.738B | +0.188B | +7.38% |
| E1VFVN30 (BAL) | +0.134B | +0.132B | -0.002B | -1.45% |
| E1VFVN30 (BAL) | +2.129B | +2.098B | -0.031B | -1.45% |
| E1VFVN30 (BAL) | +0.514B | +0.496B | -0.019B | -3.63% |
| E1VFVN30 (BAL) | +2.166B | +2.107B | -0.060B | -2.75% |
| E1VFVN30 (BAL) | +0.537B | +0.524B | -0.012B | -2.27% |
| E1VFVN30 (BAL) | +2.460B | +2.423B | -0.037B | -1.50% |
| E1VFVN30 (BAL) | +1.146B | +1.124B | -0.022B | -1.91% |
| E1VFVN30 (BAL) | +0.507B | +0.501B | -0.006B | -1.12% |
| E1VFVN30 (BAL) | +2.076B | +2.062B | -0.015B | -0.70% |
| E1VFVN30 (BAL) | +0.630B | +0.628B | -0.002B | -0.39% |
| E1VFVN30 (BAL) | +2.634B | +2.605B | -0.029B | -1.12% |
| E1VFVN30 (BAL) | +0.960B | +1.021B | +0.061B | +6.32% |
| E1VFVN30 (BAL) | +2.012B | +2.040B | +0.029B | +1.43% |
| E1VFVN30 (BAL) | +0.615B | +0.615B | +0.000B | +0.00% |
| E1VFVN30 (VN30) | +25.000B | +26.845B | +1.845B | +7.38% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.610B |
| + ETF net cash flow + MTM | +3.532B |
| + Stock unrealized MTM | +5.584B (cost 5.174B → realized would be +0.410B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0268B |
| + Stock sells (sell_amount - fee in) | +6.4163B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1958B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0402B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0021B** |
| Actual end ETF balance (still in cash_etf) | +47.9591B |
| Open stock positions mark value | +5.5843B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.5032B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0088B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4353B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6105B** |
| ETF buys — share cost | +68.5206B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2322B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4276B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.783B | +0.263B | +10.58% |
| VIC (BAL) | +2.654B | +2.793B | +0.138B | +5.37% |
| E1VFVN30 (BAL) | +2.550B | +2.750B | +0.200B | +7.84% |
| E1VFVN30 (BAL) | +0.134B | +0.133B | -0.001B | -1.03% |
| E1VFVN30 (BAL) | +2.129B | +2.107B | -0.022B | -1.03% |
| E1VFVN30 (BAL) | +0.514B | +0.498B | -0.017B | -3.22% |
| E1VFVN30 (BAL) | +2.166B | +2.116B | -0.051B | -2.34% |
| E1VFVN30 (BAL) | +0.537B | +0.527B | -0.010B | -1.85% |
| E1VFVN30 (BAL) | +2.460B | +2.434B | -0.027B | -1.09% |
| E1VFVN30 (BAL) | +1.146B | +1.128B | -0.017B | -1.50% |
| E1VFVN30 (BAL) | +0.507B | +0.503B | -0.004B | -0.70% |
| E1VFVN30 (BAL) | +2.076B | +2.071B | -0.006B | -0.28% |
| E1VFVN30 (BAL) | +0.630B | +0.630B | +0.000B | +0.03% |
| E1VFVN30 (BAL) | +2.634B | +2.616B | -0.018B | -0.70% |
| E1VFVN30 (BAL) | +0.960B | +1.025B | +0.065B | +6.77% |
| E1VFVN30 (BAL) | +2.012B | +2.049B | +0.038B | +1.87% |
| E1VFVN30 (BAL) | +0.615B | +0.618B | +0.003B | +0.42% |
| E1VFVN30 (VN30) | +25.000B | +26.959B | +1.959B | +7.84% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.610B |
| + ETF net cash flow + MTM | +3.735B |
| + Stock unrealized MTM | +5.575B (cost 5.174B → realized would be +0.401B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0268B |
| + Stock sells (sell_amount - fee in) | +6.4163B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1958B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0402B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0021B** |
| Actual end ETF balance (still in cash_etf) | +48.1626B |
| Open stock positions mark value | +5.5754B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.6978B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0088B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4353B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6105B** |
| ETF buys — share cost | +68.5206B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2322B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4276B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.663B | +0.143B | +5.84% |
| VIC (BAL) | +2.654B | +2.721B | +0.067B | +2.66% |
| E1VFVN30 (BAL) | +2.550B | +2.702B | +0.153B | +5.98% |
| E1VFVN30 (BAL) | +0.134B | +0.130B | -0.004B | -2.73% |
| E1VFVN30 (BAL) | +2.129B | +2.071B | -0.058B | -2.73% |
| E1VFVN30 (BAL) | +0.514B | +0.489B | -0.025B | -4.88% |
| E1VFVN30 (BAL) | +2.166B | +2.079B | -0.087B | -4.02% |
| E1VFVN30 (BAL) | +0.537B | +0.518B | -0.019B | -3.54% |
| E1VFVN30 (BAL) | +2.460B | +2.392B | -0.069B | -2.79% |
| E1VFVN30 (BAL) | +1.146B | +1.109B | -0.037B | -3.19% |
| E1VFVN30 (BAL) | +0.507B | +0.494B | -0.012B | -2.41% |
| E1VFVN30 (BAL) | +2.076B | +2.035B | -0.041B | -1.99% |
| E1VFVN30 (BAL) | +0.630B | +0.619B | -0.011B | -1.69% |
| E1VFVN30 (BAL) | +2.634B | +2.571B | -0.063B | -2.41% |
| E1VFVN30 (BAL) | +0.960B | +1.008B | +0.047B | +4.93% |
| E1VFVN30 (BAL) | +2.012B | +2.014B | +0.002B | +0.11% |
| E1VFVN30 (BAL) | +0.615B | +0.607B | -0.008B | -1.30% |
| E1VFVN30 (VN30) | +25.000B | +26.496B | +1.496B | +5.98% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.610B |
| + ETF net cash flow + MTM | +2.907B |
| + Stock unrealized MTM | +5.384B (cost 5.174B → realized would be +0.210B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0268B |
| + Stock sells (sell_amount - fee in) | +6.4163B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1958B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0402B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0021B** |
| Actual end ETF balance (still in cash_etf) | +47.3350B |
| Open stock positions mark value | +5.3842B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.6790B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0088B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4353B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6105B** |
| ETF buys — share cost | +68.5206B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2322B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4276B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.637B | +0.117B | +4.78% |
| VIC (BAL) | +2.654B | +2.823B | +0.169B | +6.51% |
| E1VFVN30 (BAL) | +2.550B | +2.726B | +0.177B | +6.93% |
| E1VFVN30 (BAL) | +0.134B | +0.131B | -0.003B | -1.87% |
| E1VFVN30 (BAL) | +2.129B | +2.090B | -0.040B | -1.87% |
| E1VFVN30 (BAL) | +0.514B | +0.493B | -0.021B | -4.03% |
| E1VFVN30 (BAL) | +2.166B | +2.098B | -0.069B | -3.16% |
| E1VFVN30 (BAL) | +0.537B | +0.522B | -0.014B | -2.68% |
| E1VFVN30 (BAL) | +2.460B | +2.413B | -0.047B | -1.92% |
| E1VFVN30 (BAL) | +1.146B | +1.119B | -0.027B | -2.33% |
| E1VFVN30 (BAL) | +0.507B | +0.499B | -0.008B | -1.54% |
| E1VFVN30 (BAL) | +2.076B | +2.053B | -0.023B | -1.12% |
| E1VFVN30 (BAL) | +0.630B | +0.625B | -0.005B | -0.82% |
| E1VFVN30 (BAL) | +2.634B | +2.593B | -0.041B | -1.54% |
| E1VFVN30 (BAL) | +0.960B | +1.016B | +0.056B | +5.86% |
| E1VFVN30 (BAL) | +2.012B | +2.032B | +0.020B | +1.00% |
| E1VFVN30 (BAL) | +0.615B | +0.613B | -0.003B | -0.42% |
| E1VFVN30 (VN30) | +25.000B | +26.731B | +1.731B | +6.93% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.610B |
| + ETF net cash flow + MTM | +3.328B |
| + Stock unrealized MTM | +5.460B (cost 5.174B → realized would be +0.285B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0268B |
| + Stock sells (sell_amount - fee in) | +6.4163B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1958B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0402B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0021B** |
| Actual end ETF balance (still in cash_etf) | +47.7556B |
| Open stock positions mark value | +5.4595B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.1749B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0088B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4353B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6105B** |
| ETF buys — share cost | +68.5206B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2322B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4276B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.703B | +0.183B | +7.42% |
| VIC (BAL) | +2.654B | +2.733B | +0.078B | +3.10% |
| E1VFVN30 (BAL) | +2.550B | +2.725B | +0.175B | +6.87% |
| E1VFVN30 (BAL) | +0.134B | +0.131B | -0.003B | -1.92% |
| E1VFVN30 (BAL) | +2.129B | +2.088B | -0.041B | -1.92% |
| E1VFVN30 (BAL) | +0.514B | +0.493B | -0.021B | -4.09% |
| E1VFVN30 (BAL) | +2.166B | +2.097B | -0.070B | -3.22% |
| E1VFVN30 (BAL) | +0.537B | +0.522B | -0.015B | -2.74% |
| E1VFVN30 (BAL) | +2.460B | +2.412B | -0.049B | -1.98% |
| E1VFVN30 (BAL) | +1.146B | +1.118B | -0.027B | -2.39% |
| E1VFVN30 (BAL) | +0.507B | +0.499B | -0.008B | -1.59% |
| E1VFVN30 (BAL) | +2.076B | +2.052B | -0.024B | -1.18% |
| E1VFVN30 (BAL) | +0.630B | +0.624B | -0.006B | -0.87% |
| E1VFVN30 (BAL) | +2.634B | +2.592B | -0.042B | -1.59% |
| E1VFVN30 (BAL) | +0.960B | +1.016B | +0.056B | +5.80% |
| E1VFVN30 (BAL) | +2.012B | +2.031B | +0.019B | +0.95% |
| E1VFVN30 (BAL) | +0.615B | +0.612B | -0.003B | -0.48% |
| E1VFVN30 (VN30) | +25.000B | +26.716B | +1.716B | +6.87% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.610B |
| + ETF net cash flow + MTM | +3.301B |
| + Stock unrealized MTM | +5.436B (cost 5.174B → realized would be +0.261B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0268B |
| + Stock sells (sell_amount - fee in) | +6.4163B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1958B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0402B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0022B** |
| Actual end ETF balance (still in cash_etf) | +47.7285B |
| Open stock positions mark value | +5.4356B |
| = **Final NAV (cash + ETF + open stocks)** | **+53.1238B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0088B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4353B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6105B** |
| ETF buys — share cost | +68.5206B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2322B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4276B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.734B | +0.214B | +8.65% |
| VIC (BAL) | +2.654B | +2.663B | +0.009B | +0.48% |
| E1VFVN30 (BAL) | +2.550B | +2.705B | +0.156B | +6.11% |
| E1VFVN30 (BAL) | +0.134B | +0.130B | -0.004B | -2.62% |
| E1VFVN30 (BAL) | +2.129B | +2.074B | -0.056B | -2.62% |
| E1VFVN30 (BAL) | +0.514B | +0.490B | -0.025B | -4.77% |
| E1VFVN30 (BAL) | +2.166B | +2.082B | -0.085B | -3.91% |
| E1VFVN30 (BAL) | +0.537B | +0.518B | -0.018B | -3.43% |
| E1VFVN30 (BAL) | +2.460B | +2.394B | -0.066B | -2.67% |
| E1VFVN30 (BAL) | +1.146B | +1.110B | -0.035B | -3.08% |
| E1VFVN30 (BAL) | +0.507B | +0.495B | -0.012B | -2.29% |
| E1VFVN30 (BAL) | +2.076B | +2.037B | -0.039B | -1.88% |
| E1VFVN30 (BAL) | +0.630B | +0.620B | -0.010B | -1.58% |
| E1VFVN30 (BAL) | +2.634B | +2.574B | -0.060B | -2.29% |
| E1VFVN30 (BAL) | +0.960B | +1.009B | +0.049B | +5.05% |
| E1VFVN30 (BAL) | +2.012B | +2.016B | +0.005B | +0.23% |
| E1VFVN30 (BAL) | +0.615B | +0.608B | -0.007B | -1.19% |
| E1VFVN30 (VN30) | +25.000B | +26.526B | +1.526B | +6.11% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.610B |
| + ETF net cash flow + MTM | +2.962B |
| + Stock unrealized MTM | +5.397B (cost 5.174B → realized would be +0.223B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0268B |
| + Stock sells (sell_amount - fee in) | +6.4163B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1958B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0403B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0022B** |
| Actual end ETF balance (still in cash_etf) | +47.3893B |
| Open stock positions mark value | +5.3971B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.7461B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0088B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4353B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6105B** |
| ETF buys — share cost | +68.5206B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2322B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4276B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.752B | +0.232B | +9.35% |
| VIC (BAL) | +2.654B | +2.686B | +0.032B | +1.35% |
| E1VFVN30 (BAL) | +2.550B | +2.680B | +0.130B | +5.10% |
| E1VFVN30 (BAL) | +0.134B | +0.129B | -0.005B | -3.54% |
| E1VFVN30 (BAL) | +2.129B | +2.054B | -0.075B | -3.54% |
| E1VFVN30 (BAL) | +0.514B | +0.485B | -0.029B | -5.67% |
| E1VFVN30 (BAL) | +2.166B | +2.062B | -0.104B | -4.81% |
| E1VFVN30 (BAL) | +0.537B | +0.513B | -0.023B | -4.34% |
| E1VFVN30 (BAL) | +2.460B | +2.372B | -0.088B | -3.59% |
| E1VFVN30 (BAL) | +1.146B | +1.100B | -0.046B | -4.00% |
| E1VFVN30 (BAL) | +0.507B | +0.490B | -0.016B | -3.22% |
| E1VFVN30 (BAL) | +2.076B | +2.018B | -0.058B | -2.81% |
| E1VFVN30 (BAL) | +0.630B | +0.614B | -0.016B | -2.51% |
| E1VFVN30 (BAL) | +2.634B | +2.549B | -0.085B | -3.22% |
| E1VFVN30 (BAL) | +0.960B | +0.999B | +0.039B | +4.06% |
| E1VFVN30 (BAL) | +2.012B | +1.997B | -0.014B | -0.72% |
| E1VFVN30 (BAL) | +0.615B | +0.602B | -0.013B | -2.12% |
| E1VFVN30 (VN30) | +25.000B | +26.276B | +1.276B | +5.10% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.610B |
| + ETF net cash flow + MTM | +2.514B |
| + Stock unrealized MTM | +5.438B (cost 5.174B → realized would be +0.263B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0268B |
| + Stock sells (sell_amount - fee in) | +6.4163B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1958B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0403B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0022B** |
| Actual end ETF balance (still in cash_etf) | +46.9416B |
| Open stock positions mark value | +5.4379B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.3392B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0088B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4353B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6105B** |
| ETF buys — share cost | +68.5206B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2322B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4276B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.743B | +0.223B | +9.00% |
| VIC (BAL) | +2.654B | +2.685B | +0.031B | +1.31% |
| E1VFVN30 (BAL) | +2.550B | +2.671B | +0.121B | +4.74% |
| E1VFVN30 (BAL) | +0.134B | +0.129B | -0.005B | -3.88% |
| E1VFVN30 (BAL) | +2.129B | +2.047B | -0.083B | -3.88% |
| E1VFVN30 (BAL) | +0.514B | +0.483B | -0.031B | -6.00% |
| E1VFVN30 (BAL) | +2.166B | +2.055B | -0.111B | -5.14% |
| E1VFVN30 (BAL) | +0.537B | +0.512B | -0.025B | -4.67% |
| E1VFVN30 (BAL) | +2.460B | +2.364B | -0.097B | -3.93% |
| E1VFVN30 (BAL) | +1.146B | +1.096B | -0.050B | -4.33% |
| E1VFVN30 (BAL) | +0.507B | +0.489B | -0.018B | -3.55% |
| E1VFVN30 (BAL) | +2.076B | +2.011B | -0.065B | -3.15% |
| E1VFVN30 (BAL) | +0.630B | +0.612B | -0.018B | -2.85% |
| E1VFVN30 (BAL) | +2.634B | +2.540B | -0.094B | -3.55% |
| E1VFVN30 (BAL) | +0.960B | +0.996B | +0.036B | +3.70% |
| E1VFVN30 (BAL) | +2.012B | +1.990B | -0.021B | -1.06% |
| E1VFVN30 (BAL) | +0.615B | +0.600B | -0.015B | -2.46% |
| E1VFVN30 (VN30) | +25.000B | +26.185B | +1.185B | +4.74% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.610B |
| + ETF net cash flow + MTM | +2.351B |
| + Stock unrealized MTM | +5.428B (cost 5.174B → realized would be +0.253B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0268B |
| + Stock sells (sell_amount - fee in) | +6.4163B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1958B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0403B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0022B** |
| Actual end ETF balance (still in cash_etf) | +46.7788B |
| Open stock positions mark value | +5.4279B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.1664B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0088B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4353B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6105B** |
| ETF buys — share cost | +68.5206B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2322B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4276B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.681B | +0.161B | +6.54% |
| VIC (BAL) | +2.654B | +2.663B | +0.009B | +0.48% |
| E1VFVN30 (BAL) | +2.550B | +2.664B | +0.114B | +4.47% |
| E1VFVN30 (BAL) | +0.134B | +0.128B | -0.006B | -4.13% |
| E1VFVN30 (BAL) | +2.129B | +2.041B | -0.088B | -4.13% |
| E1VFVN30 (BAL) | +0.514B | +0.482B | -0.032B | -6.24% |
| E1VFVN30 (BAL) | +2.166B | +2.050B | -0.117B | -5.39% |
| E1VFVN30 (BAL) | +0.537B | +0.510B | -0.026B | -4.92% |
| E1VFVN30 (BAL) | +2.460B | +2.357B | -0.103B | -4.18% |
| E1VFVN30 (BAL) | +1.146B | +1.093B | -0.052B | -4.58% |
| E1VFVN30 (BAL) | +0.507B | +0.487B | -0.019B | -3.80% |
| E1VFVN30 (BAL) | +2.076B | +2.006B | -0.071B | -3.40% |
| E1VFVN30 (BAL) | +0.630B | +0.610B | -0.020B | -3.10% |
| E1VFVN30 (BAL) | +2.634B | +2.534B | -0.100B | -3.80% |
| E1VFVN30 (BAL) | +0.960B | +0.993B | +0.033B | +3.43% |
| E1VFVN30 (BAL) | +2.012B | +1.985B | -0.027B | -1.32% |
| E1VFVN30 (BAL) | +0.615B | +0.599B | -0.017B | -2.72% |
| E1VFVN30 (VN30) | +25.000B | +26.116B | +1.116B | +4.47% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.610B |
| + ETF net cash flow + MTM | +2.229B |
| + Stock unrealized MTM | +5.344B (cost 5.174B → realized would be +0.170B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0268B |
| + Stock sells (sell_amount - fee in) | +6.4163B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1958B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0403B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0022B** |
| Actual end ETF balance (still in cash_etf) | +46.6567B |
| Open stock positions mark value | +5.3440B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.9604B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0088B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4353B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6105B** |
| ETF buys — share cost | +68.5206B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2322B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4276B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.623B | +0.103B | +4.25% |
| VIC (BAL) | +2.654B | +2.639B | -0.016B | -0.44% |
| E1VFVN30 (BAL) | +2.550B | +2.676B | +0.126B | +4.95% |
| E1VFVN30 (BAL) | +0.134B | +0.129B | -0.005B | -3.68% |
| E1VFVN30 (BAL) | +2.129B | +2.051B | -0.078B | -3.68% |
| E1VFVN30 (BAL) | +0.514B | +0.484B | -0.030B | -5.81% |
| E1VFVN30 (BAL) | +2.166B | +2.059B | -0.107B | -4.95% |
| E1VFVN30 (BAL) | +0.537B | +0.513B | -0.024B | -4.48% |
| E1VFVN30 (BAL) | +2.460B | +2.368B | -0.092B | -3.73% |
| E1VFVN30 (BAL) | +1.146B | +1.098B | -0.047B | -4.13% |
| E1VFVN30 (BAL) | +0.507B | +0.490B | -0.017B | -3.36% |
| E1VFVN30 (BAL) | +2.076B | +2.015B | -0.061B | -2.95% |
| E1VFVN30 (BAL) | +0.630B | +0.613B | -0.017B | -2.65% |
| E1VFVN30 (BAL) | +2.634B | +2.546B | -0.088B | -3.36% |
| E1VFVN30 (BAL) | +0.960B | +0.998B | +0.038B | +3.91% |
| E1VFVN30 (BAL) | +2.012B | +1.994B | -0.017B | -0.86% |
| E1VFVN30 (BAL) | +0.615B | +0.602B | -0.014B | -2.26% |
| E1VFVN30 (VN30) | +25.000B | +26.238B | +1.238B | +4.95% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.610B |
| + ETF net cash flow + MTM | +2.446B |
| + Stock unrealized MTM | +5.262B (cost 5.174B → realized would be +0.088B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0268B |
| + Stock sells (sell_amount - fee in) | +6.4163B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1958B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0403B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0022B** |
| Actual end ETF balance (still in cash_etf) | +46.8737B |
| Open stock positions mark value | +5.2622B |
| = **Final NAV (cash + ETF + open stocks)** | **+52.0956B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0097B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4362B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6106B** |
| ETF buys — share cost | +68.5207B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2323B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4275B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.583B | +0.063B | +2.67% |
| VIC (BAL) | +2.654B | +2.547B | -0.107B | -3.89% |
| E1VFVN30 (BAL) | +2.550B | +2.650B | +0.101B | +3.95% |
| E1VFVN30 (BAL) | +0.134B | +0.128B | -0.006B | -4.60% |
| E1VFVN30 (BAL) | +2.129B | +2.031B | -0.098B | -4.60% |
| E1VFVN30 (BAL) | +0.514B | +0.480B | -0.034B | -6.71% |
| E1VFVN30 (BAL) | +2.166B | +2.039B | -0.127B | -5.86% |
| E1VFVN30 (BAL) | +0.537B | +0.508B | -0.029B | -5.39% |
| E1VFVN30 (BAL) | +2.460B | +2.346B | -0.114B | -4.65% |
| E1VFVN30 (BAL) | +1.145B | +1.087B | -0.058B | -5.05% |
| E1VFVN30 (BAL) | +0.507B | +0.485B | -0.022B | -4.28% |
| E1VFVN30 (BAL) | +2.077B | +1.996B | -0.080B | -3.88% |
| E1VFVN30 (BAL) | +0.630B | +0.607B | -0.023B | -3.58% |
| E1VFVN30 (BAL) | +2.634B | +2.521B | -0.113B | -4.28% |
| E1VFVN30 (BAL) | +0.961B | +0.989B | +0.028B | +2.92% |
| E1VFVN30 (BAL) | +2.012B | +1.975B | -0.036B | -1.81% |
| E1VFVN30 (BAL) | +0.615B | +0.596B | -0.020B | -3.20% |
| E1VFVN30 (VN30) | +25.000B | +25.987B | +0.987B | +3.95% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.611B |
| + ETF net cash flow + MTM | +1.999B |
| + Stock unrealized MTM | +5.131B (cost 5.174B → realized would be -0.044B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0278B |
| + Stock sells (sell_amount - fee in) | +6.4172B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1959B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0403B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0023B** |
| Actual end ETF balance (still in cash_etf) | +46.4261B |
| Open stock positions mark value | +5.1309B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.5166B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0097B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4362B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6106B** |
| ETF buys — share cost | +68.5207B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2323B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4275B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.601B | +0.081B | +3.38% |
| VIC (BAL) | +2.654B | +2.594B | -0.061B | -2.14% |
| E1VFVN30 (BAL) | +2.550B | +2.648B | +0.098B | +3.86% |
| E1VFVN30 (BAL) | +0.134B | +0.128B | -0.006B | -4.68% |
| E1VFVN30 (BAL) | +2.129B | +2.030B | -0.100B | -4.68% |
| E1VFVN30 (BAL) | +0.514B | +0.479B | -0.035B | -6.79% |
| E1VFVN30 (BAL) | +2.166B | +2.038B | -0.129B | -5.94% |
| E1VFVN30 (BAL) | +0.537B | +0.507B | -0.029B | -5.47% |
| E1VFVN30 (BAL) | +2.460B | +2.344B | -0.117B | -4.74% |
| E1VFVN30 (BAL) | +1.145B | +1.086B | -0.059B | -5.13% |
| E1VFVN30 (BAL) | +0.507B | +0.485B | -0.022B | -4.36% |
| E1VFVN30 (BAL) | +2.077B | +1.994B | -0.082B | -3.96% |
| E1VFVN30 (BAL) | +0.630B | +0.607B | -0.023B | -3.66% |
| E1VFVN30 (BAL) | +2.634B | +2.519B | -0.115B | -4.36% |
| E1VFVN30 (BAL) | +0.961B | +0.988B | +0.027B | +2.83% |
| E1VFVN30 (BAL) | +2.012B | +1.973B | -0.038B | -1.89% |
| E1VFVN30 (BAL) | +0.615B | +0.595B | -0.020B | -3.28% |
| E1VFVN30 (VN30) | +25.000B | +25.964B | +0.964B | +3.86% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.611B |
| + ETF net cash flow + MTM | +1.958B |
| + Stock unrealized MTM | +5.195B (cost 5.174B → realized would be +0.020B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0278B |
| + Stock sells (sell_amount - fee in) | +6.4172B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1959B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0403B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0023B** |
| Actual end ETF balance (still in cash_etf) | +46.3854B |
| Open stock positions mark value | +5.1949B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.5399B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0097B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4362B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6106B** |
| ETF buys — share cost | +68.5207B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2323B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4275B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.517B | -0.003B | +0.04% |
| VIC (BAL) | +2.654B | +2.686B | +0.032B | +1.35% |
| E1VFVN30 (BAL) | +2.550B | +2.637B | +0.088B | +3.43% |
| E1VFVN30 (BAL) | +0.134B | +0.127B | -0.007B | -5.07% |
| E1VFVN30 (BAL) | +2.129B | +2.021B | -0.108B | -5.07% |
| E1VFVN30 (BAL) | +0.514B | +0.477B | -0.037B | -7.17% |
| E1VFVN30 (BAL) | +2.166B | +2.029B | -0.137B | -6.33% |
| E1VFVN30 (BAL) | +0.537B | +0.505B | -0.031B | -5.86% |
| E1VFVN30 (BAL) | +2.460B | +2.334B | -0.126B | -5.13% |
| E1VFVN30 (BAL) | +1.145B | +1.081B | -0.063B | -5.52% |
| E1VFVN30 (BAL) | +0.507B | +0.483B | -0.024B | -4.76% |
| E1VFVN30 (BAL) | +2.077B | +1.986B | -0.090B | -4.35% |
| E1VFVN30 (BAL) | +0.630B | +0.604B | -0.026B | -4.06% |
| E1VFVN30 (BAL) | +2.634B | +2.509B | -0.125B | -4.76% |
| E1VFVN30 (BAL) | +0.961B | +0.984B | +0.023B | +2.41% |
| E1VFVN30 (BAL) | +2.012B | +1.965B | -0.046B | -2.30% |
| E1VFVN30 (BAL) | +0.615B | +0.593B | -0.023B | -3.68% |
| E1VFVN30 (VN30) | +25.000B | +25.858B | +0.858B | +3.43% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.611B |
| + ETF net cash flow + MTM | +1.768B |
| + Stock unrealized MTM | +5.203B (cost 5.174B → realized would be +0.029B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0278B |
| + Stock sells (sell_amount - fee in) | +6.4172B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1959B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0404B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0023B** |
| Actual end ETF balance (still in cash_etf) | +46.1954B |
| Open stock positions mark value | +5.2035B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.3585B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0097B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4362B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6106B** |
| ETF buys — share cost | +68.5207B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2323B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4275B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.548B | +0.028B | +1.27% |
| VIC (BAL) | +2.654B | +2.686B | +0.032B | +1.35% |
| E1VFVN30 (BAL) | +2.550B | +2.649B | +0.099B | +3.89% |
| E1VFVN30 (BAL) | +0.134B | +0.128B | -0.006B | -4.66% |
| E1VFVN30 (BAL) | +2.129B | +2.030B | -0.099B | -4.66% |
| E1VFVN30 (BAL) | +0.514B | +0.479B | -0.035B | -6.76% |
| E1VFVN30 (BAL) | +2.166B | +2.038B | -0.128B | -5.91% |
| E1VFVN30 (BAL) | +0.537B | +0.507B | -0.029B | -5.45% |
| E1VFVN30 (BAL) | +2.460B | +2.344B | -0.116B | -4.71% |
| E1VFVN30 (BAL) | +1.145B | +1.086B | -0.058B | -5.11% |
| E1VFVN30 (BAL) | +0.507B | +0.485B | -0.022B | -4.34% |
| E1VFVN30 (BAL) | +2.077B | +1.995B | -0.082B | -3.93% |
| E1VFVN30 (BAL) | +0.630B | +0.607B | -0.023B | -3.63% |
| E1VFVN30 (BAL) | +2.634B | +2.520B | -0.114B | -4.34% |
| E1VFVN30 (BAL) | +0.961B | +0.988B | +0.027B | +2.86% |
| E1VFVN30 (BAL) | +2.012B | +1.974B | -0.038B | -1.87% |
| E1VFVN30 (BAL) | +0.615B | +0.595B | -0.020B | -3.25% |
| E1VFVN30 (VN30) | +25.000B | +25.972B | +0.972B | +3.89% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.611B |
| + ETF net cash flow + MTM | +1.971B |
| + Stock unrealized MTM | +5.234B (cost 5.174B → realized would be +0.060B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0278B |
| + Stock sells (sell_amount - fee in) | +6.4172B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1959B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0404B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0023B** |
| Actual end ETF balance (still in cash_etf) | +46.3989B |
| Open stock positions mark value | +5.2344B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.5930B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0097B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4362B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6106B** |
| ETF buys — share cost | +68.5207B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2323B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4275B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.548B | +0.028B | +1.27% |
| VIC (BAL) | +2.654B | +2.663B | +0.009B | +0.48% |
| E1VFVN30 (BAL) | +2.550B | +2.648B | +0.098B | +3.86% |
| E1VFVN30 (BAL) | +0.134B | +0.128B | -0.006B | -4.68% |
| E1VFVN30 (BAL) | +2.129B | +2.030B | -0.100B | -4.68% |
| E1VFVN30 (BAL) | +0.514B | +0.479B | -0.035B | -6.79% |
| E1VFVN30 (BAL) | +2.166B | +2.038B | -0.129B | -5.94% |
| E1VFVN30 (BAL) | +0.537B | +0.507B | -0.029B | -5.47% |
| E1VFVN30 (BAL) | +2.460B | +2.344B | -0.117B | -4.74% |
| E1VFVN30 (BAL) | +1.145B | +1.086B | -0.059B | -5.13% |
| E1VFVN30 (BAL) | +0.507B | +0.485B | -0.022B | -4.36% |
| E1VFVN30 (BAL) | +2.077B | +1.994B | -0.082B | -3.96% |
| E1VFVN30 (BAL) | +0.630B | +0.607B | -0.023B | -3.66% |
| E1VFVN30 (BAL) | +2.634B | +2.519B | -0.115B | -4.36% |
| E1VFVN30 (BAL) | +0.961B | +0.988B | +0.027B | +2.83% |
| E1VFVN30 (BAL) | +2.012B | +1.973B | -0.038B | -1.89% |
| E1VFVN30 (BAL) | +0.615B | +0.595B | -0.020B | -3.28% |
| E1VFVN30 (VN30) | +25.000B | +25.964B | +0.964B | +3.86% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.611B |
| + ETF net cash flow + MTM | +1.958B |
| + Stock unrealized MTM | +5.211B (cost 5.174B → realized would be +0.037B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0278B |
| + Stock sells (sell_amount - fee in) | +6.4172B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1959B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0404B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0023B** |
| Actual end ETF balance (still in cash_etf) | +46.3854B |
| Open stock positions mark value | +5.2113B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.5562B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0097B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4362B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6106B** |
| ETF buys — share cost | +68.5207B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2323B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4275B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.504B | -0.016B | -0.49% |
| VIC (BAL) | +2.654B | +2.640B | -0.014B | -0.39% |
| E1VFVN30 (BAL) | +2.550B | +2.633B | +0.084B | +3.28% |
| E1VFVN30 (BAL) | +0.134B | +0.127B | -0.007B | -5.21% |
| E1VFVN30 (BAL) | +2.129B | +2.018B | -0.111B | -5.21% |
| E1VFVN30 (BAL) | +0.514B | +0.477B | -0.038B | -7.31% |
| E1VFVN30 (BAL) | +2.166B | +2.026B | -0.140B | -6.46% |
| E1VFVN30 (BAL) | +0.537B | +0.504B | -0.032B | -6.00% |
| E1VFVN30 (BAL) | +2.460B | +2.331B | -0.130B | -5.27% |
| E1VFVN30 (BAL) | +1.145B | +1.080B | -0.065B | -5.66% |
| E1VFVN30 (BAL) | +0.507B | +0.482B | -0.025B | -4.90% |
| E1VFVN30 (BAL) | +2.077B | +1.983B | -0.093B | -4.49% |
| E1VFVN30 (BAL) | +0.630B | +0.604B | -0.026B | -4.20% |
| E1VFVN30 (BAL) | +2.634B | +2.505B | -0.129B | -4.90% |
| E1VFVN30 (BAL) | +0.961B | +0.983B | +0.022B | +2.26% |
| E1VFVN30 (BAL) | +2.012B | +1.962B | -0.049B | -2.44% |
| E1VFVN30 (BAL) | +0.615B | +0.592B | -0.024B | -3.82% |
| E1VFVN30 (VN30) | +25.000B | +25.820B | +0.820B | +3.28% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.611B |
| + ETF net cash flow + MTM | +1.700B |
| + Stock unrealized MTM | +5.144B (cost 5.174B → realized would be -0.031B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0278B |
| + Stock sells (sell_amount - fee in) | +6.4172B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1959B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0404B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0023B** |
| Actual end ETF balance (still in cash_etf) | +46.1276B |
| Open stock positions mark value | +5.1439B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.2311B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0097B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4362B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6106B** |
| ETF buys — share cost | +68.5207B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2323B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4275B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.455B | -0.065B | -2.43% |
| VIC (BAL) | +2.654B | +2.611B | -0.043B | -1.49% |
| E1VFVN30 (BAL) | +2.550B | +2.621B | +0.071B | +2.79% |
| E1VFVN30 (BAL) | +0.134B | +0.126B | -0.008B | -5.66% |
| E1VFVN30 (BAL) | +2.129B | +2.009B | -0.121B | -5.66% |
| E1VFVN30 (BAL) | +0.514B | +0.474B | -0.040B | -7.74% |
| E1VFVN30 (BAL) | +2.166B | +2.017B | -0.150B | -6.91% |
| E1VFVN30 (BAL) | +0.537B | +0.502B | -0.035B | -6.44% |
| E1VFVN30 (BAL) | +2.460B | +2.320B | -0.141B | -5.71% |
| E1VFVN30 (BAL) | +1.145B | +1.075B | -0.070B | -6.10% |
| E1VFVN30 (BAL) | +0.507B | +0.480B | -0.027B | -5.34% |
| E1VFVN30 (BAL) | +2.077B | +1.974B | -0.103B | -4.94% |
| E1VFVN30 (BAL) | +0.630B | +0.601B | -0.029B | -4.65% |
| E1VFVN30 (BAL) | +2.634B | +2.493B | -0.141B | -5.34% |
| E1VFVN30 (BAL) | +0.961B | +0.978B | +0.017B | +1.77% |
| E1VFVN30 (BAL) | +2.012B | +1.953B | -0.058B | -2.90% |
| E1VFVN30 (BAL) | +0.615B | +0.589B | -0.026B | -4.27% |
| E1VFVN30 (VN30) | +25.000B | +25.699B | +0.699B | +2.79% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.611B |
| + ETF net cash flow + MTM | +1.483B |
| + Stock unrealized MTM | +5.066B (cost 5.174B → realized would be -0.108B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0278B |
| + Stock sells (sell_amount - fee in) | +6.4172B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1959B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0404B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0024B** |
| Actual end ETF balance (still in cash_etf) | +45.9105B |
| Open stock positions mark value | +5.0663B |
| = **Final NAV (cash + ETF + open stocks)** | **+50.9364B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0097B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4362B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6106B** |
| ETF buys — share cost | +68.5207B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2323B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4275B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.415B | -0.105B | -4.01% |
| VIC (BAL) | +2.654B | +2.536B | -0.119B | -4.33% |
| E1VFVN30 (BAL) | +2.550B | +2.617B | +0.067B | +2.64% |
| E1VFVN30 (BAL) | +0.134B | +0.126B | -0.008B | -5.80% |
| E1VFVN30 (BAL) | +2.129B | +2.006B | -0.123B | -5.80% |
| E1VFVN30 (BAL) | +0.514B | +0.474B | -0.041B | -7.88% |
| E1VFVN30 (BAL) | +2.166B | +2.014B | -0.153B | -7.04% |
| E1VFVN30 (BAL) | +0.537B | +0.501B | -0.035B | -6.58% |
| E1VFVN30 (BAL) | +2.460B | +2.316B | -0.144B | -5.85% |
| E1VFVN30 (BAL) | +1.145B | +1.073B | -0.071B | -6.24% |
| E1VFVN30 (BAL) | +0.507B | +0.479B | -0.028B | -5.48% |
| E1VFVN30 (BAL) | +2.077B | +1.971B | -0.106B | -5.08% |
| E1VFVN30 (BAL) | +0.630B | +0.600B | -0.030B | -4.79% |
| E1VFVN30 (BAL) | +2.634B | +2.490B | -0.144B | -5.48% |
| E1VFVN30 (BAL) | +0.961B | +0.977B | +0.016B | +1.62% |
| E1VFVN30 (BAL) | +2.012B | +1.950B | -0.061B | -3.04% |
| E1VFVN30 (BAL) | +0.615B | +0.588B | -0.027B | -4.41% |
| E1VFVN30 (VN30) | +25.000B | +25.661B | +0.661B | +2.64% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.611B |
| + ETF net cash flow + MTM | +1.415B |
| + Stock unrealized MTM | +4.951B (cost 5.174B → realized would be -0.223B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0278B |
| + Stock sells (sell_amount - fee in) | +6.4172B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1959B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0404B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0024B** |
| Actual end ETF balance (still in cash_etf) | +45.8427B |
| Open stock positions mark value | +4.9512B |
| = **Final NAV (cash + ETF + open stocks)** | **+50.7534B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0097B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4362B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6106B** |
| ETF buys — share cost | +68.5207B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2323B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4275B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.300B | -0.220B | -8.58% |
| VIC (BAL) | +2.654B | +2.571B | -0.084B | -3.01% |
| E1VFVN30 (BAL) | +2.550B | +2.593B | +0.043B | +1.70% |
| E1VFVN30 (BAL) | +0.134B | +0.125B | -0.009B | -6.66% |
| E1VFVN30 (BAL) | +2.129B | +1.987B | -0.142B | -6.66% |
| E1VFVN30 (BAL) | +0.514B | +0.469B | -0.045B | -8.72% |
| E1VFVN30 (BAL) | +2.166B | +1.995B | -0.171B | -7.90% |
| E1VFVN30 (BAL) | +0.537B | +0.497B | -0.040B | -7.44% |
| E1VFVN30 (BAL) | +2.460B | +2.295B | -0.165B | -6.71% |
| E1VFVN30 (BAL) | +1.145B | +1.063B | -0.081B | -7.10% |
| E1VFVN30 (BAL) | +0.507B | +0.474B | -0.032B | -6.35% |
| E1VFVN30 (BAL) | +2.077B | +1.953B | -0.124B | -5.96% |
| E1VFVN30 (BAL) | +0.630B | +0.594B | -0.036B | -5.66% |
| E1VFVN30 (BAL) | +2.634B | +2.467B | -0.167B | -6.35% |
| E1VFVN30 (BAL) | +0.961B | +0.968B | +0.007B | +0.69% |
| E1VFVN30 (BAL) | +2.012B | +1.932B | -0.079B | -3.93% |
| E1VFVN30 (BAL) | +0.615B | +0.583B | -0.033B | -5.29% |
| E1VFVN30 (VN30) | +25.000B | +25.425B | +0.425B | +1.70% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.611B |
| + ETF net cash flow + MTM | +0.995B |
| + Stock unrealized MTM | +4.871B (cost 5.174B → realized would be -0.304B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0278B |
| + Stock sells (sell_amount - fee in) | +6.4172B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1959B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0405B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0024B** |
| Actual end ETF balance (still in cash_etf) | +45.4221B |
| Open stock positions mark value | +4.8709B |
| = **Final NAV (cash + ETF + open stocks)** | **+50.2526B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0097B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4362B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6106B** |
| ETF buys — share cost | +68.5207B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2323B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4275B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.238B | -0.282B | -11.04% |
| VIC (BAL) | +2.654B | +2.529B | -0.126B | -4.59% |
| E1VFVN30 (BAL) | +2.550B | +2.589B | +0.039B | +1.55% |
| E1VFVN30 (BAL) | +0.134B | +0.125B | -0.009B | -6.80% |
| E1VFVN30 (BAL) | +2.129B | +1.985B | -0.145B | -6.80% |
| E1VFVN30 (BAL) | +0.514B | +0.469B | -0.046B | -8.86% |
| E1VFVN30 (BAL) | +2.166B | +1.992B | -0.174B | -8.03% |
| E1VFVN30 (BAL) | +0.537B | +0.496B | -0.041B | -7.58% |
| E1VFVN30 (BAL) | +2.460B | +2.292B | -0.169B | -6.85% |
| E1VFVN30 (BAL) | +1.145B | +1.062B | -0.083B | -7.24% |
| E1VFVN30 (BAL) | +0.507B | +0.474B | -0.033B | -6.49% |
| E1VFVN30 (BAL) | +2.077B | +1.950B | -0.127B | -6.10% |
| E1VFVN30 (BAL) | +0.630B | +0.593B | -0.037B | -5.80% |
| E1VFVN30 (BAL) | +2.634B | +2.463B | -0.171B | -6.49% |
| E1VFVN30 (BAL) | +0.961B | +0.966B | +0.005B | +0.54% |
| E1VFVN30 (BAL) | +2.012B | +1.930B | -0.082B | -4.07% |
| E1VFVN30 (BAL) | +0.615B | +0.582B | -0.033B | -5.43% |
| E1VFVN30 (VN30) | +25.000B | +25.387B | +0.387B | +1.55% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.611B |
| + ETF net cash flow + MTM | +0.927B |
| + Stock unrealized MTM | +4.767B (cost 5.174B → realized would be -0.407B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0278B |
| + Stock sells (sell_amount - fee in) | +6.4172B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1959B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0405B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0024B** |
| Actual end ETF balance (still in cash_etf) | +45.3543B |
| Open stock positions mark value | +4.7673B |
| = **Final NAV (cash + ETF + open stocks)** | **+50.0811B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0097B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4362B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6106B** |
| ETF buys — share cost | +68.5207B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2323B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4275B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.185B | -0.335B | -13.15% |
| VIC (BAL) | +2.654B | +2.524B | -0.130B | -4.76% |
| E1VFVN30 (BAL) | +2.550B | +2.575B | +0.026B | +1.00% |
| E1VFVN30 (BAL) | +0.134B | +0.124B | -0.010B | -7.30% |
| E1VFVN30 (BAL) | +2.129B | +1.974B | -0.156B | -7.30% |
| E1VFVN30 (BAL) | +0.514B | +0.466B | -0.048B | -9.35% |
| E1VFVN30 (BAL) | +2.166B | +1.982B | -0.185B | -8.53% |
| E1VFVN30 (BAL) | +0.537B | +0.493B | -0.043B | -8.07% |
| E1VFVN30 (BAL) | +2.460B | +2.279B | -0.181B | -7.36% |
| E1VFVN30 (BAL) | +1.145B | +1.056B | -0.089B | -7.74% |
| E1VFVN30 (BAL) | +0.507B | +0.471B | -0.035B | -6.99% |
| E1VFVN30 (BAL) | +2.077B | +1.939B | -0.137B | -6.60% |
| E1VFVN30 (BAL) | +0.630B | +0.590B | -0.040B | -6.31% |
| E1VFVN30 (BAL) | +2.634B | +2.450B | -0.184B | -6.99% |
| E1VFVN30 (BAL) | +0.961B | +0.961B | +0.000B | +0.00% |
| E1VFVN30 (BAL) | +2.012B | +1.919B | -0.092B | -4.59% |
| E1VFVN30 (BAL) | +0.615B | +0.579B | -0.037B | -5.94% |
| E1VFVN30 (VN30) | +25.000B | +25.251B | +0.251B | +1.00% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.611B |
| + ETF net cash flow + MTM | +0.683B |
| + Stock unrealized MTM | +4.710B (cost 5.174B → realized would be -0.465B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0278B |
| + Stock sells (sell_amount - fee in) | +6.4172B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1959B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0405B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0024B** |
| Actual end ETF balance (still in cash_etf) | +45.1101B |
| Open stock positions mark value | +4.7096B |
| = **Final NAV (cash + ETF + open stocks)** | **+49.7792B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0097B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4362B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6106B** |
| ETF buys — share cost | +68.5207B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2323B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4275B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.128B | -0.392B | -15.44% |
| VIC (BAL) | +2.654B | +2.490B | -0.165B | -6.07% |
| E1VFVN30 (BAL) | +2.550B | +2.591B | +0.041B | +1.61% |
| E1VFVN30 (BAL) | +0.134B | +0.125B | -0.009B | -6.75% |
| E1VFVN30 (BAL) | +2.129B | +1.986B | -0.144B | -6.75% |
| E1VFVN30 (BAL) | +0.514B | +0.469B | -0.045B | -8.81% |
| E1VFVN30 (BAL) | +2.166B | +1.994B | -0.173B | -7.98% |
| E1VFVN30 (BAL) | +0.537B | +0.496B | -0.040B | -7.52% |
| E1VFVN30 (BAL) | +2.460B | +2.293B | -0.167B | -6.80% |
| E1VFVN30 (BAL) | +1.145B | +1.062B | -0.082B | -7.19% |
| E1VFVN30 (BAL) | +0.507B | +0.474B | -0.033B | -6.43% |
| E1VFVN30 (BAL) | +2.077B | +1.951B | -0.125B | -6.04% |
| E1VFVN30 (BAL) | +0.630B | +0.594B | -0.036B | -5.75% |
| E1VFVN30 (BAL) | +2.634B | +2.465B | -0.169B | -6.43% |
| E1VFVN30 (BAL) | +0.961B | +0.967B | +0.006B | +0.60% |
| E1VFVN30 (BAL) | +2.012B | +1.931B | -0.081B | -4.02% |
| E1VFVN30 (BAL) | +0.615B | +0.582B | -0.033B | -5.37% |
| E1VFVN30 (VN30) | +25.000B | +25.402B | +0.402B | +1.61% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.611B |
| + ETF net cash flow + MTM | +0.954B |
| + Stock unrealized MTM | +4.617B (cost 5.174B → realized would be -0.557B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0278B |
| + Stock sells (sell_amount - fee in) | +6.4172B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1959B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0405B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0024B** |
| Actual end ETF balance (still in cash_etf) | +45.3814B |
| Open stock positions mark value | +4.6173B |
| = **Final NAV (cash + ETF + open stocks)** | **+49.9582B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +9.5598B |
| Stock buys — fee | +0.0143B |
| Stock sells — gross | +4.1215B |
| Stock sells — fee+tax | +0.0132B |
| **Net stock realized P&L** | **-5.4658B** |
| ETF buys — share cost | +57.8676B |
| ETF buys — friction | +0.0868B |
| ETF sells — gross | +13.4031B |
| ETF sells — friction | +0.0201B |
| **Net ETF cash flow** | **-44.5714B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.541B | +2.239B | -0.302B | -11.74% |
| VIC (BAL) | +2.677B | +2.417B | -0.260B | -9.57% |
| E1VFVN30 (BAL) | +12.544B | +12.498B | -0.046B | -0.36% |
| E1VFVN30 (BAL) | +0.134B | +0.122B | -0.011B | -8.56% |
| E1VFVN30 (BAL) | +2.474B | +2.261B | -0.213B | -8.61% |
| E1VFVN30 (BAL) | +1.158B | +1.054B | -0.104B | -8.99% |
| E1VFVN30 (BAL) | +0.507B | +0.465B | -0.042B | -8.25% |
| E1VFVN30 (BAL) | +2.634B | +2.417B | -0.217B | -8.25% |
| E1VFVN30 (BAL) | +0.961B | +0.948B | -0.013B | -1.35% |
| E1VFVN30 (VN30) | +25.000B | +24.909B | -0.091B | -0.36% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.466B |
| + ETF net cash flow + MTM | +0.102B |
| + Stock unrealized MTM | +4.657B (cost 5.218B → realized would be -0.562B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +9.5741B |
| + Stock sells (sell_amount - fee in) | +4.1083B |
| - ETF buys (buy_amount + fee out) | +57.9544B |
| + ETF sells (sell_amount - fee in) | +13.3830B |
| = Expected end cash (from transactions only) | -0.0372B |
| Actual end cash (from logs) | -0.0396B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0024B** |
| Actual end ETF balance (still in cash_etf) | +44.6736B |
| Open stock positions mark value | +4.6565B |
| = **Final NAV (cash + ETF + open stocks)** | **+49.2905B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0097B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4362B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6106B** |
| ETF buys — share cost | +68.5207B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2323B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4275B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.269B | -0.251B | -9.81% |
| VIC (BAL) | +2.654B | +2.420B | -0.234B | -8.69% |
| E1VFVN30 (BAL) | +2.550B | +2.578B | +0.028B | +1.09% |
| E1VFVN30 (BAL) | +0.134B | +0.124B | -0.010B | -7.22% |
| E1VFVN30 (BAL) | +2.129B | +1.976B | -0.154B | -7.22% |
| E1VFVN30 (BAL) | +0.514B | +0.467B | -0.048B | -9.27% |
| E1VFVN30 (BAL) | +2.166B | +1.983B | -0.183B | -8.45% |
| E1VFVN30 (BAL) | +0.537B | +0.494B | -0.043B | -7.99% |
| E1VFVN30 (BAL) | +2.460B | +2.281B | -0.179B | -7.27% |
| E1VFVN30 (BAL) | +1.145B | +1.057B | -0.088B | -7.66% |
| E1VFVN30 (BAL) | +0.507B | +0.472B | -0.035B | -6.91% |
| E1VFVN30 (BAL) | +2.077B | +1.941B | -0.135B | -6.52% |
| E1VFVN30 (BAL) | +0.630B | +0.591B | -0.039B | -6.23% |
| E1VFVN30 (BAL) | +2.634B | +2.452B | -0.182B | -6.91% |
| E1VFVN30 (BAL) | +0.961B | +0.962B | +0.001B | +0.09% |
| E1VFVN30 (BAL) | +2.012B | +1.921B | -0.091B | -4.51% |
| E1VFVN30 (BAL) | +0.615B | +0.579B | -0.036B | -5.86% |
| E1VFVN30 (VN30) | +25.000B | +25.273B | +0.273B | +1.09% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.611B |
| + ETF net cash flow + MTM | +0.723B |
| + Stock unrealized MTM | +4.689B (cost 5.174B → realized would be -0.485B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0278B |
| + Stock sells (sell_amount - fee in) | +6.4172B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1959B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0405B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0025B** |
| Actual end ETF balance (still in cash_etf) | +45.1508B |
| Open stock positions mark value | +4.6894B |
| = **Final NAV (cash + ETF + open stocks)** | **+49.7996B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0097B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4362B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6106B** |
| ETF buys — share cost | +68.5207B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2323B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4275B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.393B | -0.127B | -4.89% |
| VIC (BAL) | +2.654B | +2.589B | -0.065B | -2.32% |
| E1VFVN30 (BAL) | +2.550B | +2.622B | +0.072B | +2.83% |
| E1VFVN30 (BAL) | +0.134B | +0.126B | -0.008B | -5.63% |
| E1VFVN30 (BAL) | +2.129B | +2.009B | -0.120B | -5.63% |
| E1VFVN30 (BAL) | +0.514B | +0.475B | -0.040B | -7.72% |
| E1VFVN30 (BAL) | +2.166B | +2.017B | -0.149B | -6.88% |
| E1VFVN30 (BAL) | +0.537B | +0.502B | -0.034B | -6.41% |
| E1VFVN30 (BAL) | +2.460B | +2.320B | -0.140B | -5.68% |
| E1VFVN30 (BAL) | +1.145B | +1.075B | -0.070B | -6.08% |
| E1VFVN30 (BAL) | +0.507B | +0.480B | -0.027B | -5.31% |
| E1VFVN30 (BAL) | +2.077B | +1.974B | -0.102B | -4.92% |
| E1VFVN30 (BAL) | +0.630B | +0.601B | -0.029B | -4.62% |
| E1VFVN30 (BAL) | +2.634B | +2.494B | -0.140B | -5.31% |
| E1VFVN30 (BAL) | +0.961B | +0.978B | +0.017B | +1.80% |
| E1VFVN30 (BAL) | +2.012B | +1.954B | -0.058B | -2.87% |
| E1VFVN30 (BAL) | +0.615B | +0.589B | -0.026B | -4.24% |
| E1VFVN30 (VN30) | +25.000B | +25.706B | +0.706B | +2.83% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.611B |
| + ETF net cash flow + MTM | +1.497B |
| + Stock unrealized MTM | +4.982B (cost 5.174B → realized would be -0.192B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0278B |
| + Stock sells (sell_amount - fee in) | +6.4172B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1959B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0406B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0025B** |
| Actual end ETF balance (still in cash_etf) | +45.9241B |
| Open stock positions mark value | +4.9823B |
| = **Final NAV (cash + ETF + open stocks)** | **+50.8659B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0097B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4362B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6106B** |
| ETF buys — share cost | +68.5207B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2323B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4275B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.468B | -0.052B | -1.90% |
| VIC (BAL) | +2.654B | +2.697B | +0.042B | +1.75% |
| E1VFVN30 (BAL) | +2.550B | +2.632B | +0.082B | +3.22% |
| E1VFVN30 (BAL) | +0.134B | +0.127B | -0.007B | -5.27% |
| E1VFVN30 (BAL) | +2.129B | +2.017B | -0.112B | -5.27% |
| E1VFVN30 (BAL) | +0.514B | +0.476B | -0.038B | -7.36% |
| E1VFVN30 (BAL) | +2.166B | +2.025B | -0.141B | -6.52% |
| E1VFVN30 (BAL) | +0.537B | +0.504B | -0.032B | -6.05% |
| E1VFVN30 (BAL) | +2.460B | +2.329B | -0.131B | -5.32% |
| E1VFVN30 (BAL) | +1.145B | +1.079B | -0.065B | -5.72% |
| E1VFVN30 (BAL) | +0.507B | +0.482B | -0.025B | -4.95% |
| E1VFVN30 (BAL) | +2.077B | +1.982B | -0.094B | -4.55% |
| E1VFVN30 (BAL) | +0.630B | +0.603B | -0.027B | -4.25% |
| E1VFVN30 (BAL) | +2.634B | +2.504B | -0.130B | -4.95% |
| E1VFVN30 (BAL) | +0.961B | +0.982B | +0.021B | +2.20% |
| E1VFVN30 (BAL) | +2.012B | +1.961B | -0.050B | -2.50% |
| E1VFVN30 (BAL) | +0.615B | +0.592B | -0.024B | -3.88% |
| E1VFVN30 (VN30) | +25.000B | +25.805B | +0.805B | +3.22% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.611B |
| + ETF net cash flow + MTM | +1.673B |
| + Stock unrealized MTM | +5.165B (cost 5.174B → realized would be -0.009B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0278B |
| + Stock sells (sell_amount - fee in) | +6.4172B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1959B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0406B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0025B** |
| Actual end ETF balance (still in cash_etf) | +46.1005B |
| Open stock positions mark value | +5.1652B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.2251B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0097B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4362B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6106B** |
| ETF buys — share cost | +68.5207B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2323B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4275B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.539B | +0.019B | +0.91% |
| VIC (BAL) | +2.654B | +2.738B | +0.084B | +3.32% |
| E1VFVN30 (BAL) | +2.550B | +2.665B | +0.115B | +4.53% |
| E1VFVN30 (BAL) | +0.134B | +0.128B | -0.005B | -4.07% |
| E1VFVN30 (BAL) | +2.129B | +2.043B | -0.087B | -4.07% |
| E1VFVN30 (BAL) | +0.514B | +0.482B | -0.032B | -6.19% |
| E1VFVN30 (BAL) | +2.166B | +2.051B | -0.116B | -5.34% |
| E1VFVN30 (BAL) | +0.537B | +0.511B | -0.026B | -4.87% |
| E1VFVN30 (BAL) | +2.460B | +2.359B | -0.101B | -4.12% |
| E1VFVN30 (BAL) | +1.145B | +1.093B | -0.052B | -4.52% |
| E1VFVN30 (BAL) | +0.507B | +0.488B | -0.019B | -3.75% |
| E1VFVN30 (BAL) | +2.077B | +2.007B | -0.069B | -3.34% |
| E1VFVN30 (BAL) | +0.630B | +0.611B | -0.019B | -3.04% |
| E1VFVN30 (BAL) | +2.634B | +2.535B | -0.099B | -3.75% |
| E1VFVN30 (BAL) | +0.961B | +0.995B | +0.034B | +3.49% |
| E1VFVN30 (BAL) | +2.012B | +1.986B | -0.025B | -1.26% |
| E1VFVN30 (BAL) | +0.615B | +0.599B | -0.016B | -2.66% |
| E1VFVN30 (VN30) | +25.000B | +26.132B | +1.132B | +4.53% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.611B |
| + ETF net cash flow + MTM | +2.256B |
| + Stock unrealized MTM | +5.278B (cost 5.174B → realized would be +0.103B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0278B |
| + Stock sells (sell_amount - fee in) | +6.4172B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1959B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0406B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0025B** |
| Actual end ETF balance (still in cash_etf) | +46.6838B |
| Open stock positions mark value | +5.2777B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.9209B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0097B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +6.4362B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-5.6106B** |
| ETF buys — share cost | +68.5207B |
| ETF buys — friction | +0.1028B |
| ETF sells — gross | +24.2323B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-44.4275B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.513B | -0.007B | -0.14% |
| VIC (BAL) | +2.654B | +2.744B | +0.090B | +3.54% |
| E1VFVN30 (BAL) | +2.550B | +2.633B | +0.084B | +3.28% |
| E1VFVN30 (BAL) | +0.134B | +0.127B | -0.007B | -5.21% |
| E1VFVN30 (BAL) | +2.129B | +2.018B | -0.111B | -5.21% |
| E1VFVN30 (BAL) | +0.514B | +0.477B | -0.038B | -7.31% |
| E1VFVN30 (BAL) | +2.166B | +2.026B | -0.140B | -6.46% |
| E1VFVN30 (BAL) | +0.537B | +0.504B | -0.032B | -6.00% |
| E1VFVN30 (BAL) | +2.460B | +2.331B | -0.130B | -5.27% |
| E1VFVN30 (BAL) | +1.145B | +1.080B | -0.065B | -5.66% |
| E1VFVN30 (BAL) | +0.507B | +0.482B | -0.025B | -4.90% |
| E1VFVN30 (BAL) | +2.077B | +1.983B | -0.093B | -4.49% |
| E1VFVN30 (BAL) | +0.630B | +0.604B | -0.026B | -4.20% |
| E1VFVN30 (BAL) | +2.634B | +2.505B | -0.129B | -4.90% |
| E1VFVN30 (BAL) | +0.961B | +0.983B | +0.022B | +2.26% |
| E1VFVN30 (BAL) | +2.012B | +1.962B | -0.049B | -2.44% |
| E1VFVN30 (BAL) | +0.615B | +0.592B | -0.024B | -3.82% |
| E1VFVN30 (VN30) | +25.000B | +25.820B | +0.820B | +3.28% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -5.611B |
| + ETF net cash flow + MTM | +1.700B |
| + Stock unrealized MTM | +5.257B (cost 5.174B → realized would be +0.083B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0278B |
| + Stock sells (sell_amount - fee in) | +6.4172B |
| - ETF buys (buy_amount + fee out) | +68.6234B |
| + ETF sells (sell_amount - fee in) | +24.1959B |
| = Expected end cash (from transactions only) | -0.0381B |
| Actual end cash (from logs) | -0.0406B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0025B** |
| Actual end ETF balance (still in cash_etf) | +46.1276B |
| Open stock positions mark value | +5.2569B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.3439B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.8949B |
| Stock buys — fee | +0.0193B |
| Stock sells — gross | +6.4362B |
| Stock sells — fee+tax | +0.0190B |
| **Net stock realized P&L** | **-6.4970B** |
| ETF buys — share cost | +70.1895B |
| ETF buys — friction | +0.1053B |
| ETF sells — gross | +26.7923B |
| ETF sells — friction | +0.0402B |
| **Net ETF cash flow** | **-43.5426B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VPI (BAL) | +2.520B | +2.513B | -0.007B | -0.14% |
| VIC (BAL) | +2.654B | +2.781B | +0.127B | +4.94% |
| E1VFVN30 (BAL) | +0.071B | +0.073B | +0.002B | +3.28% |
| E1VFVN30 (BAL) | +0.134B | +0.127B | -0.007B | -5.21% |
| E1VFVN30 (BAL) | +2.129B | +2.018B | -0.111B | -5.21% |
| E1VFVN30 (BAL) | +0.514B | +0.477B | -0.038B | -7.31% |
| E1VFVN30 (BAL) | +2.166B | +2.026B | -0.140B | -6.46% |
| E1VFVN30 (BAL) | +0.537B | +0.504B | -0.032B | -6.00% |
| E1VFVN30 (BAL) | +2.460B | +2.331B | -0.130B | -5.27% |
| E1VFVN30 (BAL) | +1.145B | +1.080B | -0.065B | -5.66% |
| E1VFVN30 (BAL) | +0.507B | +0.482B | -0.025B | -4.90% |
| E1VFVN30 (BAL) | +2.077B | +1.983B | -0.093B | -4.49% |
| E1VFVN30 (BAL) | +0.630B | +0.604B | -0.026B | -4.20% |
| E1VFVN30 (BAL) | +2.634B | +2.505B | -0.129B | -4.90% |
| E1VFVN30 (BAL) | +0.961B | +0.983B | +0.022B | +2.26% |
| E1VFVN30 (BAL) | +2.012B | +1.962B | -0.049B | -2.44% |
| E1VFVN30 (BAL) | +0.615B | +0.592B | -0.024B | -3.82% |
| E1VFVN30 (BAL) | +1.669B | +1.669B | +0.000B | +0.00% |
| E1VFVN30 (VN30) | +25.000B | +25.820B | +0.820B | +3.28% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -6.497B |
| + ETF net cash flow + MTM | +1.694B |
| + Stock unrealized MTM | +5.294B (cost 5.174B → realized would be +0.120B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.9142B |
| + Stock sells (sell_amount - fee in) | +6.4172B |
| - ETF buys (buy_amount + fee out) | +70.2948B |
| + ETF sells (sell_amount - fee in) | +26.7521B |
| = Expected end cash (from transactions only) | -0.0396B |
| Actual end cash (from logs) | -0.0422B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0025B** |
| Actual end ETF balance (still in cash_etf) | +45.2364B |
| Open stock positions mark value | +5.2940B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.3733B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +13.7215B |
| Stock buys — fee | +0.0206B |
| Stock sells — gross | +8.9444B |
| Stock sells — fee+tax | +0.0253B |
| **Net stock realized P&L** | **-4.8229B** |
| ETF buys — share cost | +71.8611B |
| ETF buys — friction | +0.1078B |
| ETF sells — gross | +26.7923B |
| ETF sells — friction | +0.0402B |
| **Net ETF cash flow** | **-45.2167B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VIC (BAL) | +2.654B | +2.791B | +0.136B | +5.29% |
| E1VFVN30 (BAL) | +0.071B | +0.073B | +0.002B | +3.25% |
| E1VFVN30 (BAL) | +0.134B | +0.127B | -0.007B | -5.24% |
| E1VFVN30 (BAL) | +2.129B | +2.018B | -0.112B | -5.24% |
| E1VFVN30 (BAL) | +0.514B | +0.476B | -0.038B | -7.33% |
| E1VFVN30 (BAL) | +2.166B | +2.026B | -0.141B | -6.49% |
| E1VFVN30 (BAL) | +0.537B | +0.504B | -0.032B | -6.03% |
| E1VFVN30 (BAL) | +2.460B | +2.330B | -0.130B | -5.29% |
| E1VFVN30 (BAL) | +1.145B | +1.080B | -0.065B | -5.69% |
| E1VFVN30 (BAL) | +0.507B | +0.482B | -0.025B | -4.92% |
| E1VFVN30 (BAL) | +2.077B | +1.983B | -0.094B | -4.52% |
| E1VFVN30 (BAL) | +0.630B | +0.603B | -0.027B | -4.23% |
| E1VFVN30 (BAL) | +2.634B | +2.504B | -0.130B | -4.92% |
| E1VFVN30 (BAL) | +0.961B | +0.982B | +0.021B | +2.23% |
| E1VFVN30 (BAL) | +2.012B | +1.962B | -0.050B | -2.47% |
| E1VFVN30 (BAL) | +0.615B | +0.592B | -0.024B | -3.85% |
| E1VFVN30 (BAL) | +1.669B | +1.668B | -0.000B | -0.03% |
| E1VFVN30 (BAL) | +1.672B | +1.672B | +0.000B | +0.00% |
| E1VFVN30 (VN30) | +25.000B | +25.813B | +0.813B | +3.25% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -4.823B |
| + ETF net cash flow + MTM | +1.678B |
| + Stock unrealized MTM | +2.791B (cost 2.654B → realized would be +0.136B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +13.7421B |
| + Stock sells (sell_amount - fee in) | +8.9192B |
| - ETF buys (buy_amount + fee out) | +71.9689B |
| + ETF sells (sell_amount - fee in) | +26.7521B |
| = Expected end cash (from transactions only) | -0.0396B |
| Actual end cash (from logs) | -0.0422B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0026B** |
| Actual end ETF balance (still in cash_etf) | +46.8946B |
| Open stock positions mark value | +2.7906B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.3683B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +13.7215B |
| Stock buys — fee | +0.0206B |
| Stock sells — gross | +8.9444B |
| Stock sells — fee+tax | +0.0253B |
| **Net stock realized P&L** | **-4.8229B** |
| ETF buys — share cost | +71.8611B |
| ETF buys — friction | +0.1078B |
| ETF sells — gross | +26.7923B |
| ETF sells — friction | +0.0402B |
| **Net ETF cash flow** | **-45.2167B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VIC (BAL) | +2.654B | +2.791B | +0.136B | +5.29% |
| E1VFVN30 (BAL) | +0.071B | +0.073B | +0.002B | +3.01% |
| E1VFVN30 (BAL) | +0.134B | +0.127B | -0.007B | -5.46% |
| E1VFVN30 (BAL) | +2.129B | +2.013B | -0.116B | -5.46% |
| E1VFVN30 (BAL) | +0.514B | +0.475B | -0.039B | -7.55% |
| E1VFVN30 (BAL) | +2.166B | +2.021B | -0.145B | -6.71% |
| E1VFVN30 (BAL) | +0.537B | +0.503B | -0.034B | -6.25% |
| E1VFVN30 (BAL) | +2.460B | +2.325B | -0.136B | -5.52% |
| E1VFVN30 (BAL) | +1.145B | +1.077B | -0.068B | -5.91% |
| E1VFVN30 (BAL) | +0.507B | +0.481B | -0.026B | -5.15% |
| E1VFVN30 (BAL) | +2.077B | +1.978B | -0.099B | -4.75% |
| E1VFVN30 (BAL) | +0.630B | +0.602B | -0.028B | -4.45% |
| E1VFVN30 (BAL) | +2.634B | +2.498B | -0.136B | -5.15% |
| E1VFVN30 (BAL) | +0.961B | +0.980B | +0.019B | +1.98% |
| E1VFVN30 (BAL) | +2.012B | +1.957B | -0.054B | -2.70% |
| E1VFVN30 (BAL) | +0.615B | +0.590B | -0.025B | -4.07% |
| E1VFVN30 (BAL) | +1.669B | +1.664B | -0.004B | -0.26% |
| E1VFVN30 (BAL) | +1.672B | +1.668B | -0.004B | -0.24% |
| E1VFVN30 (VN30) | +25.000B | +25.752B | +0.752B | +3.01% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -4.823B |
| + ETF net cash flow + MTM | +1.568B |
| + Stock unrealized MTM | +2.791B (cost 2.654B → realized would be +0.136B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +13.7421B |
| + Stock sells (sell_amount - fee in) | +8.9192B |
| - ETF buys (buy_amount + fee out) | +71.9689B |
| + ETF sells (sell_amount - fee in) | +26.7521B |
| = Expected end cash (from transactions only) | -0.0396B |
| Actual end cash (from logs) | -0.0422B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0026B** |
| Actual end ETF balance (still in cash_etf) | +46.7843B |
| Open stock positions mark value | +2.7906B |
| = **Final NAV (cash + ETF + open stocks)** | **+51.1436B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +13.7215B |
| Stock buys — fee | +0.0206B |
| Stock sells — gross | +8.9444B |
| Stock sells — fee+tax | +0.0253B |
| **Net stock realized P&L** | **-4.8229B** |
| ETF buys — share cost | +71.8611B |
| ETF buys — friction | +0.1078B |
| ETF sells — gross | +26.7923B |
| ETF sells — friction | +0.0402B |
| **Net ETF cash flow** | **-45.2167B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VIC (BAL) | +2.654B | +2.791B | +0.136B | +5.29% |
| E1VFVN30 (BAL) | +0.071B | +0.072B | +0.001B | +2.07% |
| E1VFVN30 (BAL) | +0.134B | +0.125B | -0.008B | -6.33% |
| E1VFVN30 (BAL) | +2.129B | +1.995B | -0.135B | -6.33% |
| E1VFVN30 (BAL) | +0.514B | +0.471B | -0.043B | -8.40% |
| E1VFVN30 (BAL) | +2.166B | +2.002B | -0.164B | -7.57% |
| E1VFVN30 (BAL) | +0.537B | +0.499B | -0.038B | -7.11% |
| E1VFVN30 (BAL) | +2.460B | +2.303B | -0.157B | -6.38% |
| E1VFVN30 (BAL) | +1.145B | +1.067B | -0.077B | -6.77% |
| E1VFVN30 (BAL) | +0.507B | +0.476B | -0.030B | -6.01% |
| E1VFVN30 (BAL) | +2.077B | +1.960B | -0.117B | -5.62% |
| E1VFVN30 (BAL) | +0.630B | +0.596B | -0.034B | -5.33% |
| E1VFVN30 (BAL) | +2.634B | +2.476B | -0.158B | -6.01% |
| E1VFVN30 (BAL) | +0.961B | +0.971B | +0.010B | +1.05% |
| E1VFVN30 (BAL) | +2.012B | +1.939B | -0.072B | -3.59% |
| E1VFVN30 (BAL) | +0.615B | +0.585B | -0.030B | -4.95% |
| E1VFVN30 (BAL) | +1.669B | +1.649B | -0.020B | -1.18% |
| E1VFVN30 (BAL) | +1.672B | +1.652B | -0.019B | -1.15% |
| E1VFVN30 (VN30) | +25.000B | +25.516B | +0.516B | +2.07% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -4.823B |
| + ETF net cash flow + MTM | +1.140B |
| + Stock unrealized MTM | +2.791B (cost 2.654B → realized would be +0.136B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +13.7421B |
| + Stock sells (sell_amount - fee in) | +8.9192B |
| - ETF buys (buy_amount + fee out) | +71.9689B |
| + ETF sells (sell_amount - fee in) | +26.7521B |
| = Expected end cash (from transactions only) | -0.0396B |
| Actual end cash (from logs) | -0.0422B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0026B** |
| Actual end ETF balance (still in cash_etf) | +46.3566B |
| Open stock positions mark value | +2.7906B |
| = **Final NAV (cash + ETF + open stocks)** | **+50.6899B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +12.0097B |
| Stock buys — fee | +0.0180B |
| Stock sells — gross | +8.9444B |
| Stock sells — fee+tax | +0.0253B |
| **Net stock realized P&L** | **-3.1086B** |
| ETF buys — share cost | +71.0217B |
| ETF buys — friction | +0.1065B |
| ETF sells — gross | +24.2323B |
| ETF sells — friction | +0.0363B |
| **Net ETF cash flow** | **-46.9323B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VIC (BAL) | +2.654B | +2.802B | +0.148B | +5.72% |
| E1VFVN30 (BAL) | +2.550B | +2.552B | +0.002B | +0.09% |
| E1VFVN30 (BAL) | +0.134B | +0.123B | -0.011B | -8.14% |
| E1VFVN30 (BAL) | +2.129B | +1.956B | -0.173B | -8.14% |
| E1VFVN30 (BAL) | +0.514B | +0.462B | -0.052B | -10.17% |
| E1VFVN30 (BAL) | +2.166B | +1.964B | -0.203B | -9.35% |
| E1VFVN30 (BAL) | +0.537B | +0.489B | -0.048B | -8.90% |
| E1VFVN30 (BAL) | +2.460B | +2.259B | -0.202B | -8.19% |
| E1VFVN30 (BAL) | +1.145B | +1.047B | -0.098B | -8.57% |
| E1VFVN30 (BAL) | +0.507B | +0.467B | -0.040B | -7.83% |
| E1VFVN30 (BAL) | +2.077B | +1.922B | -0.155B | -7.44% |
| E1VFVN30 (BAL) | +0.630B | +0.585B | -0.045B | -7.16% |
| E1VFVN30 (BAL) | +2.634B | +2.428B | -0.206B | -7.83% |
| E1VFVN30 (BAL) | +0.961B | +0.952B | -0.009B | -0.90% |
| E1VFVN30 (BAL) | +2.012B | +1.902B | -0.110B | -5.45% |
| E1VFVN30 (BAL) | +0.615B | +0.574B | -0.042B | -6.79% |
| E1VFVN30 (BAL) | +2.501B | +2.425B | -0.077B | -3.06% |
| E1VFVN30 (VN30) | +25.000B | +25.023B | +0.023B | +0.09% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -3.109B |
| + ETF net cash flow + MTM | +0.195B |
| + Stock unrealized MTM | +2.802B (cost 2.654B → realized would be +0.148B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +12.0278B |
| + Stock sells (sell_amount - fee in) | +8.9192B |
| - ETF buys (buy_amount + fee out) | +71.1282B |
| + ETF sells (sell_amount - fee in) | +24.1959B |
| = Expected end cash (from transactions only) | -0.0409B |
| Actual end cash (from logs) | -0.0435B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0026B** |
| Actual end ETF balance (still in cash_etf) | +47.1276B |
| Open stock positions mark value | +2.8022B |
| = **Final NAV (cash + ETF + open stocks)** | **+49.8862B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +16.1671B |
| Stock buys — fee | +0.0243B |
| Stock sells — gross | +8.9444B |
| Stock sells — fee+tax | +0.0253B |
| **Net stock realized P&L** | **-7.2721B** |
| ETF buys — share cost | +71.8611B |
| ETF buys — friction | +0.1078B |
| ETF sells — gross | +29.2477B |
| ETF sells — friction | +0.0439B |
| **Net ETF cash flow** | **-42.7650B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| VIC (BAL) | +2.654B | +2.710B | +0.055B | +2.23% |
| SCL (BAL) | +1.714B | +1.559B | -0.155B | -8.92% |
| TCH (BAL) | +2.449B | +2.446B | -0.004B | -0.00% |
| E1VFVN30 (BAL) | +0.154B | +0.137B | -0.017B | -10.82% |
| E1VFVN30 (BAL) | +2.166B | +1.949B | -0.217B | -10.01% |
| E1VFVN30 (BAL) | +0.537B | +0.485B | -0.051B | -9.57% |
| E1VFVN30 (BAL) | +2.460B | +2.242B | -0.218B | -8.86% |
| E1VFVN30 (BAL) | +1.145B | +1.039B | -0.106B | -9.24% |
| E1VFVN30 (BAL) | +0.507B | +0.464B | -0.043B | -8.50% |
| E1VFVN30 (BAL) | +2.077B | +1.908B | -0.169B | -8.12% |
| E1VFVN30 (BAL) | +0.630B | +0.581B | -0.049B | -7.83% |
| E1VFVN30 (BAL) | +2.634B | +2.410B | -0.224B | -8.50% |
| E1VFVN30 (BAL) | +0.961B | +0.945B | -0.016B | -1.62% |
| E1VFVN30 (BAL) | +2.012B | +1.888B | -0.124B | -6.14% |
| E1VFVN30 (BAL) | +0.615B | +0.569B | -0.046B | -7.47% |
| E1VFVN30 (BAL) | +1.669B | +1.606B | -0.063B | -3.79% |
| E1VFVN30 (BAL) | +1.672B | +1.609B | -0.063B | -3.77% |
| E1VFVN30 (VN30) | +25.000B | +24.841B | -0.159B | -0.64% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -7.272B |
| + ETF net cash flow + MTM | -0.092B |
| + Stock unrealized MTM | +6.714B (cost 6.818B → realized would be -0.104B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +16.1913B |
| + Stock sells (sell_amount - fee in) | +8.9192B |
| - ETF buys (buy_amount + fee out) | +71.9689B |
| + ETF sells (sell_amount - fee in) | +29.2039B |
| = Expected end cash (from transactions only) | -0.0371B |
| Actual end cash (from logs) | -0.0398B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0026B** |
| Actual end ETF balance (still in cash_etf) | +42.6733B |
| Open stock positions mark value | +6.7141B |
| = **Final NAV (cash + ETF + open stocks)** | **+49.3476B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.4636B |
| Stock buys — fee | +0.0217B |
| Stock sells — gross | +11.6366B |
| Stock sells — fee+tax | +0.0320B |
| **Net stock realized P&L** | **-2.8806B** |
| ETF buys — share cost | +73.7071B |
| ETF buys — friction | +0.1106B |
| ETF sells — gross | +26.6972B |
| ETF sells — friction | +0.0400B |
| **Net ETF cash flow** | **-47.1605B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TCH (BAL) | +2.458B | +2.629B | +0.172B | +7.14% |
| E1VFVN30 (BAL) | +0.069B | +0.071B | +0.002B | +2.43% |
| E1VFVN30 (BAL) | +0.134B | +0.126B | -0.008B | -5.99% |
| E1VFVN30 (BAL) | +2.129B | +2.002B | -0.128B | -5.99% |
| E1VFVN30 (BAL) | +0.514B | +0.473B | -0.041B | -8.07% |
| E1VFVN30 (BAL) | +2.166B | +2.010B | -0.157B | -7.24% |
| E1VFVN30 (BAL) | +0.537B | +0.500B | -0.036B | -6.77% |
| E1VFVN30 (BAL) | +2.460B | +2.312B | -0.149B | -6.05% |
| E1VFVN30 (BAL) | +1.145B | +1.071B | -0.074B | -6.44% |
| E1VFVN30 (BAL) | +0.507B | +0.478B | -0.029B | -5.68% |
| E1VFVN30 (BAL) | +2.077B | +1.967B | -0.110B | -5.28% |
| E1VFVN30 (BAL) | +0.630B | +0.599B | -0.031B | -4.99% |
| E1VFVN30 (BAL) | +2.634B | +2.484B | -0.150B | -5.68% |
| E1VFVN30 (BAL) | +0.961B | +0.975B | +0.014B | +1.41% |
| E1VFVN30 (BAL) | +2.012B | +1.946B | -0.065B | -3.24% |
| E1VFVN30 (BAL) | +0.615B | +0.587B | -0.028B | -4.61% |
| E1VFVN30 (BAL) | +2.501B | +2.481B | -0.020B | -0.79% |
| E1VFVN30 (BAL) | +2.685B | +2.685B | +0.000B | +0.00% |
| E1VFVN30 (VN30) | +25.000B | +25.608B | +0.608B | +2.43% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.881B |
| + ETF net cash flow + MTM | +1.213B |
| + Stock unrealized MTM | +2.629B (cost 2.458B → realized would be +0.172B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4853B |
| + Stock sells (sell_amount - fee in) | +11.6046B |
| - ETF buys (buy_amount + fee out) | +73.8177B |
| + ETF sells (sell_amount - fee in) | +26.6572B |
| = Expected end cash (from transactions only) | -0.0412B |
| Actual end cash (from logs) | -0.0438B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0026B** |
| Actual end ETF balance (still in cash_etf) | +48.3733B |
| Open stock positions mark value | +2.6291B |
| = **Final NAV (cash + ETF + open stocks)** | **+50.9585B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.4636B |
| Stock buys — fee | +0.0217B |
| Stock sells — gross | +11.6366B |
| Stock sells — fee+tax | +0.0320B |
| **Net stock realized P&L** | **-2.8806B** |
| ETF buys — share cost | +73.7071B |
| ETF buys — friction | +0.1106B |
| ETF sells — gross | +26.6972B |
| ETF sells — friction | +0.0400B |
| **Net ETF cash flow** | **-47.1605B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TCH (BAL) | +2.458B | +2.681B | +0.223B | +9.24% |
| E1VFVN30 (BAL) | +0.069B | +0.070B | +0.002B | +2.19% |
| E1VFVN30 (BAL) | +0.134B | +0.126B | -0.008B | -6.22% |
| E1VFVN30 (BAL) | +2.129B | +1.997B | -0.132B | -6.22% |
| E1VFVN30 (BAL) | +0.514B | +0.472B | -0.043B | -8.29% |
| E1VFVN30 (BAL) | +2.166B | +2.005B | -0.162B | -7.46% |
| E1VFVN30 (BAL) | +0.537B | +0.499B | -0.038B | -6.99% |
| E1VFVN30 (BAL) | +2.460B | +2.306B | -0.154B | -6.27% |
| E1VFVN30 (BAL) | +1.145B | +1.068B | -0.076B | -6.66% |
| E1VFVN30 (BAL) | +0.507B | +0.477B | -0.030B | -5.90% |
| E1VFVN30 (BAL) | +2.077B | +1.962B | -0.114B | -5.51% |
| E1VFVN30 (BAL) | +0.630B | +0.597B | -0.033B | -5.21% |
| E1VFVN30 (BAL) | +2.634B | +2.479B | -0.155B | -5.90% |
| E1VFVN30 (BAL) | +0.961B | +0.972B | +0.011B | +1.17% |
| E1VFVN30 (BAL) | +2.012B | +1.942B | -0.070B | -3.47% |
| E1VFVN30 (BAL) | +0.615B | +0.586B | -0.030B | -4.84% |
| E1VFVN30 (BAL) | +2.501B | +2.475B | -0.026B | -1.03% |
| E1VFVN30 (BAL) | +2.685B | +2.679B | -0.006B | -0.24% |
| E1VFVN30 (VN30) | +25.000B | +25.547B | +0.547B | +2.19% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.881B |
| + ETF net cash flow + MTM | +1.098B |
| + Stock unrealized MTM | +2.681B (cost 2.458B → realized would be +0.223B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4853B |
| + Stock sells (sell_amount - fee in) | +11.6046B |
| - ETF buys (buy_amount + fee out) | +73.8177B |
| + ETF sells (sell_amount - fee in) | +26.6572B |
| = Expected end cash (from transactions only) | -0.0412B |
| Actual end cash (from logs) | -0.0438B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0027B** |
| Actual end ETF balance (still in cash_etf) | +48.2585B |
| Open stock positions mark value | +2.6806B |
| = **Final NAV (cash + ETF + open stocks)** | **+50.8953B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.4636B |
| Stock buys — fee | +0.0217B |
| Stock sells — gross | +11.6366B |
| Stock sells — fee+tax | +0.0320B |
| **Net stock realized P&L** | **-2.8806B** |
| ETF buys — share cost | +73.7071B |
| ETF buys — friction | +0.1106B |
| ETF sells — gross | +26.6972B |
| ETF sells — friction | +0.0400B |
| **Net ETF cash flow** | **-47.1605B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TCH (BAL) | +2.458B | +2.784B | +0.326B | +13.45% |
| E1VFVN30 (BAL) | +0.069B | +0.070B | +0.001B | +1.67% |
| E1VFVN30 (BAL) | +0.134B | +0.125B | -0.009B | -6.69% |
| E1VFVN30 (BAL) | +2.129B | +1.987B | -0.142B | -6.69% |
| E1VFVN30 (BAL) | +0.514B | +0.469B | -0.045B | -8.75% |
| E1VFVN30 (BAL) | +2.166B | +1.995B | -0.172B | -7.92% |
| E1VFVN30 (BAL) | +0.537B | +0.497B | -0.040B | -7.46% |
| E1VFVN30 (BAL) | +2.460B | +2.294B | -0.166B | -6.74% |
| E1VFVN30 (BAL) | +1.145B | +1.063B | -0.082B | -7.13% |
| E1VFVN30 (BAL) | +0.507B | +0.474B | -0.032B | -6.38% |
| E1VFVN30 (BAL) | +2.077B | +1.952B | -0.124B | -5.98% |
| E1VFVN30 (BAL) | +0.630B | +0.594B | -0.036B | -5.69% |
| E1VFVN30 (BAL) | +2.634B | +2.466B | -0.168B | -6.38% |
| E1VFVN30 (BAL) | +0.961B | +0.967B | +0.006B | +0.66% |
| E1VFVN30 (BAL) | +2.012B | +1.932B | -0.080B | -3.96% |
| E1VFVN30 (BAL) | +0.615B | +0.583B | -0.033B | -5.32% |
| E1VFVN30 (BAL) | +2.501B | +2.463B | -0.038B | -1.53% |
| E1VFVN30 (BAL) | +2.685B | +2.666B | -0.020B | -0.74% |
| E1VFVN30 (VN30) | +25.000B | +25.418B | +0.418B | +1.67% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.881B |
| + ETF net cash flow + MTM | +0.854B |
| + Stock unrealized MTM | +2.784B (cost 2.458B → realized would be +0.326B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4853B |
| + Stock sells (sell_amount - fee in) | +11.6046B |
| - ETF buys (buy_amount + fee out) | +73.8177B |
| + ETF sells (sell_amount - fee in) | +26.6572B |
| = Expected end cash (from transactions only) | -0.0412B |
| Actual end cash (from logs) | -0.0438B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0027B** |
| Actual end ETF balance (still in cash_etf) | +48.0146B |
| Open stock positions mark value | +2.7837B |
| = **Final NAV (cash + ETF + open stocks)** | **+50.7545B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.4636B |
| Stock buys — fee | +0.0217B |
| Stock sells — gross | +11.6366B |
| Stock sells — fee+tax | +0.0320B |
| **Net stock realized P&L** | **-2.8806B** |
| ETF buys — share cost | +73.7071B |
| ETF buys — friction | +0.1106B |
| ETF sells — gross | +26.6972B |
| ETF sells — friction | +0.0400B |
| **Net ETF cash flow** | **-47.1605B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TCH (BAL) | +2.458B | +2.732B | +0.275B | +11.34% |
| E1VFVN30 (BAL) | +0.069B | +0.069B | +0.001B | +0.85% |
| E1VFVN30 (BAL) | +0.134B | +0.124B | -0.010B | -7.44% |
| E1VFVN30 (BAL) | +2.129B | +1.971B | -0.158B | -7.44% |
| E1VFVN30 (BAL) | +0.514B | +0.465B | -0.049B | -9.49% |
| E1VFVN30 (BAL) | +2.166B | +1.979B | -0.188B | -8.67% |
| E1VFVN30 (BAL) | +0.537B | +0.493B | -0.044B | -8.21% |
| E1VFVN30 (BAL) | +2.460B | +2.276B | -0.184B | -7.50% |
| E1VFVN30 (BAL) | +1.145B | +1.054B | -0.090B | -7.88% |
| E1VFVN30 (BAL) | +0.507B | +0.470B | -0.036B | -7.13% |
| E1VFVN30 (BAL) | +2.077B | +1.937B | -0.140B | -6.74% |
| E1VFVN30 (BAL) | +0.630B | +0.589B | -0.041B | -6.45% |
| E1VFVN30 (BAL) | +2.634B | +2.446B | -0.188B | -7.13% |
| E1VFVN30 (BAL) | +0.961B | +0.960B | -0.001B | -0.15% |
| E1VFVN30 (BAL) | +2.012B | +1.916B | -0.095B | -4.73% |
| E1VFVN30 (BAL) | +0.615B | +0.578B | -0.037B | -6.08% |
| E1VFVN30 (BAL) | +2.501B | +2.443B | -0.058B | -2.32% |
| E1VFVN30 (BAL) | +2.685B | +2.644B | -0.041B | -1.54% |
| E1VFVN30 (VN30) | +25.000B | +25.213B | +0.213B | +0.85% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.881B |
| + ETF net cash flow + MTM | +0.467B |
| + Stock unrealized MTM | +2.732B (cost 2.458B → realized would be +0.275B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4853B |
| + Stock sells (sell_amount - fee in) | +11.6046B |
| - ETF buys (buy_amount + fee out) | +73.8177B |
| + ETF sells (sell_amount - fee in) | +26.6572B |
| = Expected end cash (from transactions only) | -0.0412B |
| Actual end cash (from logs) | -0.0439B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0027B** |
| Actual end ETF balance (still in cash_etf) | +47.6273B |
| Open stock positions mark value | +2.7322B |
| = **Final NAV (cash + ETF + open stocks)** | **+50.3156B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.4634B |
| Stock buys — fee | +0.0217B |
| Stock sells — gross | +11.6353B |
| Stock sells — fee+tax | +0.0320B |
| **Net stock realized P&L** | **-2.8818B** |
| ETF buys — share cost | +73.7057B |
| ETF buys — friction | +0.1106B |
| ETF sells — gross | +26.6969B |
| ETF sells — friction | +0.0400B |
| **Net ETF cash flow** | **-47.1594B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TCH (BAL) | +2.457B | +2.804B | +0.347B | +14.29% |
| E1VFVN30 (BAL) | +0.069B | +0.070B | +0.001B | +1.79% |
| E1VFVN30 (BAL) | +0.134B | +0.125B | -0.009B | -6.58% |
| E1VFVN30 (BAL) | +2.129B | +1.989B | -0.140B | -6.58% |
| E1VFVN30 (BAL) | +0.514B | +0.470B | -0.044B | -8.64% |
| E1VFVN30 (BAL) | +2.166B | +1.997B | -0.169B | -7.81% |
| E1VFVN30 (BAL) | +0.537B | +0.497B | -0.039B | -7.35% |
| E1VFVN30 (BAL) | +2.460B | +2.297B | -0.163B | -6.63% |
| E1VFVN30 (BAL) | +1.145B | +1.064B | -0.080B | -7.02% |
| E1VFVN30 (BAL) | +0.507B | +0.475B | -0.032B | -6.27% |
| E1VFVN30 (BAL) | +2.077B | +1.955B | -0.122B | -5.87% |
| E1VFVN30 (BAL) | +0.630B | +0.595B | -0.035B | -5.58% |
| E1VFVN30 (BAL) | +2.634B | +2.469B | -0.165B | -6.27% |
| E1VFVN30 (BAL) | +0.961B | +0.969B | +0.008B | +0.78% |
| E1VFVN30 (BAL) | +2.011B | +1.934B | -0.077B | -3.85% |
| E1VFVN30 (BAL) | +0.615B | +0.583B | -0.032B | -5.21% |
| E1VFVN30 (BAL) | +2.500B | +2.464B | -0.035B | -1.41% |
| E1VFVN30 (BAL) | +2.685B | +2.669B | -0.017B | -0.62% |
| E1VFVN30 (VN30) | +25.000B | +25.448B | +0.448B | +1.79% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.882B |
| + ETF net cash flow + MTM | +0.911B |
| + Stock unrealized MTM | +2.804B (cost 2.457B → realized would be +0.347B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4851B |
| + Stock sells (sell_amount - fee in) | +11.6033B |
| - ETF buys (buy_amount + fee out) | +73.8163B |
| + ETF sells (sell_amount - fee in) | +26.6569B |
| = Expected end cash (from transactions only) | -0.0412B |
| Actual end cash (from logs) | -0.0439B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0027B** |
| Actual end ETF balance (still in cash_etf) | +48.0709B |
| Open stock positions mark value | +2.8042B |
| = **Final NAV (cash + ETF + open stocks)** | **+50.8312B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.4634B |
| Stock buys — fee | +0.0217B |
| Stock sells — gross | +11.6353B |
| Stock sells — fee+tax | +0.0320B |
| **Net stock realized P&L** | **-2.8818B** |
| ETF buys — share cost | +73.7057B |
| ETF buys — friction | +0.1106B |
| ETF sells — gross | +26.6969B |
| ETF sells — friction | +0.0400B |
| **Net ETF cash flow** | **-47.1594B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TCH (BAL) | +2.457B | +2.804B | +0.347B | +14.29% |
| E1VFVN30 (BAL) | +0.069B | +0.070B | +0.001B | +1.46% |
| E1VFVN30 (BAL) | +0.134B | +0.125B | -0.009B | -6.89% |
| E1VFVN30 (BAL) | +2.129B | +1.983B | -0.147B | -6.89% |
| E1VFVN30 (BAL) | +0.514B | +0.468B | -0.046B | -8.94% |
| E1VFVN30 (BAL) | +2.166B | +1.991B | -0.176B | -8.12% |
| E1VFVN30 (BAL) | +0.537B | +0.496B | -0.041B | -7.66% |
| E1VFVN30 (BAL) | +2.460B | +2.290B | -0.171B | -6.94% |
| E1VFVN30 (BAL) | +1.145B | +1.061B | -0.084B | -7.33% |
| E1VFVN30 (BAL) | +0.507B | +0.473B | -0.033B | -6.57% |
| E1VFVN30 (BAL) | +2.077B | +1.948B | -0.128B | -6.18% |
| E1VFVN30 (BAL) | +0.630B | +0.593B | -0.037B | -5.89% |
| E1VFVN30 (BAL) | +2.634B | +2.461B | -0.173B | -6.57% |
| E1VFVN30 (BAL) | +0.961B | +0.965B | +0.004B | +0.45% |
| E1VFVN30 (BAL) | +2.011B | +1.928B | -0.084B | -4.16% |
| E1VFVN30 (BAL) | +0.615B | +0.582B | -0.034B | -5.52% |
| E1VFVN30 (BAL) | +2.500B | +2.456B | -0.043B | -1.74% |
| E1VFVN30 (BAL) | +2.685B | +2.660B | -0.025B | -0.95% |
| E1VFVN30 (VN30) | +25.000B | +25.365B | +0.365B | +1.46% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.882B |
| + ETF net cash flow + MTM | +0.754B |
| + Stock unrealized MTM | +2.804B (cost 2.457B → realized would be +0.347B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4851B |
| + Stock sells (sell_amount - fee in) | +11.6033B |
| - ETF buys (buy_amount + fee out) | +73.8163B |
| + ETF sells (sell_amount - fee in) | +26.6569B |
| = Expected end cash (from transactions only) | -0.0412B |
| Actual end cash (from logs) | -0.0439B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0027B** |
| Actual end ETF balance (still in cash_etf) | +47.9131B |
| Open stock positions mark value | +2.8042B |
| = **Final NAV (cash + ETF + open stocks)** | **+50.6734B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.4634B |
| Stock buys — fee | +0.0217B |
| Stock sells — gross | +11.6353B |
| Stock sells — fee+tax | +0.0320B |
| **Net stock realized P&L** | **-2.8818B** |
| ETF buys — share cost | +73.7057B |
| ETF buys — friction | +0.1106B |
| ETF sells — gross | +26.6969B |
| ETF sells — friction | +0.0400B |
| **Net ETF cash flow** | **-47.1594B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TCH (BAL) | +2.457B | +2.784B | +0.326B | +13.45% |
| E1VFVN30 (BAL) | +0.069B | +0.070B | +0.001B | +0.85% |
| E1VFVN30 (BAL) | +0.134B | +0.124B | -0.010B | -7.44% |
| E1VFVN30 (BAL) | +2.129B | +1.971B | -0.158B | -7.44% |
| E1VFVN30 (BAL) | +0.514B | +0.465B | -0.049B | -9.49% |
| E1VFVN30 (BAL) | +2.166B | +1.979B | -0.188B | -8.67% |
| E1VFVN30 (BAL) | +0.537B | +0.493B | -0.044B | -8.21% |
| E1VFVN30 (BAL) | +2.460B | +2.276B | -0.184B | -7.50% |
| E1VFVN30 (BAL) | +1.145B | +1.054B | -0.090B | -7.88% |
| E1VFVN30 (BAL) | +0.507B | +0.470B | -0.036B | -7.13% |
| E1VFVN30 (BAL) | +2.077B | +1.937B | -0.140B | -6.74% |
| E1VFVN30 (BAL) | +0.630B | +0.589B | -0.041B | -6.45% |
| E1VFVN30 (BAL) | +2.634B | +2.446B | -0.188B | -7.13% |
| E1VFVN30 (BAL) | +0.961B | +0.960B | -0.001B | -0.15% |
| E1VFVN30 (BAL) | +2.011B | +1.916B | -0.095B | -4.73% |
| E1VFVN30 (BAL) | +0.615B | +0.578B | -0.037B | -6.08% |
| E1VFVN30 (BAL) | +2.500B | +2.442B | -0.058B | -2.32% |
| E1VFVN30 (BAL) | +2.685B | +2.644B | -0.041B | -1.54% |
| E1VFVN30 (VN30) | +25.000B | +25.213B | +0.213B | +0.85% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.882B |
| + ETF net cash flow + MTM | +0.467B |
| + Stock unrealized MTM | +2.784B (cost 2.457B → realized would be +0.326B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4851B |
| + Stock sells (sell_amount - fee in) | +11.6033B |
| - ETF buys (buy_amount + fee out) | +73.8163B |
| + ETF sells (sell_amount - fee in) | +26.6569B |
| = Expected end cash (from transactions only) | -0.0412B |
| Actual end cash (from logs) | -0.0439B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0028B** |
| Actual end ETF balance (still in cash_etf) | +47.6262B |
| Open stock positions mark value | +2.7836B |
| = **Final NAV (cash + ETF + open stocks)** | **+50.3659B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.4634B |
| Stock buys — fee | +0.0217B |
| Stock sells — gross | +11.6353B |
| Stock sells — fee+tax | +0.0320B |
| **Net stock realized P&L** | **-2.8818B** |
| ETF buys — share cost | +73.7057B |
| ETF buys — friction | +0.1106B |
| ETF sells — gross | +26.6969B |
| ETF sells — friction | +0.0400B |
| **Net ETF cash flow** | **-47.1594B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TCH (BAL) | +2.457B | +2.784B | +0.326B | +13.45% |
| E1VFVN30 (BAL) | +0.069B | +0.070B | +0.001B | +1.31% |
| E1VFVN30 (BAL) | +0.134B | +0.125B | -0.009B | -7.03% |
| E1VFVN30 (BAL) | +2.129B | +1.980B | -0.150B | -7.03% |
| E1VFVN30 (BAL) | +0.514B | +0.467B | -0.047B | -9.08% |
| E1VFVN30 (BAL) | +2.166B | +1.988B | -0.179B | -8.25% |
| E1VFVN30 (BAL) | +0.537B | +0.495B | -0.042B | -7.80% |
| E1VFVN30 (BAL) | +2.460B | +2.286B | -0.174B | -7.08% |
| E1VFVN30 (BAL) | +1.145B | +1.059B | -0.085B | -7.46% |
| E1VFVN30 (BAL) | +0.507B | +0.473B | -0.034B | -6.71% |
| E1VFVN30 (BAL) | +2.077B | +1.945B | -0.131B | -6.32% |
| E1VFVN30 (BAL) | +0.630B | +0.592B | -0.038B | -6.03% |
| E1VFVN30 (BAL) | +2.634B | +2.457B | -0.177B | -6.71% |
| E1VFVN30 (BAL) | +0.961B | +0.964B | +0.003B | +0.30% |
| E1VFVN30 (BAL) | +2.011B | +1.925B | -0.087B | -4.30% |
| E1VFVN30 (BAL) | +0.615B | +0.581B | -0.035B | -5.66% |
| E1VFVN30 (BAL) | +2.500B | +2.453B | -0.047B | -1.88% |
| E1VFVN30 (BAL) | +2.685B | +2.656B | -0.029B | -1.10% |
| E1VFVN30 (VN30) | +25.000B | +25.327B | +0.327B | +1.31% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.882B |
| + ETF net cash flow + MTM | +0.682B |
| + Stock unrealized MTM | +2.784B (cost 2.457B → realized would be +0.326B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4851B |
| + Stock sells (sell_amount - fee in) | +11.6033B |
| - ETF buys (buy_amount + fee out) | +73.8163B |
| + ETF sells (sell_amount - fee in) | +26.6569B |
| = Expected end cash (from transactions only) | -0.0412B |
| Actual end cash (from logs) | -0.0439B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0028B** |
| Actual end ETF balance (still in cash_etf) | +47.8413B |
| Open stock positions mark value | +2.7836B |
| = **Final NAV (cash + ETF + open stocks)** | **+50.5810B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.4634B |
| Stock buys — fee | +0.0217B |
| Stock sells — gross | +11.6353B |
| Stock sells — fee+tax | +0.0320B |
| **Net stock realized P&L** | **-2.8818B** |
| ETF buys — share cost | +73.7057B |
| ETF buys — friction | +0.1106B |
| ETF sells — gross | +26.6969B |
| ETF sells — friction | +0.0400B |
| **Net ETF cash flow** | **-47.1594B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TCH (BAL) | +2.457B | +2.691B | +0.233B | +9.66% |
| E1VFVN30 (BAL) | +0.069B | +0.070B | +0.001B | +1.06% |
| E1VFVN30 (BAL) | +0.134B | +0.124B | -0.010B | -7.25% |
| E1VFVN30 (BAL) | +2.129B | +1.975B | -0.154B | -7.25% |
| E1VFVN30 (BAL) | +0.514B | +0.466B | -0.048B | -9.30% |
| E1VFVN30 (BAL) | +2.166B | +1.983B | -0.184B | -8.47% |
| E1VFVN30 (BAL) | +0.537B | +0.494B | -0.043B | -8.02% |
| E1VFVN30 (BAL) | +2.460B | +2.281B | -0.180B | -7.30% |
| E1VFVN30 (BAL) | +1.145B | +1.057B | -0.088B | -7.69% |
| E1VFVN30 (BAL) | +0.507B | +0.471B | -0.035B | -6.94% |
| E1VFVN30 (BAL) | +2.077B | +1.941B | -0.136B | -6.54% |
| E1VFVN30 (BAL) | +0.630B | +0.591B | -0.039B | -6.26% |
| E1VFVN30 (BAL) | +2.634B | +2.451B | -0.183B | -6.94% |
| E1VFVN30 (BAL) | +0.961B | +0.962B | +0.001B | +0.06% |
| E1VFVN30 (BAL) | +2.011B | +1.920B | -0.091B | -4.53% |
| E1VFVN30 (BAL) | +0.615B | +0.579B | -0.036B | -5.88% |
| E1VFVN30 (BAL) | +2.500B | +2.447B | -0.053B | -2.12% |
| E1VFVN30 (BAL) | +2.685B | +2.650B | -0.036B | -1.33% |
| E1VFVN30 (VN30) | +25.000B | +25.266B | +0.266B | +1.06% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.882B |
| + ETF net cash flow + MTM | +0.567B |
| + Stock unrealized MTM | +2.691B (cost 2.457B → realized would be +0.233B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4851B |
| + Stock sells (sell_amount - fee in) | +11.6033B |
| - ETF buys (buy_amount + fee out) | +73.8163B |
| + ETF sells (sell_amount - fee in) | +26.6569B |
| = Expected end cash (from transactions only) | -0.0412B |
| Actual end cash (from logs) | -0.0440B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0028B** |
| Actual end ETF balance (still in cash_etf) | +47.7266B |
| Open stock positions mark value | +2.6908B |
| = **Final NAV (cash + ETF + open stocks)** | **+50.3735B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.4634B |
| Stock buys — fee | +0.0217B |
| Stock sells — gross | +11.6353B |
| Stock sells — fee+tax | +0.0320B |
| **Net stock realized P&L** | **-2.8818B** |
| ETF buys — share cost | +73.7057B |
| ETF buys — friction | +0.1106B |
| ETF sells — gross | +26.6969B |
| ETF sells — friction | +0.0400B |
| **Net ETF cash flow** | **-47.1594B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TCH (BAL) | +2.457B | +2.732B | +0.275B | +11.34% |
| E1VFVN30 (BAL) | +0.069B | +0.070B | +0.001B | +0.94% |
| E1VFVN30 (BAL) | +0.134B | +0.124B | -0.010B | -7.36% |
| E1VFVN30 (BAL) | +2.129B | +1.973B | -0.157B | -7.36% |
| E1VFVN30 (BAL) | +0.514B | +0.466B | -0.048B | -9.41% |
| E1VFVN30 (BAL) | +2.166B | +1.980B | -0.186B | -8.58% |
| E1VFVN30 (BAL) | +0.537B | +0.493B | -0.044B | -8.13% |
| E1VFVN30 (BAL) | +2.460B | +2.278B | -0.182B | -7.41% |
| E1VFVN30 (BAL) | +1.145B | +1.055B | -0.089B | -7.80% |
| E1VFVN30 (BAL) | +0.507B | +0.471B | -0.036B | -7.05% |
| E1VFVN30 (BAL) | +2.077B | +1.938B | -0.138B | -6.66% |
| E1VFVN30 (BAL) | +0.630B | +0.590B | -0.040B | -6.37% |
| E1VFVN30 (BAL) | +2.634B | +2.448B | -0.186B | -7.05% |
| E1VFVN30 (BAL) | +0.961B | +0.960B | -0.001B | -0.06% |
| E1VFVN30 (BAL) | +2.011B | +1.918B | -0.093B | -4.65% |
| E1VFVN30 (BAL) | +0.615B | +0.579B | -0.037B | -6.00% |
| E1VFVN30 (BAL) | +2.500B | +2.444B | -0.056B | -2.24% |
| E1VFVN30 (BAL) | +2.685B | +2.646B | -0.039B | -1.45% |
| E1VFVN30 (VN30) | +25.000B | +25.235B | +0.235B | +0.94% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.882B |
| + ETF net cash flow + MTM | +0.510B |
| + Stock unrealized MTM | +2.732B (cost 2.457B → realized would be +0.275B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4851B |
| + Stock sells (sell_amount - fee in) | +11.6033B |
| - ETF buys (buy_amount + fee out) | +73.8163B |
| + ETF sells (sell_amount - fee in) | +26.6569B |
| = Expected end cash (from transactions only) | -0.0412B |
| Actual end cash (from logs) | -0.0440B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0028B** |
| Actual end ETF balance (still in cash_etf) | +47.6692B |
| Open stock positions mark value | +2.7321B |
| = **Final NAV (cash + ETF + open stocks)** | **+50.3573B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.4634B |
| Stock buys — fee | +0.0217B |
| Stock sells — gross | +11.6353B |
| Stock sells — fee+tax | +0.0320B |
| **Net stock realized P&L** | **-2.8818B** |
| ETF buys — share cost | +73.7057B |
| ETF buys — friction | +0.1106B |
| ETF sells — gross | +26.6969B |
| ETF sells — friction | +0.0400B |
| **Net ETF cash flow** | **-47.1594B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TCH (BAL) | +2.457B | +2.753B | +0.295B | +12.18% |
| E1VFVN30 (BAL) | +0.069B | +0.068B | -0.001B | -0.97% |
| E1VFVN30 (BAL) | +0.134B | +0.122B | -0.012B | -9.12% |
| E1VFVN30 (BAL) | +2.129B | +1.935B | -0.194B | -9.12% |
| E1VFVN30 (BAL) | +0.514B | +0.457B | -0.057B | -11.12% |
| E1VFVN30 (BAL) | +2.166B | +1.943B | -0.223B | -10.32% |
| E1VFVN30 (BAL) | +0.537B | +0.484B | -0.053B | -9.87% |
| E1VFVN30 (BAL) | +2.460B | +2.235B | -0.226B | -9.17% |
| E1VFVN30 (BAL) | +1.145B | +1.035B | -0.109B | -9.54% |
| E1VFVN30 (BAL) | +0.507B | +0.462B | -0.045B | -8.81% |
| E1VFVN30 (BAL) | +2.077B | +1.902B | -0.175B | -8.43% |
| E1VFVN30 (BAL) | +0.630B | +0.579B | -0.051B | -8.14% |
| E1VFVN30 (BAL) | +2.634B | +2.402B | -0.232B | -8.81% |
| E1VFVN30 (BAL) | +0.961B | +0.942B | -0.019B | -1.95% |
| E1VFVN30 (BAL) | +2.011B | +1.882B | -0.130B | -6.46% |
| E1VFVN30 (BAL) | +0.615B | +0.568B | -0.048B | -7.78% |
| E1VFVN30 (BAL) | +2.500B | +2.398B | -0.102B | -4.09% |
| E1VFVN30 (BAL) | +2.685B | +2.596B | -0.089B | -3.32% |
| E1VFVN30 (VN30) | +25.000B | +24.757B | -0.243B | -0.97% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.882B |
| + ETF net cash flow + MTM | -0.394B |
| + Stock unrealized MTM | +2.753B (cost 2.457B → realized would be +0.295B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4851B |
| + Stock sells (sell_amount - fee in) | +11.6033B |
| - ETF buys (buy_amount + fee out) | +73.8163B |
| + ETF sells (sell_amount - fee in) | +26.6569B |
| = Expected end cash (from transactions only) | -0.0412B |
| Actual end cash (from logs) | -0.0440B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0028B** |
| Actual end ETF balance (still in cash_etf) | +46.7654B |
| Open stock positions mark value | +2.7527B |
| = **Final NAV (cash + ETF + open stocks)** | **+49.4741B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.4634B |
| Stock buys — fee | +0.0217B |
| Stock sells — gross | +11.6353B |
| Stock sells — fee+tax | +0.0320B |
| **Net stock realized P&L** | **-2.8818B** |
| ETF buys — share cost | +73.7057B |
| ETF buys — friction | +0.1106B |
| ETF sells — gross | +26.6969B |
| ETF sells — friction | +0.0400B |
| **Net ETF cash flow** | **-47.1594B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TCH (BAL) | +2.457B | +2.732B | +0.275B | +11.34% |
| E1VFVN30 (BAL) | +0.069B | +0.068B | -0.001B | -1.61% |
| E1VFVN30 (BAL) | +0.134B | +0.121B | -0.013B | -9.70% |
| E1VFVN30 (BAL) | +2.129B | +1.923B | -0.207B | -9.70% |
| E1VFVN30 (BAL) | +0.514B | +0.454B | -0.060B | -11.70% |
| E1VFVN30 (BAL) | +2.166B | +1.930B | -0.236B | -10.89% |
| E1VFVN30 (BAL) | +0.537B | +0.481B | -0.056B | -10.45% |
| E1VFVN30 (BAL) | +2.460B | +2.220B | -0.240B | -9.75% |
| E1VFVN30 (BAL) | +1.145B | +1.029B | -0.116B | -10.13% |
| E1VFVN30 (BAL) | +0.507B | +0.459B | -0.048B | -9.40% |
| E1VFVN30 (BAL) | +2.077B | +1.889B | -0.187B | -9.02% |
| E1VFVN30 (BAL) | +0.630B | +0.575B | -0.055B | -8.73% |
| E1VFVN30 (BAL) | +2.634B | +2.386B | -0.248B | -9.40% |
| E1VFVN30 (BAL) | +0.961B | +0.936B | -0.025B | -2.59% |
| E1VFVN30 (BAL) | +2.011B | +1.869B | -0.142B | -7.06% |
| E1VFVN30 (BAL) | +0.615B | +0.564B | -0.052B | -8.37% |
| E1VFVN30 (BAL) | +2.500B | +2.382B | -0.118B | -4.71% |
| E1VFVN30 (BAL) | +2.685B | +2.580B | -0.106B | -3.94% |
| E1VFVN30 (VN30) | +25.000B | +24.598B | -0.402B | -1.61% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.882B |
| + ETF net cash flow + MTM | -0.695B |
| + Stock unrealized MTM | +2.732B (cost 2.457B → realized would be +0.275B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4851B |
| + Stock sells (sell_amount - fee in) | +11.6033B |
| - ETF buys (buy_amount + fee out) | +73.8163B |
| + ETF sells (sell_amount - fee in) | +26.6569B |
| = Expected end cash (from transactions only) | -0.0412B |
| Actual end cash (from logs) | -0.0440B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0028B** |
| Actual end ETF balance (still in cash_etf) | +46.4642B |
| Open stock positions mark value | +2.7321B |
| = **Final NAV (cash + ETF + open stocks)** | **+49.1523B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.4634B |
| Stock buys — fee | +0.0217B |
| Stock sells — gross | +11.6353B |
| Stock sells — fee+tax | +0.0320B |
| **Net stock realized P&L** | **-2.8818B** |
| ETF buys — share cost | +73.7057B |
| ETF buys — friction | +0.1106B |
| ETF sells — gross | +26.6969B |
| ETF sells — friction | +0.0400B |
| **Net ETF cash flow** | **-47.1594B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TCH (BAL) | +2.457B | +2.866B | +0.409B | +16.81% |
| E1VFVN30 (BAL) | +0.069B | +0.068B | -0.001B | -1.28% |
| E1VFVN30 (BAL) | +0.134B | +0.121B | -0.013B | -9.40% |
| E1VFVN30 (BAL) | +2.129B | +1.929B | -0.200B | -9.40% |
| E1VFVN30 (BAL) | +0.514B | +0.456B | -0.059B | -11.40% |
| E1VFVN30 (BAL) | +2.166B | +1.937B | -0.229B | -10.59% |
| E1VFVN30 (BAL) | +0.537B | +0.482B | -0.054B | -10.15% |
| E1VFVN30 (BAL) | +2.460B | +2.228B | -0.232B | -9.45% |
| E1VFVN30 (BAL) | +1.145B | +1.032B | -0.112B | -9.82% |
| E1VFVN30 (BAL) | +0.507B | +0.461B | -0.046B | -9.09% |
| E1VFVN30 (BAL) | +2.077B | +1.896B | -0.181B | -8.71% |
| E1VFVN30 (BAL) | +0.630B | +0.577B | -0.053B | -8.42% |
| E1VFVN30 (BAL) | +2.634B | +2.395B | -0.239B | -9.09% |
| E1VFVN30 (BAL) | +0.961B | +0.939B | -0.022B | -2.26% |
| E1VFVN30 (BAL) | +2.011B | +1.876B | -0.136B | -6.74% |
| E1VFVN30 (BAL) | +0.615B | +0.566B | -0.050B | -8.06% |
| E1VFVN30 (BAL) | +2.500B | +2.390B | -0.110B | -4.38% |
| E1VFVN30 (BAL) | +2.685B | +2.588B | -0.097B | -3.62% |
| E1VFVN30 (VN30) | +25.000B | +24.681B | -0.319B | -1.28% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.882B |
| + ETF net cash flow + MTM | -0.537B |
| + Stock unrealized MTM | +2.866B (cost 2.457B → realized would be +0.409B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4851B |
| + Stock sells (sell_amount - fee in) | +11.6033B |
| - ETF buys (buy_amount + fee out) | +73.8163B |
| + ETF sells (sell_amount - fee in) | +26.6569B |
| = Expected end cash (from transactions only) | -0.0412B |
| Actual end cash (from logs) | -0.0440B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0029B** |
| Actual end ETF balance (still in cash_etf) | +46.6220B |
| Open stock positions mark value | +2.8661B |
| = **Final NAV (cash + ETF + open stocks)** | **+49.4441B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.4634B |
| Stock buys — fee | +0.0217B |
| Stock sells — gross | +11.6353B |
| Stock sells — fee+tax | +0.0320B |
| **Net stock realized P&L** | **-2.8818B** |
| ETF buys — share cost | +73.7057B |
| ETF buys — friction | +0.1106B |
| ETF sells — gross | +26.6969B |
| ETF sells — friction | +0.0400B |
| **Net ETF cash flow** | **-47.1594B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TCH (BAL) | +2.457B | +2.742B | +0.285B | +11.76% |
| E1VFVN30 (BAL) | +0.069B | +0.068B | -0.001B | -1.43% |
| E1VFVN30 (BAL) | +0.134B | +0.121B | -0.013B | -9.53% |
| E1VFVN30 (BAL) | +2.129B | +1.926B | -0.203B | -9.53% |
| E1VFVN30 (BAL) | +0.514B | +0.455B | -0.059B | -11.53% |
| E1VFVN30 (BAL) | +2.166B | +1.934B | -0.232B | -10.73% |
| E1VFVN30 (BAL) | +0.537B | +0.481B | -0.055B | -10.28% |
| E1VFVN30 (BAL) | +2.460B | +2.224B | -0.236B | -9.58% |
| E1VFVN30 (BAL) | +1.145B | +1.031B | -0.114B | -9.96% |
| E1VFVN30 (BAL) | +0.507B | +0.460B | -0.047B | -9.23% |
| E1VFVN30 (BAL) | +2.077B | +1.893B | -0.184B | -8.85% |
| E1VFVN30 (BAL) | +0.630B | +0.576B | -0.054B | -8.57% |
| E1VFVN30 (BAL) | +2.634B | +2.391B | -0.243B | -9.23% |
| E1VFVN30 (BAL) | +0.961B | +0.938B | -0.023B | -2.41% |
| E1VFVN30 (BAL) | +2.011B | +1.873B | -0.139B | -6.89% |
| E1VFVN30 (BAL) | +0.615B | +0.565B | -0.050B | -8.20% |
| E1VFVN30 (BAL) | +2.500B | +2.386B | -0.113B | -4.53% |
| E1VFVN30 (BAL) | +2.685B | +2.584B | -0.101B | -3.77% |
| E1VFVN30 (VN30) | +25.000B | +24.643B | -0.357B | -1.43% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.882B |
| + ETF net cash flow + MTM | -0.609B |
| + Stock unrealized MTM | +2.742B (cost 2.457B → realized would be +0.285B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4851B |
| + Stock sells (sell_amount - fee in) | +11.6033B |
| - ETF buys (buy_amount + fee out) | +73.8163B |
| + ETF sells (sell_amount - fee in) | +26.6569B |
| = Expected end cash (from transactions only) | -0.0412B |
| Actual end cash (from logs) | -0.0440B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0029B** |
| Actual end ETF balance (still in cash_etf) | +46.5503B |
| Open stock positions mark value | +2.7424B |
| = **Final NAV (cash + ETF + open stocks)** | **+49.2486B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.4634B |
| Stock buys — fee | +0.0217B |
| Stock sells — gross | +11.6353B |
| Stock sells — fee+tax | +0.0320B |
| **Net stock realized P&L** | **-2.8818B** |
| ETF buys — share cost | +73.7057B |
| ETF buys — friction | +0.1106B |
| ETF sells — gross | +26.6969B |
| ETF sells — friction | +0.0400B |
| **Net ETF cash flow** | **-47.1594B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TCH (BAL) | +2.457B | +2.742B | +0.285B | +11.76% |
| E1VFVN30 (BAL) | +0.069B | +0.068B | -0.001B | -1.43% |
| E1VFVN30 (BAL) | +0.134B | +0.121B | -0.013B | -9.53% |
| E1VFVN30 (BAL) | +2.129B | +1.926B | -0.203B | -9.53% |
| E1VFVN30 (BAL) | +0.514B | +0.455B | -0.059B | -11.53% |
| E1VFVN30 (BAL) | +2.166B | +1.934B | -0.232B | -10.73% |
| E1VFVN30 (BAL) | +0.537B | +0.481B | -0.055B | -10.28% |
| E1VFVN30 (BAL) | +2.460B | +2.224B | -0.236B | -9.58% |
| E1VFVN30 (BAL) | +1.145B | +1.031B | -0.114B | -9.96% |
| E1VFVN30 (BAL) | +0.507B | +0.460B | -0.047B | -9.23% |
| E1VFVN30 (BAL) | +2.077B | +1.893B | -0.184B | -8.85% |
| E1VFVN30 (BAL) | +0.630B | +0.576B | -0.054B | -8.57% |
| E1VFVN30 (BAL) | +2.634B | +2.391B | -0.243B | -9.23% |
| E1VFVN30 (BAL) | +0.961B | +0.938B | -0.023B | -2.41% |
| E1VFVN30 (BAL) | +2.011B | +1.873B | -0.139B | -6.89% |
| E1VFVN30 (BAL) | +0.615B | +0.565B | -0.050B | -8.20% |
| E1VFVN30 (BAL) | +2.500B | +2.386B | -0.113B | -4.53% |
| E1VFVN30 (BAL) | +2.685B | +2.584B | -0.101B | -3.77% |
| E1VFVN30 (VN30) | +25.000B | +24.643B | -0.357B | -1.43% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.882B |
| + ETF net cash flow + MTM | -0.609B |
| + Stock unrealized MTM | +2.742B (cost 2.457B → realized would be +0.285B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4851B |
| + Stock sells (sell_amount - fee in) | +11.6033B |
| - ETF buys (buy_amount + fee out) | +73.8163B |
| + ETF sells (sell_amount - fee in) | +26.6569B |
| = Expected end cash (from transactions only) | -0.0412B |
| Actual end cash (from logs) | -0.0440B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0029B** |
| Actual end ETF balance (still in cash_etf) | +46.5503B |
| Open stock positions mark value | +2.7424B |
| = **Final NAV (cash + ETF + open stocks)** | **+49.2486B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.4634B |
| Stock buys — fee | +0.0217B |
| Stock sells — gross | +11.6353B |
| Stock sells — fee+tax | +0.0320B |
| **Net stock realized P&L** | **-2.8818B** |
| ETF buys — share cost | +73.7057B |
| ETF buys — friction | +0.1106B |
| ETF sells — gross | +26.6969B |
| ETF sells — friction | +0.0400B |
| **Net ETF cash flow** | **-47.1594B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TCH (BAL) | +2.457B | +2.650B | +0.192B | +7.98% |
| E1VFVN30 (BAL) | +0.069B | +0.068B | -0.002B | -2.22% |
| E1VFVN30 (BAL) | +0.134B | +0.120B | -0.014B | -10.26% |
| E1VFVN30 (BAL) | +2.129B | +1.911B | -0.218B | -10.26% |
| E1VFVN30 (BAL) | +0.514B | +0.451B | -0.063B | -12.24% |
| E1VFVN30 (BAL) | +2.166B | +1.918B | -0.248B | -11.44% |
| E1VFVN30 (BAL) | +0.537B | +0.478B | -0.059B | -11.00% |
| E1VFVN30 (BAL) | +2.460B | +2.207B | -0.254B | -10.31% |
| E1VFVN30 (BAL) | +1.145B | +1.022B | -0.122B | -10.68% |
| E1VFVN30 (BAL) | +0.507B | +0.456B | -0.050B | -9.96% |
| E1VFVN30 (BAL) | +2.077B | +1.878B | -0.199B | -9.58% |
| E1VFVN30 (BAL) | +0.630B | +0.571B | -0.059B | -9.30% |
| E1VFVN30 (BAL) | +2.634B | +2.372B | -0.262B | -9.96% |
| E1VFVN30 (BAL) | +0.961B | +0.930B | -0.031B | -3.19% |
| E1VFVN30 (BAL) | +2.011B | +1.858B | -0.154B | -7.63% |
| E1VFVN30 (BAL) | +0.615B | +0.560B | -0.055B | -8.94% |
| E1VFVN30 (BAL) | +2.500B | +2.367B | -0.132B | -5.30% |
| E1VFVN30 (BAL) | +2.685B | +2.564B | -0.122B | -4.54% |
| E1VFVN30 (VN30) | +25.000B | +24.446B | -0.554B | -2.22% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.882B |
| + ETF net cash flow + MTM | -0.982B |
| + Stock unrealized MTM | +2.650B (cost 2.457B → realized would be +0.192B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4851B |
| + Stock sells (sell_amount - fee in) | +11.6033B |
| - ETF buys (buy_amount + fee out) | +73.8163B |
| + ETF sells (sell_amount - fee in) | +26.6569B |
| = Expected end cash (from transactions only) | -0.0412B |
| Actual end cash (from logs) | -0.0441B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0029B** |
| Actual end ETF balance (still in cash_etf) | +46.1773B |
| Open stock positions mark value | +2.6496B |
| = **Final NAV (cash + ETF + open stocks)** | **+48.7828B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.4634B |
| Stock buys — fee | +0.0217B |
| Stock sells — gross | +11.6353B |
| Stock sells — fee+tax | +0.0320B |
| **Net stock realized P&L** | **-2.8818B** |
| ETF buys — share cost | +73.7057B |
| ETF buys — friction | +0.1106B |
| ETF sells — gross | +26.6969B |
| ETF sells — friction | +0.0400B |
| **Net ETF cash flow** | **-47.1594B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TCH (BAL) | +2.457B | +2.526B | +0.068B | +2.94% |
| E1VFVN30 (BAL) | +0.069B | +0.066B | -0.003B | -4.31% |
| E1VFVN30 (BAL) | +0.134B | +0.118B | -0.016B | -12.18% |
| E1VFVN30 (BAL) | +2.129B | +1.870B | -0.259B | -12.18% |
| E1VFVN30 (BAL) | +0.514B | +0.442B | -0.073B | -14.12% |
| E1VFVN30 (BAL) | +2.166B | +1.877B | -0.289B | -13.34% |
| E1VFVN30 (BAL) | +0.537B | +0.467B | -0.069B | -12.91% |
| E1VFVN30 (BAL) | +2.460B | +2.159B | -0.301B | -12.23% |
| E1VFVN30 (BAL) | +1.145B | +1.000B | -0.144B | -12.60% |
| E1VFVN30 (BAL) | +0.507B | +0.446B | -0.060B | -11.89% |
| E1VFVN30 (BAL) | +2.077B | +1.837B | -0.239B | -11.52% |
| E1VFVN30 (BAL) | +0.630B | +0.559B | -0.071B | -11.24% |
| E1VFVN30 (BAL) | +2.634B | +2.321B | -0.313B | -11.89% |
| E1VFVN30 (BAL) | +0.961B | +0.910B | -0.051B | -5.26% |
| E1VFVN30 (BAL) | +2.011B | +1.818B | -0.193B | -9.61% |
| E1VFVN30 (BAL) | +0.615B | +0.548B | -0.067B | -10.89% |
| E1VFVN30 (BAL) | +2.500B | +2.317B | -0.183B | -7.33% |
| E1VFVN30 (BAL) | +2.685B | +2.509B | -0.177B | -6.58% |
| E1VFVN30 (VN30) | +25.000B | +23.922B | -1.078B | -4.31% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.882B |
| + ETF net cash flow + MTM | -1.972B |
| + Stock unrealized MTM | +2.526B (cost 2.457B → realized would be +0.068B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4851B |
| + Stock sells (sell_amount - fee in) | +11.6033B |
| - ETF buys (buy_amount + fee out) | +73.8163B |
| + ETF sells (sell_amount - fee in) | +26.6569B |
| = Expected end cash (from transactions only) | -0.0412B |
| Actual end cash (from logs) | -0.0441B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0029B** |
| Actual end ETF balance (still in cash_etf) | +45.1875B |
| Open stock positions mark value | +2.5259B |
| = **Final NAV (cash + ETF + open stocks)** | **+47.6693B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.4634B |
| Stock buys — fee | +0.0217B |
| Stock sells — gross | +11.6353B |
| Stock sells — fee+tax | +0.0320B |
| **Net stock realized P&L** | **-2.8818B** |
| ETF buys — share cost | +73.7057B |
| ETF buys — friction | +0.1106B |
| ETF sells — gross | +26.6969B |
| ETF sells — friction | +0.0400B |
| **Net ETF cash flow** | **-47.1594B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TCH (BAL) | +2.457B | +2.629B | +0.172B | +7.14% |
| E1VFVN30 (BAL) | +0.069B | +0.066B | -0.003B | -4.16% |
| E1VFVN30 (BAL) | +0.134B | +0.118B | -0.016B | -12.04% |
| E1VFVN30 (BAL) | +2.129B | +1.873B | -0.256B | -12.04% |
| E1VFVN30 (BAL) | +0.514B | +0.442B | -0.072B | -13.99% |
| E1VFVN30 (BAL) | +2.166B | +1.880B | -0.286B | -13.20% |
| E1VFVN30 (BAL) | +0.537B | +0.468B | -0.069B | -12.77% |
| E1VFVN30 (BAL) | +2.460B | +2.163B | -0.298B | -12.09% |
| E1VFVN30 (BAL) | +1.145B | +1.002B | -0.143B | -12.46% |
| E1VFVN30 (BAL) | +0.507B | +0.447B | -0.060B | -11.75% |
| E1VFVN30 (BAL) | +2.077B | +1.840B | -0.236B | -11.38% |
| E1VFVN30 (BAL) | +0.630B | +0.560B | -0.070B | -11.10% |
| E1VFVN30 (BAL) | +2.634B | +2.325B | -0.309B | -11.75% |
| E1VFVN30 (BAL) | +0.961B | +0.912B | -0.049B | -5.11% |
| E1VFVN30 (BAL) | +2.011B | +1.821B | -0.190B | -9.47% |
| E1VFVN30 (BAL) | +0.615B | +0.549B | -0.066B | -10.75% |
| E1VFVN30 (BAL) | +2.500B | +2.320B | -0.179B | -7.18% |
| E1VFVN30 (BAL) | +2.685B | +2.513B | -0.173B | -6.44% |
| E1VFVN30 (VN30) | +25.000B | +23.960B | -1.040B | -4.16% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.882B |
| + ETF net cash flow + MTM | -1.900B |
| + Stock unrealized MTM | +2.629B (cost 2.457B → realized would be +0.172B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4851B |
| + Stock sells (sell_amount - fee in) | +11.6033B |
| - ETF buys (buy_amount + fee out) | +73.8163B |
| + ETF sells (sell_amount - fee in) | +26.6569B |
| = Expected end cash (from transactions only) | -0.0412B |
| Actual end cash (from logs) | -0.0441B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0029B** |
| Actual end ETF balance (still in cash_etf) | +45.2592B |
| Open stock positions mark value | +2.6290B |
| = **Final NAV (cash + ETF + open stocks)** | **+47.8441B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.4634B |
| Stock buys — fee | +0.0217B |
| Stock sells — gross | +11.6353B |
| Stock sells — fee+tax | +0.0320B |
| **Net stock realized P&L** | **-2.8818B** |
| ETF buys — share cost | +73.7057B |
| ETF buys — friction | +0.1106B |
| ETF sells — gross | +26.6969B |
| ETF sells — friction | +0.0400B |
| **Net ETF cash flow** | **-47.1594B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TCH (BAL) | +2.457B | +2.598B | +0.141B | +5.88% |
| E1VFVN30 (BAL) | +0.069B | +0.067B | -0.002B | -3.25% |
| E1VFVN30 (BAL) | +0.134B | +0.119B | -0.015B | -11.21% |
| E1VFVN30 (BAL) | +2.129B | +1.891B | -0.239B | -11.21% |
| E1VFVN30 (BAL) | +0.514B | +0.446B | -0.068B | -13.17% |
| E1VFVN30 (BAL) | +2.166B | +1.898B | -0.268B | -12.38% |
| E1VFVN30 (BAL) | +0.537B | +0.473B | -0.064B | -11.94% |
| E1VFVN30 (BAL) | +2.460B | +2.183B | -0.277B | -11.26% |
| E1VFVN30 (BAL) | +1.145B | +1.012B | -0.133B | -11.63% |
| E1VFVN30 (BAL) | +0.507B | +0.451B | -0.055B | -10.91% |
| E1VFVN30 (BAL) | +2.077B | +1.858B | -0.219B | -10.53% |
| E1VFVN30 (BAL) | +0.630B | +0.565B | -0.065B | -10.26% |
| E1VFVN30 (BAL) | +2.634B | +2.347B | -0.287B | -10.91% |
| E1VFVN30 (BAL) | +0.961B | +0.921B | -0.040B | -4.21% |
| E1VFVN30 (BAL) | +2.011B | +1.838B | -0.173B | -8.61% |
| E1VFVN30 (BAL) | +0.615B | +0.555B | -0.061B | -9.90% |
| E1VFVN30 (BAL) | +2.500B | +2.342B | -0.157B | -6.30% |
| E1VFVN30 (BAL) | +2.685B | +2.537B | -0.149B | -5.55% |
| E1VFVN30 (VN30) | +25.000B | +24.187B | -0.813B | -3.25% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.882B |
| + ETF net cash flow + MTM | -1.470B |
| + Stock unrealized MTM | +2.598B (cost 2.457B → realized would be +0.141B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4851B |
| + Stock sells (sell_amount - fee in) | +11.6033B |
| - ETF buys (buy_amount + fee out) | +73.8163B |
| + ETF sells (sell_amount - fee in) | +26.6569B |
| = Expected end cash (from transactions only) | -0.0412B |
| Actual end cash (from logs) | -0.0441B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0029B** |
| Actual end ETF balance (still in cash_etf) | +45.6896B |
| Open stock positions mark value | +2.5980B |
| = **Final NAV (cash + ETF + open stocks)** | **+48.2435B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.4634B |
| Stock buys — fee | +0.0217B |
| Stock sells — gross | +11.6353B |
| Stock sells — fee+tax | +0.0320B |
| **Net stock realized P&L** | **-2.8818B** |
| ETF buys — share cost | +73.7057B |
| ETF buys — friction | +0.1106B |
| ETF sells — gross | +26.6969B |
| ETF sells — friction | +0.0400B |
| **Net ETF cash flow** | **-47.1594B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TCH (BAL) | +2.457B | +2.546B | +0.089B | +3.78% |
| E1VFVN30 (BAL) | +0.069B | +0.067B | -0.002B | -2.46% |
| E1VFVN30 (BAL) | +0.134B | +0.120B | -0.014B | -10.48% |
| E1VFVN30 (BAL) | +2.129B | +1.906B | -0.223B | -10.48% |
| E1VFVN30 (BAL) | +0.514B | +0.450B | -0.064B | -12.46% |
| E1VFVN30 (BAL) | +2.166B | +1.914B | -0.253B | -11.66% |
| E1VFVN30 (BAL) | +0.537B | +0.476B | -0.060B | -11.22% |
| E1VFVN30 (BAL) | +2.460B | +2.201B | -0.259B | -10.53% |
| E1VFVN30 (BAL) | +1.145B | +1.020B | -0.125B | -10.90% |
| E1VFVN30 (BAL) | +0.507B | +0.455B | -0.052B | -10.18% |
| E1VFVN30 (BAL) | +2.077B | +1.873B | -0.204B | -9.80% |
| E1VFVN30 (BAL) | +0.630B | +0.570B | -0.060B | -9.52% |
| E1VFVN30 (BAL) | +2.634B | +2.366B | -0.268B | -10.18% |
| E1VFVN30 (BAL) | +0.961B | +0.928B | -0.033B | -3.43% |
| E1VFVN30 (BAL) | +2.011B | +1.853B | -0.158B | -7.86% |
| E1VFVN30 (BAL) | +0.615B | +0.559B | -0.056B | -9.17% |
| E1VFVN30 (BAL) | +2.500B | +2.361B | -0.138B | -5.53% |
| E1VFVN30 (BAL) | +2.685B | +2.557B | -0.128B | -4.77% |
| E1VFVN30 (VN30) | +25.000B | +24.385B | -0.615B | -2.46% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.882B |
| + ETF net cash flow + MTM | -1.097B |
| + Stock unrealized MTM | +2.546B (cost 2.457B → realized would be +0.089B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4851B |
| + Stock sells (sell_amount - fee in) | +11.6033B |
| - ETF buys (buy_amount + fee out) | +73.8163B |
| + ETF sells (sell_amount - fee in) | +26.6569B |
| = Expected end cash (from transactions only) | -0.0412B |
| Actual end cash (from logs) | -0.0441B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0030B** |
| Actual end ETF balance (still in cash_etf) | +46.0625B |
| Open stock positions mark value | +2.5465B |
| = **Final NAV (cash + ETF + open stocks)** | **+48.5649B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.4634B |
| Stock buys — fee | +0.0217B |
| Stock sells — gross | +11.6353B |
| Stock sells — fee+tax | +0.0320B |
| **Net stock realized P&L** | **-2.8818B** |
| ETF buys — share cost | +73.7057B |
| ETF buys — friction | +0.1106B |
| ETF sells — gross | +26.6969B |
| ETF sells — friction | +0.0400B |
| **Net ETF cash flow** | **-47.1594B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TCH (BAL) | +2.457B | +2.567B | +0.110B | +4.62% |
| E1VFVN30 (BAL) | +0.069B | +0.067B | -0.002B | -3.10% |
| E1VFVN30 (BAL) | +0.134B | +0.119B | -0.015B | -11.07% |
| E1VFVN30 (BAL) | +2.129B | +1.894B | -0.236B | -11.07% |
| E1VFVN30 (BAL) | +0.514B | +0.447B | -0.067B | -13.03% |
| E1VFVN30 (BAL) | +2.166B | +1.901B | -0.265B | -12.24% |
| E1VFVN30 (BAL) | +0.537B | +0.473B | -0.063B | -11.81% |
| E1VFVN30 (BAL) | +2.460B | +2.187B | -0.274B | -11.12% |
| E1VFVN30 (BAL) | +1.145B | +1.013B | -0.131B | -11.49% |
| E1VFVN30 (BAL) | +0.507B | +0.452B | -0.055B | -10.77% |
| E1VFVN30 (BAL) | +2.077B | +1.861B | -0.216B | -10.39% |
| E1VFVN30 (BAL) | +0.630B | +0.566B | -0.064B | -10.12% |
| E1VFVN30 (BAL) | +2.634B | +2.350B | -0.284B | -10.77% |
| E1VFVN30 (BAL) | +0.961B | +0.922B | -0.039B | -4.06% |
| E1VFVN30 (BAL) | +2.011B | +1.841B | -0.170B | -8.46% |
| E1VFVN30 (BAL) | +0.615B | +0.555B | -0.060B | -9.76% |
| E1VFVN30 (BAL) | +2.500B | +2.346B | -0.154B | -6.15% |
| E1VFVN30 (BAL) | +2.685B | +2.541B | -0.145B | -5.40% |
| E1VFVN30 (VN30) | +25.000B | +24.225B | -0.775B | -3.10% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.882B |
| + ETF net cash flow + MTM | -1.398B |
| + Stock unrealized MTM | +2.567B (cost 2.457B → realized would be +0.110B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4851B |
| + Stock sells (sell_amount - fee in) | +11.6033B |
| - ETF buys (buy_amount + fee out) | +73.8163B |
| + ETF sells (sell_amount - fee in) | +26.6569B |
| = Expected end cash (from transactions only) | -0.0412B |
| Actual end cash (from logs) | -0.0441B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0030B** |
| Actual end ETF balance (still in cash_etf) | +45.7613B |
| Open stock positions mark value | +2.5671B |
| = **Final NAV (cash + ETF + open stocks)** | **+48.2842B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).

## Cash-Flow Reconciliation (verifiable from transactions.csv)

All numbers below derive ONLY from the transactions CSV. The MTM_UNREALIZED
rows (flagged in `reason` column) are phantom mark-to-market entries used by
analyze_portfolio.py to compute unrealized P&L on open positions — they are NOT
real trades. Filter `reason != 'MTM_UNREALIZED'` to see only real broker activity.

### Schema (per user 2026-05-18)

- `buy_amount` = cost of shares (clean, no fee)
- `sell_amount` = gross from sale (clean, no fee deducted)
- `fee` = transaction cost (buy: 0.15% broker; sell: 0.15% broker + 0.1% PIT tax)
- **Cash deducted on buy = buy_amount + fee**
- **Cash received on sell = sell_amount - fee**
- `deposit_annual=0` (no overnight interest)

### Real activity (excludes MTM_UNREALIZED phantoms)

| Category | Amount |
|---|---|
| Stock buys — share cost | +14.4634B |
| Stock buys — fee | +0.0217B |
| Stock sells — gross | +11.6353B |
| Stock sells — fee+tax | +0.0320B |
| **Net stock realized P&L** | **-2.8818B** |
| ETF buys — share cost | +73.7057B |
| ETF buys — friction | +0.1106B |
| ETF sells — gross | +26.6969B |
| ETF sells — friction | +0.0400B |
| **Net ETF cash flow** | **-47.1594B** |

### Open positions at end of period (unrealized)

| Position | Cost basis | Current value | Unrealized P&L | Return |
|---|---|---|---|---|
| TCH (BAL) | +2.457B | +2.557B | +0.099B | +4.20% |
| E1VFVN30 (BAL) | +0.069B | +0.067B | -0.002B | -3.40% |
| E1VFVN30 (BAL) | +0.134B | +0.119B | -0.015B | -11.35% |
| E1VFVN30 (BAL) | +2.129B | +1.888B | -0.242B | -11.35% |
| E1VFVN30 (BAL) | +0.514B | +0.446B | -0.068B | -13.30% |
| E1VFVN30 (BAL) | +2.166B | +1.895B | -0.271B | -12.52% |
| E1VFVN30 (BAL) | +0.537B | +0.472B | -0.065B | -12.08% |
| E1VFVN30 (BAL) | +2.460B | +2.180B | -0.280B | -11.40% |
| E1VFVN30 (BAL) | +1.145B | +1.010B | -0.135B | -11.76% |
| E1VFVN30 (BAL) | +0.507B | +0.451B | -0.056B | -11.05% |
| E1VFVN30 (BAL) | +2.077B | +1.855B | -0.222B | -10.67% |
| E1VFVN30 (BAL) | +0.630B | +0.564B | -0.066B | -10.40% |
| E1VFVN30 (BAL) | +2.634B | +2.343B | -0.291B | -11.05% |
| E1VFVN30 (BAL) | +0.961B | +0.919B | -0.042B | -4.36% |
| E1VFVN30 (BAL) | +2.011B | +1.835B | -0.176B | -8.75% |
| E1VFVN30 (BAL) | +0.615B | +0.554B | -0.062B | -10.04% |
| E1VFVN30 (BAL) | +2.500B | +2.339B | -0.161B | -6.44% |
| E1VFVN30 (BAL) | +2.685B | +2.533B | -0.153B | -5.69% |
| E1VFVN30 (VN30) | +25.000B | +24.149B | -0.851B | -3.40% |

### Final reconciliation

| Component | Value |
|---|---|
| Initial NAV | +50.000B |
| + Realized P&L from stocks | -2.882B |
| + ETF net cash flow + MTM | -1.542B |
| + Stock unrealized MTM | +2.557B (cost 2.457B → realized would be +0.099B if sold today) |
| Initial NAV | +50.0000B |
| - Stock buys (buy_amount + fee out) | +14.4851B |
| + Stock sells (sell_amount - fee in) | +11.6033B |
| - ETF buys (buy_amount + fee out) | +73.8163B |
| + ETF sells (sell_amount - fee in) | +26.6569B |
| = Expected end cash (from transactions only) | -0.0412B |
| Actual end cash (from logs) | -0.0442B |
| **Diff (ETF appreciation rebalanced into cash)** | **-0.0030B** |
| Actual end ETF balance (still in cash_etf) | +45.6178B |
| Open stock positions mark value | +2.5568B |
| = **Final NAV (cash + ETF + open stocks)** | **+48.1305B** |

**Note on `Diff` line**: when ETF appreciates daily by VN30 return, cash_etf grows.
The rebalance logic (target 70% of total cash+ETF in state=NEUTRAL) periodically moves
a portion OUT of cash_etf and INTO cash. Those are logged as ETF 'sell' transactions,
but the moved amount EXCEEDS the original cost basis (because ETF appreciated meanwhile).
The diff line = appreciation that flowed to cash via rebalances. To FULLY reconcile,
compute ETF return = (etf_sells + etf_etf_residual_mark) − etf_buys − etf_fees.

### Per-book daily breakdown (in logs CSV)

The `data/pt_v11_tq34b_logs.csv` now has 6 per-book columns:
`BAL_cash`, `BAL_stocks`, `BAL_etf`, `VN30_cash`, `VN30_stocks`, `VN30_etf`.
Each row: `BAL_cash + BAL_stocks + BAL_etf + VN30_cash + VN30_stocks + VN30_etf = NAV`.
Cross-check at any date: when ETF is bought in BAL, BAL_cash decreases and BAL_etf increases (minus friction).