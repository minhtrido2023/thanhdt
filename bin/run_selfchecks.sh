#!/usr/bin/env bash
# run_selfchecks.sh [--live] — chạy lại MỌI selfcheck đang có trong fleet, không chỉ 4/66 như
# hiện trạng (khảo sát vận hành 2026-08-01, item #2 đã duyệt). Registry KHÔNG hand-maintain
# (sẽ trôi đúng kiểu file này sinh ra để bịt) — tự khám phá bằng glob mỗi lần chạy, tự phân
# loại offline/live bằng grep, tự ghi state + report snapshot. Nguồn sự thật = code thật lúc
# chạy, không phải 1 danh sách tĩnh ai đó gõ tay 1 lần rồi quên cập nhật.
#
# Mặc định: chỉ tier OFFLINE (không chạm bq/dnse_api/network — tuyệt đại đa số, an toàn chạy
# thường xuyên). --live: thêm tier LIVE (chạm BQ/DNSE thật — chậm hơn, có thể tốn quota).
#
# Loại trừ CÓ CHỦ Ý: thư mục exp_*/job_2026*/v4final_exp (coding_guidelines.md §8/§10 —
# artifact nghiên cứu 1 lần, namespaced, không phải regression test đứng — chạy lại vô nghĩa
# và một số phụ thuộc state/data đã archive từ lâu).
set -uo pipefail

WC_ROOT="/home/trido/thanhdt/WorkingClaude"
MIKE="$WC_ROOT/mike"
[ -f "$WC_ROOT/wc_env.sh" ] && source "$WC_ROOT/wc_env.sh" 2>/dev/null || true
PY="${DNA_PYEXE:-python3}"

MODE="${1:-}"
RUN_LIVE=0
[ "$MODE" = "--live" ] && RUN_LIVE=1

STATE_FILE="$MIKE/state/selfcheck_runs.json"
REGISTRY_MD="$MIKE/kb/selfcheck_registry.md"
mkdir -p "$MIKE/state"

