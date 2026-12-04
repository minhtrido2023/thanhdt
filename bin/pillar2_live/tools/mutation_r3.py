# -*- coding: utf-8 -*-
"""mutation_r3.py — chạy mutation cho các test MỚI vòng 3 (arch-review R2). Mỗi mutant: chép thư mục code sang tmpdir,
thay ĐÚNG 1 chuỗi (phải xuất hiện đúng 1 lần), chạy `selfcheck_parity.py unit` trong bản chép, mutant phải làm unit FAIL.
Dùng: python tools/mutation_r3.py [--tz <TZ>|--unset-tz]  → JSON {mutants: [...], killed, total, ALL_KILLED}.
Không ghi gì ngoài tmpdir."""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

PY = "/home/trido/thanhdt/wc_venv/bin/python"
SRC = Path(__file__).resolve().parents[1]
RS, SC, PR, WR = "run_shadow_v22.py", "selfcheck_parity.py", "pull_raw.py", "run_daily.sh"

MUTANTS = [
    # mục 3 — ngưỡng raw_guard riêng từng nguồn + che riêng
    ("raw_ins_3to2", RS, "RAW_INSIDER_MAX_LAG_SESSIONS = 3 ", "RAW_INSIDER_MAX_LAG_SESSIONS = 2 "),
    ("raw_ins_3to4", RS, "RAW_INSIDER_MAX_LAG_SESSIONS = 3 ", "RAW_INSIDER_MAX_LAG_SESSIONS = 4 "),
    ("raw_ca_10to9", RS, "RAW_CA_MAX_LAG_SESSIONS = 10 ", "RAW_CA_MAX_LAG_SESSIONS = 9 "),
    ("raw_ca_10to11", RS, "RAW_CA_MAX_LAG_SESSIONS = 10 ", "RAW_CA_MAX_LAG_SESSIONS = 11 "),
    ("raw_pull_1to0", RS, "RAW_PULL_MAX_LAG_SESSIONS = 1 ", "RAW_PULL_MAX_LAG_SESSIONS = 0 "),
    ("raw_pull_1to2", RS, "RAW_PULL_MAX_LAG_SESSIONS = 1 ", "RAW_PULL_MAX_LAG_SESSIONS = 2 "),
    ("raw_ins_gt_to_ge", RS, 'lag["insider_snapshot"] > RAW_INSIDER_MAX_LAG_SESSIONS', 'lag["insider_snapshot"] >= RAW_INSIDER_MAX_LAG_SESSIONS'),
    ("mask_ins_uses_ca", RS, '    if raw.get("insider_stale"):\n        d["insider_sell_warning"] = False',
     '    if raw.get("ca_stale"):\n        d["insider_sell_warning"] = False'),
    ("mask_ca_uses_ins", RS, '    if raw.get("ca_stale"):\n        d["CAPITAL_RAISE_PENDING"] = False',
     '    if raw.get("insider_stale"):\n        d["CAPITAL_RAISE_PENDING"] = False'),
    ("raw_guard_ignores_observed", RS, "    cal = session_calendar(start, asof, observed=observed)", "    cal = session_calendar(start, asof)"),
    # mục 1 — wrapper + wrapper_check
    ("asof_lag_2to1", RS, "ASOF_LAG_WARN_SESSIONS = 2 ", "ASOF_LAG_WARN_SESSIONS = 1 "),
    ("asof_lag_2to3", RS, "ASOF_LAG_WARN_SESSIONS = 2 ", "ASOF_LAG_WARN_SESSIONS = 3 "),
    ("check_never_lag", RS, '    elif info["asof_lag_sessions"] >= ASOF_LAG_WARN_SESSIONS or itf_lag >= ASOF_LAG_WARN_SESSIONS:',
     "    elif False:"),
    ("check_new_ge", RS, 'if last_d is None or info["asof"] > last_d:', 'if last_d is None or info["asof"] >= last_d:'),
    ("resolve_lag_indep_cal", RS, "session_calendar(lo, max(max_t_1m, max_tk), observed=obs)", "session_calendar(lo, max(max_t_1m, max_tk))"),
    ("wrap_lag_exit0", WR, "        exit 4 ;;", "        exit 0 ;;"),
    ("wrap_lag_no_x", WR, '        echo "❌ $TAG: ASOF_LAG', '        echo "$TAG: ASOF_LAG'),
    ("wrap_lag_case_dropped", WR, "    LAG)\n", "    LAGX)\n"),
    ("wrap_daily_rc4_no_x", WR, '    4) echo "❌ $TAG: run_shadow_v22 rc=4', '    4) echo "$TAG: run_shadow_v22 rc=4'),
    ("wrap_envfile_unchecked", WR, 'if [ ! -r "$ENV_FILE" ]; then', "if false; then"),
    ("wrap_pull_fail_continues", WR, '    echo "❌ $TAG: pull_raw.py rc=$_rc', '    : "❌ $TAG: pull_raw.py rc=$_rc'),
    # mục 4 — lịch quan sát / Tết
    ("cal_ignores_observed", RS, "    obs_max = obs.max() if obs is not None else None", "    obs, obs_max = None, None"),
    ("closure_run_3to6", RS, "CALENDAR_CLOSURE_MIN_RUN = 3 ", "CALENDAR_CLOSURE_MIN_RUN = 6 "),
    ("closure_run_3to2", RS, "CALENDAR_CLOSURE_MIN_RUN = 3 ", "CALENDAR_CLOSURE_MIN_RUN = 2 "),
    ("gaps_include_holiday", RS, " for d in r if not is_holiday(d.date())]", " for d in r]"),
    # mục 2 — read_latest allowlist / che / bytes / helper
    ("rl_denylist_leak", RS, "    d = d[list(CONSUMER_COLS)].copy()", "    d = d.copy()"),
    ("rl_l2mask_drop_persist", RS, 'L2_MASK_COLS = L2_DEP_COLS + ("ITF_PERSIST_vs_MR", "ITF_MACRO_SYNC", "ITF_LIQ_FRICTION")',
     'L2_MASK_COLS = L2_DEP_COLS + ("ITF_MACRO_SYNC", "ITF_LIQ_FRICTION")'),
    ("rl_l2dep_drop_behav", RS, 'L2_DEP_COLS = ("ITF_FLOW_TYPE", "ITF_HERD_MANIP", "itf_flow_type_l2prop", "ITF_Behavioral_L1L2")',
     'L2_DEP_COLS = ("ITF_FLOW_TYPE", "ITF_HERD_MANIP", "itf_flow_type_l2prop")'),
    ("rl_l2_no_display_mask", RS, '        mask |= set(L2_MASK_COLS) | {"itf_archetype_display"}', "        mask |= set(L2_MASK_COLS)"),
    ("rl_ttl_no_itf_mask", RS, '        mask |= set(ITF_VALUE_COLS) | set(INSIDER_VALUE_COLS) | {"itf_archetype_display"}',
     '        mask |= set(INSIDER_VALUE_COLS) | {"itf_archetype_display"}'),
    ("rl_ttl_no_ins_mask", RS, '        mask |= set(ITF_VALUE_COLS) | set(INSIDER_VALUE_COLS) | {"itf_archetype_display"}',
     '        mask |= set(ITF_VALUE_COLS) | {"itf_archetype_display"}'),
    ("rl_rawins_no_mask", RS, "    if ins_stale:\n        mask |= set(INSIDER_VALUE_COLS)", "    if ins_stale:\n        pass"),
    ("rl_parse_from_path", RS, "pd.read_csv(io.BytesIO(raw_b), low_memory=False)", "pd.read_csv(csv_p, low_memory=False)"),
    ("helper_no_badge_check", RS, 'if r.empty or str(r["itf_badge_status"].iloc[0]) != "OK":', "if r.empty:"),
    # mutant cũ còn sống (tự rà M4–M6)
    ("l2_cov_0.5to0.4", RS, "L2_COVERAGE_MIN_RATIO = 0.5 ", "L2_COVERAGE_MIN_RATIO = 0.4 "),
    ("l2_cov_0.5to0.6", RS, "L2_COVERAGE_MIN_RATIO = 0.5 ", "L2_COVERAGE_MIN_RATIO = 0.6 "),
    ("p2_refresh_7to6", RS, "P2_REFRESH_DAYS = 7\n", "P2_REFRESH_DAYS = 6\n"),
    ("p2_refresh_7to8", RS, "P2_REFRESH_DAYS = 7\n", "P2_REFRESH_DAYS = 8\n"),
    ("n_iu_lo_199", RS, "N_IN_UNIVERSE_RANGE = (200, 600)", "N_IN_UNIVERSE_RANGE = (199, 600)"),
    ("n_iu_hi_601", RS, "N_IN_UNIVERSE_RANGE = (200, 600)", "N_IN_UNIVERSE_RANGE = (200, 601)"),
    # mục 6 — pull_raw
    ("pull_no_sigterm", PR, "    signal.signal(signal.SIGTERM, _sigterm_to_exit)", "    pass"),
    ("pull_no_cleanup", PR, "        gone = cleanup_stale_staging(raw_dir)", "        gone = []"),
]


