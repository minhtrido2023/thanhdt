#!/usr/bin/env bash
# Weekly refresh for L2-L8 structural lenses fed into rating_8l.py / unified_screener.py / rank_8l.py.
# Continues across all 6 scripts so a transient failure in one lens does not block the other 5,
# prints per-script status/timing, and exits non-zero if any lens failed.
set -uo pipefail

_IN_WORKDIR="${WORKDIR_8L:-}"
# shellcheck source=/dev/null
source /home/trido/thanhdt/WorkingClaude/wc_env.sh
if [ -n "$_IN_WORKDIR" ]; then
    export WORKDIR_8L="$_IN_WORKDIR"
fi

SCRIPT_DIR="/home/trido/thanhdt/WorkingClaude"
PY="${DNA_PYEXE:-/home/trido/thanhdt/wc_venv/bin/python}"
mkdir -p "$WORKDIR_8L/data"

SCRIPTS=(
    "power_lens.py"
    "cash_machine_screen.py"
    "margin_cycle_detector.py"
    "asset_play_detector.py"
    "saturation_detector.py"
    "cyclical_structural.py"
)

echo "=== refresh_8l_lenses_weekly start $(date '+%Y-%m-%d %H:%M:%S %Z') WORKDIR_8L=$WORKDIR_8L ==="
FAILED=()

for sc in "${SCRIPTS[@]}"; do
    echo ""
    echo "--- running $sc ($(date '+%H:%M:%S')) ---"
    t0=$(date +%s)
    if "$PY" "$SCRIPT_DIR/$sc"; then
        dt=$(( $(date +%s) - t0 ))
        echo "[OK] $sc (${dt}s)"
    else
        rc=$?
        dt=$(( $(date +%s) - t0 ))
        echo "[FAIL rc=$rc] $sc (${dt}s)" >&2
        FAILED+=("$sc(rc=$rc)")
    fi
done

echo ""
echo "=== refresh_8l_lenses_weekly done $(date '+%Y-%m-%d %H:%M:%S %Z') failures=${#FAILED[@]} ==="
if [ "${#FAILED[@]}" -gt 0 ]; then
    echo "FAILED scripts: ${FAILED[*]}" >&2
    exit 1
fi
exit 0
