"""Chiet khau thanh khoan sau khoa: d(Q) = sigma_ngay x sqrt(Q/ADV trung vi 250 phien) (phuong phap common.liquidity cua cac DD truoc). Du lieu: MVC/post_lock/px.csv (BQ tav2_bq.ticker)."""
import csv, math, os
import numpy as np
CSV = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../MVC/post_lock/px.csv')


def liq(tk, q=5e9, n=250):
    r = [x for x in csv.DictReader(open(CSV)) if x['ticker'] == tk][-n - 1:]
    c = np.array([float(x['Close']) for x in r]); val = np.array([float(x['Price']) * float(x['Volume']) for x in r])[1:]
    sig = float(np.std(np.diff(np.log(c)), ddof=1)); adv = float(np.median(val)); adv60 = float(np.median(val[-60:]))
    return dict(price=float(r[-1]['Price']), price_date=r[-1]['time'], n=len(val), sigma=sig, adv250=adv, adv60=adv60,
                disc=sig * math.sqrt(q / adv), disc_adv60=sig * math.sqrt(q / adv60), q=q)
