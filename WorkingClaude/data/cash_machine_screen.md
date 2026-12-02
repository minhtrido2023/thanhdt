# Cash-machine screen — CFO>NP (TTM) sustained + cash-accumulating + non-dilutive

## Validation: VCS / DGC as-of pre-multibagger date
  VCS @ 2015-12-31: TTM_CFO/NP med=0.53, %periods≥1=50%, cash 121→216bn(grow=True), dilut3y=-20% → CASH_MACHINE=False
  DGC @ 2016-09-30: TTM_CFO/NP med=1.21, %periods≥1=67%, cash 6→79bn(grow=True), dilut3y=+49% → CASH_MACHINE=True

## Current CASH MACHINES (38 of 120 quality names)
tkr    TTM_CFO/NP   %≥1 cashGrow  dilut3y cash_now(bn)
--------------------------------------------------------
NAB         12.85  100%     True     +57%         1516
TV2          6.20  100%     True      +0%         1060
BID          5.15  100%     True     +11%        11982
VIC          4.76  100%     True    +103%        53803
TPB          3.91   88%     True     +21%         1775
OCB          3.32   75%     True     +24%         1199
HNM          3.06  100%     True      +0%           48
LPB          3.02  100%     True      +0%         1622
HHV          2.95  100%     True     +33%          470
SHB          2.89  100%     True     +46%         1904
HDB          2.70   88%     True     +86%         4155
PVT          2.53  100%     True     +45%         2060
YEG          2.50   88%     True     +16%          561
CTG          2.49  100%     True     +45%        11309
CTR          2.30  100%     True     +12%         1964
VPB          2.26  100%     True     +26%         3778
BVH          2.25   62%     True      +0%         8377
HDG          2.23  100%     True     +21%         1282
PVP          2.18  100%     True      +0%          718
TMB          2.04   62%     True      +0%          133
CMG          1.94  100%     True     +10%          930
MSB          1.91   62%     True     +44%         1463
SCL          1.84   62%     True    +108%           95
SIP          1.83   75%     True     +15%         2482
HAH          1.81  100%     True     +58%         1163
QTP          1.61  100%     True      +0%           82
HVN          1.58  100%     True     +41%         5285
VHC          1.50   88%     True      -7%         2073
MBB          1.49   62%     True     +65%         4844
TCB          1.34   75%     True      +0%         3655
VTP          1.27   62%     True     +66%          771
BWE          1.22  100%     True     +14%         1704
KSV          1.19   62%     True     +50%          778
TTA          1.15   62%     True      +5%           35
DPR          1.11   62%     True      +0%          514
DXP          1.08   75%     True      +0%           32
MML          1.07   62%     True      +5%          435
FOX          1.07   62%     True     +50%          727

CASH MACHINES: NAB, TV2, BID, VIC, TPB, OCB, HNM, LPB, HHV, SHB, HDB, PVT, YEG, CTG, CTR, VPB, BVH, HDG, PVP, TMB, CMG, MSB, SCL, SIP, HAH, QTP, HVN, VHC, MBB, TCB, VTP, BWE, KSV, TTA, DPR, DXP, MML, FOX

NOT cash-machine but close (med TTM≥0.9): PAN, VCB, HT1, VGC, AAA, PVS, GEG, IDC, VTO, CQN, VGS, VGI, NT2, VGT, SZC

Logic: gate not ranker (rare/precious quality). TTM (4Q) smooths working-capital noise.
Caveat: dilut3y can't fully separate bonus-shares vs cash-raise — cross-checked w/ cash growing.

## ENGINE classification (multibagger = cash-machine + runway + high ROIC)
  COMPOUNDER      : NCT, SCS, BMP, VLB, DGC, TMB, VNM, CTR, IDC, GAS, HAH, CSV, PNJ, DRI, KSV, FOX, TLG, FPT, DHC, DCM, TOS, QNS, NNC, NTP, SIP, SAS, MSH, DDV, VGC, VHM, VHC, VTP, TNG, VGI
  YIELD           : QTP, HDG, TTA, MML
  LOWROIC_GROWTH  : IJC, DPG, NT2, HPG, ACV, ANV, PHP, BSR, PVT, CQN, BWE, TCM, GMD, PVP, MBS, VGS, VRE, HNM, REE, SCL, CMG, TV2, GEX, SJS, SZC, DPR, SSI, VTZ, PHR, GVR, PCH, PAN, DXP, ELC, LCG, AAA, HHV, FCN, HVN, VC7, HQC, BID, CTG, HDB, MBB, NAB, SHB, OCB, TPB, LPB, MSB, VPB, TCB, VCB, EVF, VIB, ACB, VEA, PVS, VIC, YEG, BVH