def run_one(name: str, fname: str, old: str, new: str, env: dict) -> dict:
    with tempfile.TemporaryDirectory() as td:
        dst = Path(td) / "pillar2_live"
        shutil.copytree(SRC, dst, ignore=shutil.ignore_patterns("__pycache__", "tools"))
        f = dst / fname
        s = f.read_text()
        n = s.count(old)
        if n != 1:
            return {"name": name, "file": fname, "applied": False, "occurrences": n, "killed": False}
        f.write_text(s.replace(old, new))
        r = subprocess.run([PY, str(dst / SC), "unit"], capture_output=True, text=True, env=env, timeout=600)
        failed = []
        try:
            j = json.loads(r.stdout)
            failed = [k for k, v in j.items() if isinstance(v, dict) and not v.get("PASS")]
        except json.JSONDecodeError:
            failed = ["<crash>: " + r.stderr.strip().splitlines()[-1][:160] if r.stderr.strip() else "<crash>"]
        return {"name": name, "file": fname, "applied": True, "rc": r.returncode, "failed_checks": failed,
                "killed": r.returncode != 0}


def main(argv: list[str]) -> int:
    env = dict(os.environ)
    if "--unset-tz" in argv:
        env.pop("TZ", None)
    if "--tz" in argv:
        env["TZ"] = argv[argv.index("--tz") + 1]
    res = [run_one(*m, env=env) for m in MUTANTS]
    killed = sum(r["killed"] for r in res)
    out = {"tz": env.get("TZ", "<unset>"), "total": len(res), "killed": killed,
           "survivors": [r["name"] for r in res if not r["killed"]], "ALL_KILLED": killed == len(res), "mutants": res}
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0 if out["ALL_KILLED"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
