#!/usr/bin/env python3
"""Selfcheck dd_lock_round.py + cổng khoá vòng trong dd_skeptic_run.py (claude GIẢ). Chạy dưới env -u TZ và TZ lạ."""
import hashlib, json, os, stat, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
LOCK = os.path.join(HERE, "dd_lock_round.py")
SKR = os.path.join(HERE, "dd_skeptic_run.py")
res = []


def chk(name, ok, extra=""):
    res.append(bool(ok))
    print(("PASS " if ok else "FAIL ") + name + (("  | " + extra) if (extra and not ok) else ""))


def lk(*args):
    return subprocess.run([sys.executable, LOCK] + list(args), capture_output=True, text=True)


def md5(s):
    return hashlib.md5(s.encode()).hexdigest()


VERD = 'cat <<\'X\'\n{"type":"result","result":"x\\n<<<VERDICT_JSON>>>\\n{\\"verdict\\":\\"%s\\",\\"model_integrity\\":\\"%s\\",\\"checks\\":{\\"symmetry\\":{\\"unfixed_too_high_sum_pct\\":-4.6,\\"unfixed_too_low_sum_pct\\":1.9}},\\"summary\\":\\"s\\"}\\n<<<END_VERDICT>>>","total_cost_usd":0.1}\nX\n'