tkr   engine           CFO/NP assetCAGR  ROIC5Y cashMach
MCH   -                  0.70       +3%     24%    False
TV1   -                  1.50       -2%     21%    False
VCS   -                  1.26       -2%     20%    False
SAB   -                  0.97       -3%     18%    False
SJD   -                  1.15       +1%     16%    False
DPM   -                  0.17       +2%     14%    False
GEE   -                  0.25       +1%     14%    False
DRC   -                  0.42       +3%     13%    False
VND   -                 -3.17       +2%      9%    False
VTO   -                  1.91       -1%      8%    False
PLC   -                  1.54       -5%      7%    False
GEG   -                  2.05       -0%      7%    False
MZG   -                  1.48     +nan%      7%    False
AGG   -                 -1.91       +1%      7%    False
HT1   -                  3.30       -5%      6%    False
HTN   -                 -6.42       -9%      4%    False
TIG   -                 -2.67       -3%      4%    False
HII   -                  0.77       -6%      3%    False
VGT   -                  1.64       -0%      3%    False
MSR   -                  0.82       +0%      2%    False
NCT   COMPOUNDER         0.92      +16%     60%    False
SCS   COMPOUNDER         0.97       +9%     47%    False
BMP   COMPOUNDER         0.95       +5%     41%    False
VLB   COMPOUNDER         1.04      +26%     37%    False
DGC   COMPOUNDER         0.73       +7%     29%    False
TMB   COMPOUNDER         2.04      +23%     28%     True
VNM   COMPOUNDER         0.93       +3%     24%    False
CTR   COMPOUNDER         2.30      +17%     21%     True
IDC   COMPOUNDER         1.96      +10%     21%    False
GAS   COMPOUNDER         0.98       +5%     20%    False
HAH   COMPOUNDER         1.81      +22%     20%     True
CSV   COMPOUNDER         0.62       +9%     20%    False
PNJ   COMPOUNDER         0.02      +13%     20%    False
DRI   COMPOUNDER         0.79       +9%     20%    False
KSV   COMPOUNDER         1.19       +4%     19%     True
FOX   COMPOUNDER         1.07       +9%     19%     True
TLG   COMPOUNDER         0.60       +9%     18%    False
FPT   COMPOUNDER         1.14       +8%     18%    False
DHC   COMPOUNDER         1.54       +9%     17%    False
DCM   COMPOUNDER        -0.01      +10%     17%    False
TOS   COMPOUNDER         0.94      +44%     17%    False
QNS   COMPOUNDER         0.98      +14%     17%    False
NNC   COMPOUNDER         1.26      +23%     17%    False
NTP   COMPOUNDER         0.77      +11%     16%    False
SIP   COMPOUNDER         1.83      +14%     16%     True
SAS   COMPOUNDER         0.56       +7%     15%    False
MSH   COMPOUNDER         0.76       +7%     15%    False
DDV   COMPOUNDER         0.93      +10%     14%    False
VGC   COMPOUNDER         2.95       +4%     14%    False
VHM   COMPOUNDER         1.05      +41%     14%    False
VHC   COMPOUNDER         1.50       +5%     13%     True
VTP   COMPOUNDER         1.27      +14%     13%     True
TNG   COMPOUNDER         1.03      +11%     12%    False
VGI   COMPOUNDER         1.79      +16%     12%    False
IJC   LOWROIC_GROWTH    -1.20      +19%     12%    False
DPG   LOWROIC_GROWTH    -1.87      +17%     12%    False
NT2   LOWROIC_GROWTH     1.71      +11%     12%    False
HPG   LOWROIC_GROWTH     0.95      +11%     11%    False
ACV   LOWROIC_GROWTH     1.36      +13%     11%    False
ANV   LOWROIC_GROWTH     1.01       +4%     11%    False
PHP   LOWROIC_GROWTH     0.99      +13%     11%    False
BSR   LOWROIC_GROWTH     0.25      +13%     10%    False
PVT   LOWROIC_GROWTH     2.53      +14%     10%     True
CQN   LOWROIC_GROWTH     1.89       +5%     10%    False
BWE   LOWROIC_GROWTH     1.22      +15%     10%     True
TCM   LOWROIC_GROWTH     1.15       +4%     10%    False
GMD   LOWROIC_GROWTH     1.13      +17%      9%    False
PVP   LOWROIC_GROWTH     2.18       +8%      9%     True
MBS   LOWROIC_GROWTH    -4.81      +31%      9%    False
VGS   LOWROIC_GROWTH     1.83      +16%      9%    False
VRE   LOWROIC_GROWTH    -0.17      +12%      9%    False
HNM   LOWROIC_GROWTH     3.06      +17%      9%     True
REE   LOWROIC_GROWTH     1.43       +8%      9%    False
SCL   LOWROIC_GROWTH     1.84      +34%      8%     True
CMG   LOWROIC_GROWTH     1.94      +14%      8%     True
TV2   LOWROIC_GROWTH     6.20      +12%      8%     True
GEX   LOWROIC_GROWTH     0.83      +12%      8%    False
SJS   LOWROIC_GROWTH     0.00       +6%      8%    False
SZC   LOWROIC_GROWTH     1.64       +9%      8%    False
DPR   LOWROIC_GROWTH     1.11       +5%      8%     True
SSI   LOWROIC_GROWTH    -2.06      +20%      7%    False
VTZ   LOWROIC_GROWTH    -5.31      +39%      7%    False
PHR   LOWROIC_GROWTH     0.65       +5%      7%    False
GVR   LOWROIC_GROWTH     0.77       +5%      6%    False
PCH   LOWROIC_GROWTH     1.45       +3%      6%    False
PAN   LOWROIC_GROWTH     6.22       +4%      6%    False
DXP   LOWROIC_GROWTH     1.08      +39%      6%     True
ELC   LOWROIC_GROWTH    -0.39      +23%      6%    False
LCG   LOWROIC_GROWTH     1.04      +11%      6%    False
AAA   LOWROIC_GROWTH     2.52       +6%      4%    False
HHV   LOWROIC_GROWTH     2.95       +4%      4%     True
FCN   LOWROIC_GROWTH    -1.73      +12%      4%    False
HVN   LOWROIC_GROWTH     1.58       +7%      2%     True
VC7   LOWROIC_GROWTH    -2.38      +37%      2%    False
HQC   LOWROIC_GROWTH   -13.46       +5%      0%    False
NAB   LOWROIC_GROWTH    12.85      +28%      0%     True
BID   LOWROIC_GROWTH     5.15      +14%      0%     True
TPB   LOWROIC_GROWTH     3.91      +17%      0%     True
OCB   LOWROIC_GROWTH     3.32      +17%      0%     True
LPB   LOWROIC_GROWTH     3.02      +22%      0%     True
SHB   LOWROIC_GROWTH     2.89      +17%      0%     True
HDB   LOWROIC_GROWTH     2.70      +30%      0%     True
CTG   LOWROIC_GROWTH     2.49      +14%      0%     True
VPB   LOWROIC_GROWTH     2.26      +28%      0%     True
MSB   LOWROIC_GROWTH     1.91      +23%      0%     True
MBB   LOWROIC_GROWTH     1.49      +29%      0%     True
TCB   LOWROIC_GROWTH     1.34      +18%      0%     True
VCB   LOWROIC_GROWTH     3.48      +13%      0%    False
VIB   LOWROIC_GROWTH     1.23      +15%      0%    False
EVF   LOWROIC_GROWTH     0.85      +25%      0%    False
ACB   LOWROIC_GROWTH     0.67      +18%      0%    False
VEA   LOWROIC_GROWTH    -0.01       +3%     -0%    False
PVS   LOWROIC_GROWTH     2.20      +15%     -1%    False
VIC   LOWROIC_GROWTH     4.76      +31%     -1%     True
YEG   LOWROIC_GROWTH     2.50      +26%     -5%     True
BVH   LOWROIC_GROWTH     2.25      +13%    -25%     True
QTP   YIELD              1.61       -4%     16%     True
HDG   YIELD              2.23       -2%     13%     True
TTA   YIELD              1.15       -2%     10%     True
MML   YIELD              1.07       -2%      2%     True