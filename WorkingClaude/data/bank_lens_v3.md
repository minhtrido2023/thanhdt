# Bank lens v3 — ROE-based gate (NPL/coverage OCR'd 18/18 mã BCTC Q3/2026; CAR/CASA still unavailable)
GATE: AVOID(ROE<8%) else DATA_GAP (profitable, asset-quality unverified — see data_gap col)

tkr    ROE%  NIM%  CIR%   PB  loanG%      gate
----------------------------------------------
SSB     7.5  2.56    41 1.32    +9.0     AVOID
STB     2.4  2.38    31 2.21   +11.8     AVOID
EIB     0.7  2.37    64 1.22   -17.6     AVOID
LPB    26.0  2.68    28 3.43   +22.9  DATA_GAP
CTG    20.5  2.87    28 1.24    +7.5  DATA_GAP
HDB    20.5  4.10    26 1.54   +31.8  DATA_GAP
MBB    19.8  3.99    28 1.35   +18.8  DATA_GAP
NAB    17.5  2.12    36 0.96   +10.9  DATA_GAP
SHB    17.2  2.28    22 0.85    +9.0  DATA_GAP
BID    17.1  2.19    33 1.45    +8.0  DATA_GAP
VCB    16.4  2.98    33 2.02    +8.5  DATA_GAP
TPB    16.2  3.08    35 0.82    +9.3  DATA_GAP
VPB    15.6  5.17    22 1.14   +28.4  DATA_GAP
VIB    15.5  3.12    32 1.06    +7.7  DATA_GAP
ACB    15.5  2.95    32 1.32   +11.5  DATA_GAP
TCB    14.5  3.90    31 1.28   +13.1  DATA_GAP
MSB    13.4  3.27    36 0.90   +13.5  DATA_GAP
OCB    12.2  3.12    33 0.93   +10.6  DATA_GAP

## Ranked (excl. ROE<8% AVOID) — 0.5*ROE + 0.25*profit(NIM/CIR) + 0.25*value(ROE/PB)
rank tkr   SCORE  ROE%   PB
 1 CTG     0.80  20.5 1.24
 2 HDB     0.78  20.5 1.54
 3 MBB     0.77  19.8 1.35
 4 SHB     0.71  17.2 0.85
 5 LPB     0.62  26.0 3.43
 6 NAB     0.58  17.5 0.96
 7 VPB     0.56  15.6 1.14
 8 TPB     0.53  16.2 0.82
 9 VIB     0.44  15.5 1.06
10 BID     0.44  17.1 1.45
11 VCB     0.38  16.4 2.02
12 TCB     0.31  14.5 1.28
13 ACB     0.31  15.5 1.32
14 MSB     0.31  13.4 0.90
15 OCB     0.22  12.2 0.93

AVOID (ROE<8%): STB, EIB, SSB
DATA_GAP (profitable, AQ unverified): VCB, BID, CTG, TCB, MBB, ACB, VPB, VIB, HDB, SHB, TPB, MSB, OCB, LPB, NAB

NOTE: built 2026-12-04 from CACHED VCI balance_sheet/income_statement (fetched ~12:02 ICT, sha256 7c6cdb1c70a54620…)
because vnstock VCI Company endpoint returned KeyError('data'). Formulas = bank_lens_v3.py::pull()
(parity selfcheck 22/0). loanG basis 2025-Q4->2026-Q3. PB carried from the 2026-08-28 lens.
NPL/coverage: 18/18 OCR'd from BCTC Q3/2026 thuyet minh (npl_source col). CAR/CASA still NaN.
Re-run bank_lens_v3.py against live VCI when it recovers (backlog F13).