# 1) Khám phá — cùng exclude-pattern đã verify tay lúc thiết kế (khảo sát vận hành 2026-08-01).
#
# Loại thêm `wt-*` (bản sao worktree của phiên) và `pending_*` (đề xuất CHƯA live) từ
# 2026-08-15: đây KHÔNG phải production HEAD nên FAIL của chúng gần như luôn là hiện vật môi
# trường (module chưa nằm trên sys.path, `logs/` chưa tồn tại, bản sao cũ của file đã vá) —
# đúng lý do `bin/selfcheck_weekly_baseline_check.sh` (bộ dò đỏ HÀNG NGÀY, 2026-08-12) cố ý
# chỉ quét `*_selfcheck.py` ở gốc + `mike/bin/`. Comment của script đó đã chỉ đích danh hậu
# quả đo trên chính file này ("46 FAIL thì ~35 là nhiễu loại này, làm 4 ca đỏ THẬT chìm
# nghỉm") nhưng bản thân script này chưa được sửa theo; tới weekly audit 2026-08-15 đã là
# 133 FAIL / 517-trên-647 file thuộc wt-*/pending_*. Hai bộ quét nay cùng phạm vi.
#
# BỔ SUNG 2026-08-22 (weekly ops audit) — lần vá 08-15 CHƯA đủ, đo lại trên state thật:
#   (a) `.claude/worktrees/<tên>` KHÔNG khớp `(^|/)wt-` nên 77 bản sao worktree vẫn lọt lưới;
#       22/35 FAIL của lượt quét 2026-08-21 là bản sao trong `.claude/worktrees/wags-fix-coord-08-19`
#       — đúng loại nhiễu mà chú thích trên nói đã loại xong. Câu "Hai bộ quét nay cùng phạm vi"
#       vì vậy SAI ở thời điểm viết (236 file ở đây vs ~136 ở bộ dò ngày).
#   (b) `-iname "*selfcheck*"` là khớp CHUỖI CON nên nuốt cả HARNESS/THƯ VIỆN, không phải selfcheck:
#       `selfcheck_weekly_baseline_check.sh` (bộ dò ngày — chạy nó ở đây = quét lồng, rc=124 sau
#       1579s), `selfcheck_baseline_diff.py` (CLI 3 tham số ⇒ luôn rc=1 usage), `selfcheck_scope_map.sh`,
#       và CHÍNH file này. Bộ dò ngày tránh được vì neo HẬU TỐ `*_selfcheck.{py,sh}`; ở đây phải
#       loại đích danh vì vẫn cố ý giữ dạng tiền tố `selfcheck_*.py` của 3 study R&D Taylor.
#   Đo sau khi vá: 236 -> 155 file (bỏ 77 worktree + 4 harness), KHÔNG file hợp lệ nào bị mất.
# BỔ SUNG 2026-09-12 (weekly ops audit, job Mike_20260911_204825) — loại `mike_paseo/`:
#   ảnh chụp ĐÓNG BĂNG của `mike/` tại 2026-08-28 (git HEAD `0e29acb8`, KB v2611 vs mike v2932),
#   user đã đưa vào `.gitignore` của repo ngoài 2026-09-08 sau sự cố gitlink treo. Không dòng
#   crontab nào trỏ tới nó; file duy nhất "mới" trong cây là artifact do CHÍNH bộ quét này ghi ra.
#   Nó chiếm 84/248 file (34%) và đóng góp 3/6 FAIL của lượt 09-12 — trong đó
#   `daily_retro_wake_metrics_selfcheck.sh` đã bị RETIRE khỏi mike/ ở commit `30648b51` (khối nó
#   gác bị gỡ khỏi daily_retro.sh, `13f7bd59`) ⇒ đỏ ZOMBIE, gác một thứ không còn tồn tại.
#   Đây đúng tiêu chí "không phải production HEAD" mà 2 lần vá trước (08-15, 08-22) đã dùng.
#   Muốn bật lại: xoá đúng 1 dòng `grep -vE "^\./mike_paseo/"` dưới đây.
# BỔ SUNG 2026-10-10 (weekly ops audit) — loại `archive/` (file đã archive 09-14, import hàm đã gỡ
#   khỏi trading_bot ⇒ đỏ zombie) và `tbot/` (bot KHÁC, write-scope riêng theo tbot/README.md, cần
#   `yaml` không có trong cả python3 lẫn wc_venv ⇒ đỏ môi trường mỗi tuần). Cùng tiêu chí trên.
mapfile -t FILES < <(cd "$WC_ROOT" && find . \( -iname "*selfcheck*.py" -o -iname "*selfcheck*.sh" \) \
  2>/dev/null | grep -v node_modules | grep -v __pycache__ \
  | grep -vE "/exp_|/job_2026|v4final_exp|/data/fscore_c30v" \
  | grep -vE "(^|/)wt-|(^|/)pending_|/\.claude/worktrees/" \
  | grep -vE "^\./mike_paseo/" \
  | grep -vE "^\./(archive|tbot)/" \
  | grep -vE "/patch_[^/]*_selfcheck\.py$" \
  | grep -vE "/(run_selfchecks\.sh|selfcheck_baseline_diff\.py|selfcheck_scope_map\.sh|selfcheck_weekly_baseline_check\.sh)$" \
  | grep -vE "/mike/bin/pillar2_live/selfcheck_parity\.py$" \
  | sed 's|^\./||' | sort)

echo "Tìm thấy ${#FILES[@]} selfcheck (đã loại exp_*/job_2026*/v4final_exp + wt-*/pending_*/.claude/worktrees/* + mike_paseo/ + 4 harness — không phải production HEAD)."

