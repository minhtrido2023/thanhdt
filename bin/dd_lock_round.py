#!/usr/bin/env python3
"""dd_lock_round — khoá giả định theo VÒNG, append-only, cho DD chuẩn v5 (plan chốt 03/12/2026, Giai đoạn A2).

  python3 bin/dd_lock_round.py lock --dir <thư mục DD> --assumptions <assumptions_v2.json> --model <model.py> \
        --reconcile <reconcile.json> --output <model_out.json>
  python3 bin/dd_lock_round.py verify --dir <thư mục DD>
  python3 bin/dd_lock_round.py gate-post-lock --dir <thư mục DD>

lock   : ghi <dir>/LOCK_rN.txt (N = số vòng khoá kế tiếp; KHÔNG BAO GIỜ ghi đè) = JSON md5 của ĐỦ 4 file cố định
         (assumptions, model, reconcile, model_out). Từ chối nếu: thiếu file · model_out.assumptions_md5 ≠ md5(assumptions)
         · trong <dir> đã có file post_lock*out*.json (bước so giá đã chạy ⇒ không còn mù giá; rev mới = thư mục DD mới).
verify : md5 hiện tại của 4 file == LOCK_r<cuối> (rc 0) — tức là không ai sửa mô hình sau khi khoá.
gate-post-lock : chỉ cho chạy bước so giá (post_lock) khi verify đạt VÀ skeptic/rK.json mới nhất
         CONFIRMED (model_integrity CONFIRMED nếu có) VÀ rK.json ghi lock_file = LOCK_r<cuối>.
         Script post_lock của mỗi DD v5 PHẢI gọi lệnh này đầu tiên và dừng khi rc ≠ 0.
rc: 0 ok · 1 không khớp / cổng chặn · 2 lỗi dùng / đầu vào.
"""
import argparse
import datetime as dt
import glob
import hashlib
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICT = dt.timezone(dt.timedelta(hours=7))
ROLES = ("assumptions", "model", "reconcile", "model_out")


def md5_file(p):
    with open(p, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def _abs(p, base=ROOT):
    return p if os.path.isabs(p) else os.path.join(base, p)


def _rel(p):
    p = os.path.abspath(p)
    return os.path.relpath(p, ROOT) if p.startswith(ROOT + os.sep) else p


def lock_files(ddir):
    """[(n, path)] tăng dần theo n."""
    out = []
    for p in glob.glob(os.path.join(ddir, "LOCK_r*.txt")):
        m = re.fullmatch(r"LOCK_r(\d+)\.txt", os.path.basename(p))
        if m:
            out.append((int(m.group(1)), p))
    return sorted(out)


def latest_lock(ddir):
    lf = lock_files(ddir)
    return lf[-1] if lf else (None, None)


def post_lock_outputs(ddir):
    return sorted(glob.glob(os.path.join(ddir, "post_lock*out*.json")))


def verify(ddir, err=sys.stderr):
    """→ (ok, lock_path, lock_obj, lý_do)."""
    n, lp = latest_lock(ddir)
    if lp is None:
        return False, None, None, "không có LOCK_r*.txt trong %s" % _rel(ddir)
    try:
        lk = json.load(open(lp, encoding="utf-8"))
    except (OSError, ValueError) as ex:
        return False, lp, None, "không đọc được %s: %s" % (_rel(lp), ex)
    bad = []
    for role in ROLES:
        ent = (lk.get("files") or {}).get(role) or {}
        p = _abs(ent.get("path") or "")
        if not os.path.isfile(p):
            bad.append("%s: thiếu file %s" % (role, ent.get("path")))
            continue
        cur = md5_file(p)
        if cur != ent.get("md5"):
            bad.append("%s: md5 %s ≠ khoá %s (%s)" % (role, cur, ent.get("md5"), ent.get("path")))
    if bad:
        return False, lp, lk, "file đã đổi sau %s: %s" % (os.path.basename(lp), "; ".join(bad))
    return True, lp, lk, ""


def cmd_lock(a, out=sys.stdout, err=sys.stderr):
    ddir = _abs(a.dir)
    if not os.path.isdir(ddir):
        print("LỖI: --dir không phải thư mục: %s" % ddir, file=err)
        return 2
    paths = {"assumptions": _abs(a.assumptions), "model": _abs(a.model), "reconcile": _abs(a.reconcile), "model_out": _abs(a.output)}
    miss = [r for r, p in paths.items() if not os.path.isfile(p)]
    if miss:
        print("LỖI: thiếu file %s" % ", ".join("%s=%s" % (r, paths[r]) for r in miss), file=err)
        return 2
    pl = post_lock_outputs(ddir)
    if pl:
        print("TỪ CHỐI: bước so giá đã chạy trong thư mục này (%s) ⇒ khoá mới không còn mù giá. "
              "Sửa sau CONFIRMED = rev mới ở thư mục DD mới." % ", ".join(_rel(p) for p in pl), file=err)
        return 1
    try:
        mo = json.load(open(paths["model_out"], encoding="utf-8"))
    except (OSError, ValueError) as ex:
        print("LỖI: model_out không phải JSON: %s" % ex, file=err)
        return 2
    am = md5_file(paths["assumptions"])
    if mo.get("assumptions_md5") != am:
        print("TỪ CHỐI: model_out.assumptions_md5=%r ≠ md5(assumptions)=%s — chạy lại model trước khi khoá" % (mo.get("assumptions_md5"), am), file=err)
        return 1
    n = (lock_files(ddir)[-1][0] if lock_files(ddir) else 0) + 1
    lp = os.path.join(ddir, "LOCK_r%d.txt" % n)
    rec = {"round": n, "locked_at_ict": dt.datetime.now(ICT).isoformat(timespec="seconds"),
           "files": {r: {"path": _rel(p), "md5": md5_file(p)} for r, p in paths.items()},
           "center_pre": mo.get("center_pre"), "n_outcomes": mo.get("n_outcomes")}
    try:
        fd = os.open(lp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)  # O_EXCL: không bao giờ ghi đè
    except FileExistsError:
        print("LỖI: %s đã tồn tại (không ghi đè)" % _rel(lp), file=err)
        return 2
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False, indent=1) + "\n")
    print("OK khoá vòng %d -> %s (center_pre=%s, n=%s)" % (n, _rel(lp), rec["center_pre"], rec["n_outcomes"]), file=out)
    return 0


