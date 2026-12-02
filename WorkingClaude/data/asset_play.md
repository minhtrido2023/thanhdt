# ASSET-PLAY / SOTP detector — value on NAV, not earnings-multiple
proxies: NP↔Rev corr LOW (non-operating NP) + NP CV HIGH (lumpy) + asset-turn LOW (asset-heavy)

tkr    NP-Rev corr  NP CV assetTurn flags  verdict
----------------------------------------------------
HQC          +0.48   3.47      0.06     2  ASSET_PLAY
CTG          +0.88   0.75      0.06     2  ASSET_PLAY
NTC          +0.78   0.69      0.06     2  ASSET_PLAY
BID          +0.88   0.68      0.06     2  ASSET_PLAY
MBB          +0.95   0.75      0.07     2  ASSET_PLAY
HHV          +0.83   0.60      0.07     2  ASSET_PLAY
OCB          +0.12   0.29      0.07     2  ASSET_PLAY
EVF          +0.87   0.72      0.07     2  ASSET_PLAY
ACB          +0.91   0.70      0.07     2  ASSET_PLAY
SHB          +0.88   0.90      0.07     2  ASSET_PLAY
LPB          +0.92   0.84      0.08     2  ASSET_PLAY
HDB          +0.94   0.66      0.08     2  ASSET_PLAY
SJS          +0.79   2.16      0.09     2  ASSET_PLAY
VPB          +0.81   0.60      0.10     2  ASSET_PLAY
KBC          +0.55   1.56      0.10     2  ASSET_PLAY
SSI          +0.92   0.70      0.13     2  ASSET_PLAY
VND          +0.81   0.97      0.14     2  ASSET_PLAY
BCM          +0.71   0.85      0.15     2  ASSET_PLAY
GEG          +0.61   0.96      0.16     2  ASSET_PLAY
MBS          +0.94   0.86      0.17     2  ASSET_PLAY
IJC          +0.60   0.70      0.19     2  ASSET_PLAY
AGG          -0.27   1.34      0.20     3  ASSET_PLAY
KDH          +0.33   0.68      0.21     3  ASSET_PLAY
D2D          +0.89   1.36      0.23     2  ASSET_PLAY
DXG          +0.50   1.54      0.23     2  ASSET_PLAY
VHM          +0.92   0.99      0.23     2  ASSET_PLAY
TIG          +0.50   1.01      0.23     2  ASSET_PLAY
NLG          +0.54   1.07      0.24     2  ASSET_PLAY
TIP          +0.28   0.80      0.25     3  ASSET_PLAY
HDG          +0.79   0.90      0.25     2  ASSET_PLAY
DXP          +0.81   0.83      0.27     2  ASSET_PLAY
MSR          +0.64   7.10      0.28     2  ASSET_PLAY
DPR          +0.62   0.78      0.28     2  ASSET_PLAY
VC7          +0.85   2.10      0.28     2  ASSET_PLAY
VIC          +0.67   2.04      0.29     2  ASSET_PLAY
ACV          +0.89   0.60      0.29     2  ASSET_PLAY
GMD          +0.34   1.16      0.30     3  ASSET_PLAY
PHR          +0.48   0.82      0.30     2  ASSET_PLAY
SJD          +0.90   0.66      0.31     2  ASSET_PLAY
GVR          +0.74   0.63      0.32     2  ASSET_PLAY
IDC          +0.93   0.95      0.37     2  ASSET_PLAY
TV1          +0.45   1.57      0.42     2  ASSET_PLAY
LCG          +0.68   0.80      0.45     2  ASSET_PLAY
VGI          +0.72   2.03      0.47     2  ASSET_PLAY
DPG          +0.69   0.66      0.49     2  ASSET_PLAY
FCN          +0.20   1.02      0.52     2  ASSET_PLAY
YEG          -0.06 744.24      0.56     2  ASSET_PLAY
VTO          -0.02   0.70      0.69     2  ASSET_PLAY
AAA          +0.32   0.77      1.00     2  partial
QTP          +0.28   1.20      1.02     2  partial
PLC          -0.07   0.90      1.48     2  partial
VGS          +0.33   0.82      3.25     2  partial
HII          +0.32   2.15      3.38     2  partial

ASSET_PLAY (value on NAV/SOTP): HQC, CTG, NTC, BID, MBB, HHV, OCB, EVF, ACB, SHB, LPB, HDB, SJS, VPB, KBC, SSI, VND, BCM, GEG, MBS, IJC, AGG, KDH, D2D, DXG, VHM, TIG, NLG, TIP, HDG, DXP, MSR, DPR, VC7, VIC, ACV, GMD, PHR, SJD, GVR, IDC, TV1, LCG, VGI, DPG, FCN, YEG, VTO

## Validation PHR vs DRI
  PHR: NP-Rev corr +0.48, NP CV 0.82, assetTurn 0.30 → ASSET_PLAY
  DRI: NP-Rev corr +0.81, NP CV 0.86, assetTurn 0.65 → operating (PE ok)
  DPR: NP-Rev corr +0.62, NP CV 0.78, assetTurn 0.28 → ASSET_PLAY
  → PHR = ASSET_PLAY (land-comp NP decoupled from rubber rev) → NAV; DRI = operating rubber (NP tracks rev) → PE/PB ok

Caveat: proxy only; true NAV (land at market) needs external estimate; flags land-banks/IP/holdcos/RE.