# 2) Phân loại tier — grep heuristic. LẦN ĐẦU CHẠY THẬT (2026-08-01) bắt được chính heuristic
# này thiếu: chỉ khớp literal "bq query"/"bq show" bỏ sót MỌI script gọi qua wrapper
# `simulate_holistic_nav.bq()` (10 file) — 1 trong số đó (immutable_publish_selfcheck.py) ăn
# hết timeout 300s vì bị coi nhầm là offline. Thêm pattern import wrapper. Sai lệch còn lại chỉ
# ảnh hưởng THỨ TỰ chạy — file LIVE lọt lưới vẫn chạy (chỉ timeout dài hơn dự kiến), file
# offline bị phân nhầm "live" thì bị bỏ qua khi không có --live (an toàn hơn, không phải
# false-negative nguy hiểm).
is_live() {
  # `vnstock` thêm 2026-09-26 (weekly ops audit): `orb_pt_appendonly_selfcheck.py` tự khai trong
  # docstring "KHÔNG đưa vào run_selfchecks.sh: mỗi lần chạy gọi vnstock THẬT 4 lần (phụ thuộc
  # mạng + rate limit của vendor)" — nhưng glob `*_selfcheck.py` vẫn nhặt nó lên, và vì
  # `is_live()` không biết `vnstock` nên nó bị xếp `offline` (trần 60s) ⇒ rc=124 mỗi lần.
  # Đo thật 2026-09-26: chạy 900s vẫn chưa xong và KHÔNG in ra dòng nào. Xếp `live` ⇒ SKIP ở
  # lần chạy mặc định (đúng ý tác giả: "chạy TAY khi sửa orb_pt.py") và thôi đập vendor mỗi ngày.
  grep -qE "bq query|bq show|dnse_api|vnstock|requests\.(get|post)|urllib\.request|subprocess.*[\"']bq |from simulate_holistic_nav import|import simulate_holistic_nav|state_publish_immutable" \
    "$WC_ROOT/$1" 2>/dev/null
}

PASS=0; FAIL=0; SKIP=0
RESULTS=()   # "file|tier|status|seconds"