def latest_skeptic(ddir):
    sk = os.path.join(ddir, "skeptic")
    rs = []
    for p in glob.glob(os.path.join(sk, "r*.json")):
        m = re.fullmatch(r"r(\d+)\.json", os.path.basename(p))
        if m:
            rs.append((int(m.group(1)), p))
    return sorted(rs)[-1] if rs else (None, None)


def cmd_verify(a, out=sys.stdout, err=sys.stderr):
    ok, lp, _, why = verify(_abs(a.dir))
    if not ok:
        print("KHÔNG KHỚP: " + why, file=err)
        return 1 if lp else 2
    print("OK %s khớp 4 file" % _rel(lp), file=out)
    return 0


def cmd_gate(a, out=sys.stdout, err=sys.stderr):
    ddir = _abs(a.dir)
    ok, lp, _, why = verify(ddir)
    if not ok:
        print("CHẶN post_lock: " + why, file=err)
        return 1
    k, sp = latest_skeptic(ddir)
    if sp is None:
        print("CHẶN post_lock: chưa có skeptic/rN.json — phản biện mù giá phải chạy TRƯỚC bước so giá", file=err)
        return 1
    try:
        v = json.load(open(sp, encoding="utf-8"))
    except (OSError, ValueError) as ex:
        print("CHẶN post_lock: không đọc được %s: %s" % (_rel(sp), ex), file=err)
        return 1
    if v.get("verdict") != "CONFIRMED" or v.get("model_integrity") not in (None, "CONFIRMED"):
        print("CHẶN post_lock: %s verdict=%s model_integrity=%s (cần CONFIRMED)" % (_rel(sp), v.get("verdict"), v.get("model_integrity")), file=err)
        return 1
    if v.get("lock_file") != _rel(lp):
        print("CHẶN post_lock: %s phản biện trên khoá %r, khoá hiện tại là %s" % (_rel(sp), v.get("lock_file"), _rel(lp)), file=err)
        return 1
    print("OK cho chạy post_lock: %s khớp, %s CONFIRMED" % (_rel(lp), _rel(sp)), file=out)
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    sub = ap.add_subparsers(dest="cmd")
    p = sub.add_parser("lock")
    p.add_argument("--dir", required=True)
    p.add_argument("--assumptions", required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--reconcile", required=True)
    p.add_argument("--output", required=True)
    for c in ("verify", "gate-post-lock"):
        sub.add_parser(c).add_argument("--dir", required=True)
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0
    if a.cmd == "lock":
        return cmd_lock(a)
    if a.cmd == "verify":
        return cmd_verify(a)
    if a.cmd == "gate-post-lock":
        return cmd_gate(a)
    ap.print_help(sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
