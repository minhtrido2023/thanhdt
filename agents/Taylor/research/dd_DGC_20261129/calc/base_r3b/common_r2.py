"""Ban RUT GON cua _common_014127/common_r2.py (29/11/2026): CHI giu truc r (r_points). Da BO ham doc gia/thanh khoan."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C  # noqa: E402
R_AXIS = ((-0.005, 0.25), (0.0, 0.50), (0.005, 0.25))   # [UL] trong so truc lai huy dong


def r_points():
    return [(C.r_now(shift=s), w, s) for s, w in R_AXIS]