for f in "${FILES[@]}"; do
  tier="offline"
  is_live "$f" && tier="live"
  if [ "$tier" = "live" ] && [ "$RUN_LIVE" -ne 1 ]; then
    SKIP=$((SKIP + 1))
    RESULTS+=("$f|$tier|SKIP(--live để chạy)|-")
    continue
  fi
  # offline = sandbox tmpdir, phải nhanh (giây) — 60s đủ rộng phòng máy chậm; live = BQ/network
  # thật, cho tới 300s. immutable_publish tạo/đọc/drop sandbox BQ và đã đo >300s,
  # nên có budget 720s riêng. Timeout mismatch (offline hoá ra chậm) tự nó LÀ 1 finding đáng xem lại
  # phân loại, không chỉ tăng số cho qua.
  t=60; [ "$tier" = "live" ] && t=300
  [ "$f" = "immutable_publish_selfcheck.py" ] && t=720
  # Ngoại lệ ĐO THẬT (weekly audit 2026-08-29): 2 file offline vượt 60s nên báo rc=124 giả
  # mỗi tuần, che lấp FAIL thật. Đã kiểm chứng bằng cách chạy tay với timeout rộng:
  #   due_diligence_selfcheck.py   71,8s — 49/49 OK (chậm vì trading_bot.due_diligence chạm BQ
  #                                lúc import; is_live() chỉ grep FILE selfcheck nên không thấy).
  #                                KHÔNG đổi sang tier live: làm vậy nó bị SKIP ở lần chạy mặc
  #                                định = MẤT coverage, tệ hơn là chờ lâu.
  #   merge_park_orders_selfcheck.py 90,6s — PASS toàn bộ; thuần offline, chỉ là nặng tính toán.
  # Khớp theo HẬU TỐ để bản sao mike_paseo/ cũng được cùng budget (nếu chỉ khớp đường dẫn
  # tuyệt đối thì bản sao vẫn rc=124 giả — đúng lỗi đang sửa, chỉ dịch sang chỗ khác).
  case "$f" in
    *due_diligence_selfcheck.py|*merge_park_orders_selfcheck.py) t=240 ;;
    # weekly ops audit 2026-10-10: đo tay 75s, 47/47 PASS — rc=124 dưới trần 60s là giả.
    *dispatch_token_telemetry_selfcheck.py) t=240 ;;
    # weekly ops audit 2026-10-17: đo tay cli_provider 69s (23/23 PASS), deposit_fallback_direction
    # 170s (ALL PASS) — rc=124 dưới trần 60s là giả.
    *cli_provider_selfcheck.sh) t=240 ;;
    *deposit_fallback_direction_selfcheck.py) t=360 ;;
    # weekly ops audit 2026-10-24: đo tay livermore 395s (36/36 mutant chết, rc=0) — rc=124 dưới trần 60s là giả.
    *livermore_selfcheck.py) t=600 ;;
    # weekly ops audit 2026-10-31: đo tay sunday_plan_round 686s (239/239 x các TZ, 43/43 mutant chết,
    # rc=0) — khớp trần 1500 của selfcheck_baseline.json; oshares_dcf 64s (mọi mutant bị giết, rc=0).
    # Cả hai rc=124 dưới trần 60s là giả.
    *sunday_plan_round_selfcheck.sh) t=1500 ;;
    # R10 (2026-10-31, job Taylor_20261031_064246): đo tay oshares_dcf R10 170s wall một mình, 230s khi 4 tiến trình
    # nặng song song (TZ=UTC --bq, 44/44 mutant
    # chết, rc=0; R9 đã 150s+) — 240 sát trần ⇒ 480 (2,8× số đo một mình, 2,1× số đo song song).
    # Sweep 2026-11-06 (job Taylor_20261106_093005): R11/R12 them C21-C23 + M47-M59 ⇒ đo tay 545s một mình
    # (57/57 mutant chết, rc=0) — 480 thành TIMEOUT giả ⇒ 1100 (~2x), khớp slow_files selfcheck_baseline.json.
    *oshares_dcf_selfcheck.py) t=1100 ;;
    # cùng đợt: fa_ratings_ticker_gate 95s (ALL ENVIRONMENTS OK, chạy 3 TZ) — rc=124 giả.
    *fa_ratings_ticker_gate_selfcheck.sh) t=240 ;;
    # weekly ops audit 2026-11-14 (job Mike_20261114_075225): đo tay annualization_basis 60s (PASS, sát
    # trần), book_clearing_g3 228s (PASS — 0 lỗi; có test tranh khoá 0,6s cố ý), report_gate_quarterly
    # 142s (rc=0). Cả ba rc=124 dưới trần 60s là giả.
    *annualization_basis_selfcheck.py) t=240 ;;
    *book_clearing_g3_selfcheck.py) t=480 ;;
    *report_gate_quarterly_selfcheck.py) t=300 ;;
    # cùng lượt: due_diligence_corp_flags 125s rc=0; report_v2 KHÔNG treo — build.py render PDF cho
    # 2 account × 3 cadence × 2 lần (kiểm tất định), đo >16 phút với ~120 assertion `ok`, 0 FAIL
    # (máy có 2 bản chạy song song lúc đo ⇒ số đo bi quan).
    *due_diligence_corp_flags_selfcheck.py) t=300 ;;
    *report_v2_selfcheck.py) t=1800 ;;
    # sweep selfcheck-red 05/12 (Wags_20261204_215524): lag_dd_gate 193s rc=0, 107/107 mutant chet —
    # TIMEOUT 150s la do gia; khop slow_files selfcheck_baseline.json.
    *lag_dd_gate_selfcheck.py) t=480 ;;
    # sweep selfcheck-red 20/11 (Wags_20261120_093002): ai_momentum_cron 159-160s rc=0 (TZ=ICT/UTC) —
    # đồng bộ với kb/selfcheck_baseline.json slow_files (runner selfcheck_weekly_baseline_check.sh).
    *ai_momentum_cron_selfcheck.sh) t=360 ;;
    # weekly ops audit 2026-11-21 (job Mike_20261120_222134): đo tay cpi_vn_tier15 81s (assertions
    # FAILED 0, PASS), snapshot_macro_commodity_vintage 74s (26 PASS, ALL PASS, chạm BQ thật) —
    # rc=124 dưới trần 60s là giả.
    *cpi_vn_tier15_selfcheck.py) t=240 ;;
    *snapshot_macro_commodity_vintage_selfcheck.py) t=240 ;;
    # weekly ops audit 2026-12-05 (job Mike_20261204_222225): selfcheck_macro_snapshot_asof đo một
    # mình 48,6s ALL PASS (chạm BQ) — rc=124 dưới trần 60s khi chạy song song là giả.
    # (Cùng lượt loại pillar2_live/selfcheck_parity.py khỏi khám phá: CLI so 2 CSV, thiếu tham số ⇒ rc=2 usage.)
    *selfcheck_macro_snapshot_asof.py) t=240 ;;
  esac
  # Ngoại lệ thứ 2 — ĐO THẬT (weekly ops audit 2026-09-19): report_return_gate_selfcheck.py
  # tự khai trong docstring "~8-10 phút, chạm BQ" cho bộ 4 test, nên dưới trần 60s nó rc=124
  # CHẮC CHẮN, mỗi ngày, từ 2026-09-12 (7 ngày đỏ liên tục — không phải regression production,
  # là lệch giữa chi phí thật của file và trần của runner). `is_live()` không bắt được vì file
  # gọi `report_return_gate.py` qua subprocess chứ không có literal `bq query` nào.
  # Không đẩy sang tier live (= SKIP ở lần chạy mặc định = MẤT coverage, đúng lý do đã ghi ở
  # khối trên): lần mặc định chạy `--root-only` — đo thật 2026-09-19: 4/4 PASS trong ~30s, và
  # đó CHÍNH LÀ 4 assertion phủ sự cố gốc (ROOT sai trong worktree + RED control bản cũ).
  # 2 test còn lại (chạy cổng thật, chạm BQ) chỉ chạy ở `--live` với budget 720s.
  SC_ARGS=()
  case "$f" in
    *report_return_gate_selfcheck.py)
      if [ "$RUN_LIVE" -eq 1 ]; then t=720; else SC_ARGS=(--root-only); t=120; fi ;;
  esac
  start=$(date +%s)
  if [[ "$f" == *.sh ]]; then
    ( cd "$WC_ROOT" && timeout "$t" bash "$f" "${SC_ARGS[@]+"${SC_ARGS[@]}"}" ) >/tmp/rsc_out.$$ 2>&1
    rc=$?
  else
    ( cd "$WC_ROOT" && timeout "$t" "$PY" "$f" "${SC_ARGS[@]+"${SC_ARGS[@]}"}" ) >/tmp/rsc_out.$$ 2>&1
    rc=$?
  fi
  dur=$(( $(date +%s) - start ))
  if [ "$rc" -eq 0 ]; then
    PASS=$((PASS + 1)); status="PASS"
  else
    FAIL=$((FAIL + 1)); status="FAIL(rc=$rc)"
    echo "--- FAIL: $f (rc=$rc, ${dur}s) ---"
    tail -15 /tmp/rsc_out.$$
  fi
  RESULTS+=("$f|$tier|$status|${dur}s")
  rm -f /tmp/rsc_out.$$