with tempfile.TemporaryDirectory() as td:
    d = os.path.join(td, "dd_T"); os.makedirs(d)
    A, M, R, O = (os.path.join(d, n) for n in ("assumptions_v2.json", "model_v5.py", "reconcile.json", "model_v5_out.json"))
    a_txt = '{"schema_version":"dd_assumptions_v2","x":1}\n'
    open(A, "w").write(a_txt); open(M, "w").write("print(1)\n"); open(R, "w").write("{}\n")
    open(O, "w").write(json.dumps({"assumptions_md5": md5(a_txt), "center_pre": 100.0, "n_outcomes": 6}))
    rep = os.path.join(d, "REPORT_v5.md"); open(rep, "w").write("# bao cao mu gia\n")
    args = ["--dir", d, "--assumptions", A, "--model", M, "--reconcile", R, "--output", O]

    r = lk("lock", *args)
    l1 = os.path.join(d, "LOCK_r1.txt")
    chk("lock lần 1 ⇒ LOCK_r1.txt, rc=0", r.returncode == 0 and os.path.isfile(l1), r.stderr)
    j = json.load(open(l1)) if os.path.isfile(l1) else {}
    chk("LOCK ghi đủ 4 file + md5 đúng", set(j.get("files", {})) == {"assumptions", "model", "reconcile", "model_out"}
        and j["files"]["assumptions"]["md5"] == md5(a_txt) and j.get("round") == 1)
    chk("verify khớp ⇒ rc=0", lk("verify", "--dir", d).returncode == 0)
    r = lk("lock", *args)
    chk("lock lần 2 ⇒ LOCK_r2.txt, LOCK_r1 KHÔNG bị ghi đè", r.returncode == 0 and os.path.isfile(os.path.join(d, "LOCK_r2.txt"))
        and json.load(open(l1)) == j)
    open(M, "a").write("# sua sau khoa\n")
    r = lk("verify", "--dir", d)
    chk("sửa model sau khoá ⇒ verify rc=1, nêu file", r.returncode == 1 and "model" in r.stderr, r.stderr)
    r = lk("lock", *args)
    chk("khoá lại sau khi sửa ⇒ LOCK_r3", r.returncode == 0 and os.path.isfile(os.path.join(d, "LOCK_r3.txt")))
    # model_out lệch assumptions
    open(A, "w").write(a_txt.replace("1}", "2}"))
    r = lk("lock", *args)
    chk("model_out.assumptions_md5 ≠ md5(assumptions) ⇒ từ chối rc=1, không tạo LOCK_r4", r.returncode == 1 and not os.path.isfile(os.path.join(d, "LOCK_r4.txt")))
    open(A, "w").write(a_txt)

    # --- cổng trong dd_skeptic_run ---
    agdef = os.path.join(td, "agent.md"); open(agdef, "w").write("---\nname: x\n---\nVai tro.\n")

    def sk(verdict="REFUTED", mi="REFUTED", extra=None, rnd=None):
        p = os.path.join(td, "c_%s_%s.sh" % (verdict, mi))
        open(p, "w").write("#!/usr/bin/env bash\n" + VERD % (verdict, mi))
        os.chmod(p, os.stat(p).st_mode | stat.S_IEXEC)
        env = dict(os.environ, DD_SKEPTIC_CLAUDE_BIN=p, DD_SKEPTIC_AGENT_DEF=agdef, DD_SKEPTIC_WORKDIR="/tmp")
        env.pop("DD_SKEPTIC_ALLOW_ROUND_GT3", None)
        env.update(extra or {})
        a = ["--dir", d, "--report", rep] + (["--round", str(rnd)] if rnd else [])
        return subprocess.run([sys.executable, SKR] + a, capture_output=True, text=True, env=env)

    r = sk()
    r1 = os.path.join(d, "skeptic", "r1.json")
    rec = json.load(open(r1)) if os.path.isfile(r1) else {}
    chk("skeptic trên khoá khớp ⇒ rc=0, rN.json ghi lock_file=LOCK_r3 + tổng tồn đọng",
        r.returncode == 0 and rec.get("lock_file", "").endswith("LOCK_r3.txt") and rec.get("lock_round") == 3
        and rec.get("unfixed_too_high_sum_pct") == -4.6 and rec.get("unfixed_too_low_sum_pct") == 1.9, r.stderr)
    chk("gate-post-lock khi r cuối REFUTED ⇒ rc=1", lk("gate-post-lock", "--dir", d).returncode == 1)
    open(M, "a").write("# sua lan nua\n")
    r = sk()
    chk("skeptic khi model đổi sau khoá ⇒ rc=2, không ghi r2", r.returncode == 2 and not os.path.isfile(os.path.join(d, "skeptic", "r2.json")), r.stderr)
    lk("lock", *args)  # LOCK_r4
    r = sk(); r = sk()
    chk("r2, r3 chạy được trên LOCK_r4", os.path.isfile(os.path.join(d, "skeptic", "r3.json")))
    r = sk()
    chk("round 4 ⇒ cầu chì rc=2 (chưa có user duyệt)", r.returncode == 2 and "cầu chì" in r.stderr and not os.path.isfile(os.path.join(d, "skeptic", "r4.json")), r.stderr)
    r = sk("CONFIRMED", "CONFIRMED", extra={"DD_SKEPTIC_ALLOW_ROUND_GT3": "user duyệt 03/12 test"})
    r4 = os.path.join(d, "skeptic", "r4.json")
    chk("round 4 có DD_SKEPTIC_ALLOW_ROUND_GT3 ⇒ chạy, ghi lý do duyệt", r.returncode == 0 and json.load(open(r4)).get("round_gt3_user_approval") == "user duyệt 03/12 test", r.stderr)
    r = lk("gate-post-lock", "--dir", d)
    chk("gate-post-lock: khoá khớp + r4 CONFIRMED trên LOCK_r4 ⇒ rc=0", r.returncode == 0, r.stderr)
    open(R, "a").write(" \n")
    chk("gate-post-lock: reconcile đổi sau khoá ⇒ rc=1", lk("gate-post-lock", "--dir", d).returncode == 1)
    open(R, "w").write("{}\n")
    open(os.path.join(d, "post_lock_v5_out.json"), "w").write("{}")
    r = sk(rnd=9, extra={"DD_SKEPTIC_ALLOW_ROUND_GT3": "x"})
    chk("đã có post_lock*out*.json ⇒ skeptic rc=2 (phải mù giá)", r.returncode == 2 and "post_lock" in r.stderr, r.stderr)
    r = lk("lock", *args)
    chk("đã có post_lock*out*.json ⇒ lock rc=1 (rev mới = thư mục mới)", r.returncode == 1)
    # thư mục cũ không có LOCK_r*: hành vi cũ giữ nguyên
    d2 = os.path.join(td, "dd_old"); os.makedirs(d2); rep2 = os.path.join(d2, "R.md"); open(rep2, "w").write("x\n")
    open(os.path.join(d2, "post_lock_out.json"), "w").write("{}")
    p = os.path.join(td, "c_REFUTED_REFUTED.sh")
    env = dict(os.environ, DD_SKEPTIC_CLAUDE_BIN=p, DD_SKEPTIC_AGENT_DEF=agdef, DD_SKEPTIC_WORKDIR="/tmp")
    r = subprocess.run([sys.executable, SKR, "--dir", d2, "--report", rep2, "--round", "5"], capture_output=True, text=True, env=env)
    rr = json.load(open(os.path.join(d2, "skeptic", "r5.json"))) if r.returncode == 0 else {}
    chk("thư mục cũ (không LOCK_r*) ⇒ không áp cổng, không ghi lock_file", r.returncode == 0 and "lock_file" not in rr, r.stderr)
    chk("gate-post-lock thư mục không có LOCK ⇒ rc=1", lk("gate-post-lock", "--dir", d2).returncode == 1)

print("-- %d/%d PASS (TZ=%s)" % (sum(res), len(res), os.environ.get("TZ", "<unset>")))
sys.exit(0 if all(res) else 1)
