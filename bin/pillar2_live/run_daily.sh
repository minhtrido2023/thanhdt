#!/usr/bin/env bash
# run_daily.sh — wrapper chạy pillar2_live hằng ngày: pull_raw.py → run_shadow_v22.py --daily.
# CHƯA CÀI CRON. Dòng đề xuất (cần user duyệt + đăng ký kb/cron_registry.md trước khi bật):
#   20 18 * * 1-5  /home/trido/thanhdt/WorkingClaude/mike/bin/pillar2_live/run_daily.sh >> /home/trido/thanhdt/WorkingClaude/data/pillar2_live/run_daily.log 2>&1
#   (UTC 18:20 = 01:20 ICT thứ 3–7, sau sync bq_cache 23:45 ICT.)
# Khoá: wrapper giữ run_daily.sh.lock (chống chồng lượt cron); hai script Python tự giữ pipeline.lock chung
# (cùng khoá với --lock-cohort chạy tay) ⇒ hai file khoá khác nhau, không tự khoá chết.
# Mã thoát: 0 = OK hoặc không có ngày mới (và KHÔNG trễ); 3 = RAW_STALE; 4 = ASOF_LAG (ticker_1m chậm ≥2 phiên so với
# ticker — bắn CẢ khi không có ngày mới, arch-review R2 lỗi A); 75 = lượt trước còn chạy; 124 = timeout; khác = lỗi.
# Mọi rc≠0: wrapper in đúng 1 dòng tóm tắt bắt đầu bằng '❌ ' (cron mail / ops_health bắt theo dòng này).
# Tham số hoá (selfcheck_wrapper.py dùng; prod để mặc định): PILLAR2_WC, PILLAR2_PY, PILLAR2_META, PILLAR2_ENV_FILE,
# PILLAR2_TIMEOUT_S. Mọi đường dẫn ghi đều suy từ PILLAR2_WC/PILLAR2_META và truyền TƯỜNG MINH cho 2 script Python.
set -uo pipefail

WC="${PILLAR2_WC:-/home/trido/thanhdt/WorkingClaude}"
PY="${PILLAR2_PY:-/home/trido/thanhdt/wc_venv/bin/python}"
META="${PILLAR2_META:-$WC/data/pillar2_v22_shadow_latest.meta.json}"
ENV_FILE="${PILLAR2_ENV_FILE:-$WC/wc_env.sh}"
TIMEOUT_S="${PILLAR2_TIMEOUT_S:-1800}"
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LIVE_DIR="$WC/data/pillar2_live"
OUT_DIR="$(dirname "$META")"
TAG="pillar2_live/run_daily"

if [ ! -r "$ENV_FILE" ]; then
    echo "❌ $TAG: không đọc được env file $ENV_FILE — không chạy"
    exit 2
fi
# shellcheck source=/dev/null
source "$ENV_FILE"   # prod: TZ=Asia/Ho_Chi_Minh, CLOUDSDK_CONFIG cho BQ (pull_raw chỉ SELECT)

mkdir -p "$LIVE_DIR"
exec 9>"$LIVE_DIR/run_daily.sh.lock"
if ! flock -n 9; then
    echo "❌ $TAG: lượt trước còn chạy (giữ $LIVE_DIR/run_daily.sh.lock) — bỏ lượt này"
    exit 75
fi
echo "[$(TZ='Asia/Ho_Chi_Minh' date '+%F %T %Z')] $TAG start"

# 1) Có ngày mới không / có trễ không (run_shadow_v22.wrapper_check — KHÔNG ghi gì).
_err_file="$(mktemp)"
_chk="$("$PY" "$HERE/run_shadow_v22.py" --check-new --root "$WC" --out-dir "$OUT_DIR" --meta "$META" 2>"$_err_file" | tail -n 1)"
_rc=$?
if [ "$_rc" -ne 0 ] || [ -z "$_chk" ]; then
    echo "❌ $TAG: kiểm ngày mới lỗi rc=$_rc — lỗi thật: $(tail -n 3 "$_err_file" | tr '\n' ' ')"
    rm -f "$_err_file"
    exit $(( _rc == 0 ? 1 : _rc ))
fi
rm -f "$_err_file"
read -r _state _asof _last _lag _itf_lag _tk_max _t1m_max <<<"$_chk"
case "$_state" in
    NEW) echo "$TAG: ngày mới asof $_asof (latest trước: $_last)" ;;
    SAME)
        echo "$TAG: bq_cache chưa có ngày mới (asof $_asof, latest $_last, ticker $_tk_max, ticker_1m $_t1m_max) — không chạy"
        exit 0 ;;
    LAG)
        echo "❌ $TAG: ASOF_LAG — không có ngày mới: ticker_1m max $_t1m_max chậm $_lag phiên so với ticker max $_tk_max (latest itf_asof $_last chậm $_itf_lag phiên); consumer sẽ che ITF/insider sau 5 ngày, P2 sau 35 ngày"
        exit 4 ;;
    *)
        echo "❌ $TAG: kiểm ngày mới trả trạng thái lạ: '$_chk'"
        exit 1 ;;
esac

# 2) Kéo raw (BQ SELECT-only) — tự giữ pipeline.lock, ghi manifest sau cùng.
timeout "$TIMEOUT_S" nice -n 10 "$PY" "$HERE/pull_raw.py" --raw-dir "$LIVE_DIR/raw"
_rc=$?
if [ "$_rc" -ne 0 ]; then
    echo "❌ $TAG: pull_raw.py rc=$_rc (124=timeout ${TIMEOUT_S}s) — raw giữ bộ cũ/không manifest; KHÔNG chạy run_shadow"
    exit "$_rc"
fi

# 3) Tính + ghi latest (P2 tự refresh theo tuổi/fingerprint — không có cờ weekly riêng).
timeout "$TIMEOUT_S" nice -n 10 "$PY" "$HERE/run_shadow_v22.py" --daily --root "$WC" --raw-dir "$LIVE_DIR/raw" \
    --out-dir "$OUT_DIR" --state-dir "$LIVE_DIR/state"
_rc=$?
case "$_rc" in
    0) echo "[$(TZ='Asia/Ho_Chi_Minh' date '+%F %T %Z')] $TAG OK asof $_asof" ;;
    3) echo "❌ $TAG: run_shadow_v22 rc=3 RAW_STALE — latest đã ghi nhưng che insider/CRP (xem meta raw_guard)" ;;
    4) echo "❌ $TAG: run_shadow_v22 rc=4 ASOF_LAG — ticker_1m chậm ≥2 phiên so với ticker (xem meta asof_lag_sessions)" ;;
    124) echo "❌ $TAG: run_shadow_v22 timeout ${TIMEOUT_S}s — latest giữ bản cũ" ;;
    *) echo "❌ $TAG: run_shadow_v22 rc=$_rc — lỗi, latest giữ bản cũ (xem stderr phía trên)" ;;
esac
exit "$_rc"