done

# 3) Ghi state (JSON, machine-readable — cho lần chạy sau đối chiếu "mới FAIL" vs "FAIL từ lâu").
python3 - "$STATE_FILE" "${RESULTS[@]}" <<'PYEOF'
import json, sys, datetime
state_file = sys.argv[1]
now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
try:
    prev = json.load(open(state_file))
except Exception:
    prev = {}
for row in sys.argv[2:]:
    f, tier, status, dur = row.split("|")
    entry = prev.get(f, {})
    entry["tier"] = tier
    entry["last_run"] = now
    entry["last_status"] = status
    if status.startswith("PASS"):
        entry["last_green"] = now
    prev[f] = entry
with open(state_file + ".tmp", "w") as fh:
    json.dump(prev, fh, ensure_ascii=False, indent=1, sort_keys=True)
import os
os.replace(state_file + ".tmp", state_file)
PYEOF

# 4) Snapshot registry.md — SINH LẠI mỗi lần chạy, không hand-maintain (tránh đúng lớp trôi
# việc này sinh ra để bịt). Header cảnh báo rõ đây là auto-generated.
{
  echo "---"
  echo "kind: reference"
  echo "title: Selfcheck registry — snapshot tự sinh, ĐỪNG sửa tay"
  echo "generated_by: bin/run_selfchecks.sh"
  echo "generated_at: $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "---"
  echo
  echo "# Selfcheck registry (auto-generated, ĐỪNG sửa tay — sửa \`bin/run_selfchecks.sh\`)"
  echo
  echo "Chạy: \`bash mike/bin/run_selfchecks.sh [--live]\`. Lần gần nhất: $PASS PASS / $FAIL FAIL / $SKIP SKIP (live)."
  echo
  echo "| File | Tier | Status | Thời gian |"
  echo "|---|---|---|---|"
  for row in "${RESULTS[@]}"; do
    IFS='|' read -r f tier status dur <<< "$row"
    echo "| \`$f\` | $tier | $status | $dur |"
  done
} > "$REGISTRY_MD"

echo
echo "=== TỔNG: $PASS PASS / $FAIL FAIL / $SKIP SKIP (live, dùng --live để chạy) / ${#FILES[@]} tổng ==="
echo "State: $STATE_FILE | Registry: $REGISTRY_MD"
[ "$FAIL" -gt 0 ] && exit 1
exit 0
