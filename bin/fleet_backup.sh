#!/usr/bin/env bash
# fleet_backup.sh — ONE daily backup of EVERYTHING to GitHub (non-interactive, stored PAT).
#   1) consolidate fleet bus -> KB (best-effort; has its own flock)
#   2) commit + push the mike fleet repo to the 'mike-fleet' branch of minhtrido2023/thanhdt
#   3) run the main workspace backup (~/thanhdt/backup.sh): scrub -> secret-gate -> push main
# Logs each step and reports push failures (e.g. expired PAT) instead of failing silently.
set -uo pipefail
MIKE="/home/trido/thanhdt/WorkingClaude/mike"
ts="$(date -u +%FT%TZ)"
echo "==================== fleet_backup $ts ===================="

# 1) consolidate bus -> KB so the backup captures the latest knowledge
"$MIKE/bin/consolidate.sh" >/dev/null 2>&1 || echo "WARN: consolidate skipped/failed"

# 1b) mirror live native-subagent defs (~/.claude/agents) into the repo so the backup captures them
"$MIKE/bin/sync_native_agents.sh" || echo "WARN: native-agent sync skipped/failed"

# 2) fleet repo (own git) -> github:mike-fleet  (bus/logs/locks/state are gitignored in mike)
# Allowlist staging: chi stage cac vung code/config/KB/reports chuan; KHONG dung `git add -A`
# tren root de tranh keo rac thu nghiem (agents/Taylor/research, exp_*, MagicMock...) vao Git.
echo "==> Fleet repo -> github:mike-fleet"
_ALLOW_PATHS=(
  MIKE.md MIKE_ext.md CHILD_TEMPLATE.md SETUP.md .gitignore .pre-commit-config.yaml
  bin hooks config kb agents_native systemd templates decision_templates tests
  webui_work_tree .claude data reports agents/_reviewers
)
_stage_paths=()
for _p in "${_ALLOW_PATHS[@]}"; do
  [ -e "$MIKE/$_p" ] && _stage_paths+=("$_p")
done
for _ag in "$MIKE"/agents/*; do
  [ -d "$_ag" ] || continue
  [ -f "$_ag/CLAUDE.md" ] && _stage_paths+=("agents/$(basename "$_ag")/CLAUDE.md")
  [ -d "$_ag/.claude" ] && _stage_paths+=("agents/$(basename "$_ag")/.claude")
done
if [ "${#_stage_paths[@]}" -gt 0 ]; then
  git -C "$MIKE" add -A -- "${_stage_paths[@]}"
fi
# GitHub HARD-rejects any blob >100MB (GH001) — one such file blocks EVERY later push until
# history is rewritten (incident 2026-11-12: 113MB .pkl in Taylor research via this add -A).
# Unstage oversized files BEFORE they can enter a commit; file stays on disk, loudly reported.
# `git reset` (NOT `git rm --cached`): a tracked file that merely GREW past the limit goes back
# to its HEAD version in the index instead of being staged as a DELETION (arch-review b4d46c33).
# --no-renames: a renamed/copied big blob shows up as plain A, not R/C that --diff-filter=AM misses.
# unstage_oversized() is extracted + tested by bin/fleet_backup_guard_selfcheck.sh — keep it standalone.
unstage_oversized() {
  local repo="$1" limit="${FLEET_BACKUP_MAX_BYTES:-95000000}" f n=0
  while IFS= read -r -d '' f; do
    [ -f "$repo/$f" ] && [ "$(stat -c %s "$repo/$f")" -gt "$limit" ] || continue
    git -C "$repo" reset -q -- "$f" && { echo "   WARN: unstaged >95MB file (GitHub limit 100MB): $f — add to .gitignore"; n=$((n+1)); }
  done < <(git -C "$repo" diff --cached --name-only --no-renames --diff-filter=AM -z)
  return 0
}
unstage_out="$(unstage_oversized "$MIKE")"
if [ -n "$unstage_out" ]; then
  echo "$unstage_out"
  # surface to a channel someone reads (bus -> KB + ops_health), not only backup.log
  "$MIKE/bin/append_event.sh" Wags finding "fleet-backup-unstaged-oversized-$(date -u +%F)" \
    "fleet_backup bỏ khỏi commit file >95MB (còn trên đĩa, cần gitignore): $(echo "$unstage_out" | sed 's/.*limit 100MB): //; s/ — add.*//' | tr '\n' ' ')" >/dev/null 2>&1 || true
fi
# commit_excluding_rejected() — user duyệt 2026-11-29 (phương án A, bus question
# Mike/retro-pattern-recurring-fleet-backup-blocked-by-shared-index-gate): 3 đêm liền (27-29/11)
# commit backup TOÀN index bị cổng pre-commit chặn vì vài file (2 lỗi ruff + CSV hygiene) ⇒ cả
# ngày làm việc không vào backup. Cổng GIỮ NGUYÊN (không warn/SKIP); khi nó từ chối, loại RIÊNG
# những file staged mà hook Failed gọi tên (bin/precommit_rejected_paths.py), rồi thử lại phần
# còn lại. Lặp vì repo_hygiene_gate chỉ liệt kê 20 vi phạm/lần, collision gate 8 path/lần.
# Hook Failed mà KHÔNG gọi tên file staged nào ⇒ dừng, FAIL như cũ (không đoán).
# In ra stdout dòng "   EXCLUDED: <path>" cho mỗi file bị loại (caller gom để báo đỏ).
# Trả 0 = đã commit; 2 = loại hết, không còn gì; 1 = FAIL commit.
# Extracted + tested by bin/fleet_backup_guard_selfcheck.sh — keep it standalone.
commit_excluding_rejected() {
  local repo="$1" msg="$2" max="${FLEET_BACKUP_MAX_ROUNDS:-20}" round=0 err names lst
  local py="${FLEET_BACKUP_REJECTED_PY:-/home/trido/thanhdt/WorkingClaude/mike/bin/precommit_rejected_paths.py}"
  lst="$(mktemp)"
  while [ "$round" -lt "$max" ]; do
    round=$((round+1))
    if git -C "$repo" diff --cached --quiet; then rm -f "$lst"; return 2; fi
    if err="$(MIKE_KB_SIZE_GATE=warn git -C "$repo" commit -q -m "$msg" 2>&1)"; then
      rm -f "$lst"; return 0
    fi
    git -C "$repo" diff --cached --name-only --no-renames -z >"$lst"
    names="$(python3 "$py" "$lst" <<<"$err")"
    if [ -z "$names" ]; then
      echo "   FAIL fleet commit (vòng $round) — cổng từ chối nhưng không gọi tên file staged nào:"
      echo "$err" | sed 's/^/     /'
      rm -f "$lst"; return 1
    fi
    while IFS= read -r f; do
      git -C "$repo" reset -q -- "$f" && echo "   EXCLUDED: $f"
    done <<<"$names"
  done
  echo "   FAIL fleet commit — quá $max vòng loại file, dừng. Output cổng vòng cuối:"
  echo "$err" | sed 's/^/     /'
  rm -f "$lst"; return 1
}
if git -C "$MIKE" diff --cached --quiet; then
  echo "   (no fleet changes to commit)"
else
  commit_out="$(commit_excluding_rejected "$MIKE" "fleet backup $ts")"; commit_rc=$?
  [ -n "$commit_out" ] && echo "$commit_out"
  excluded="$(sed -n 's/^   EXCLUDED: //p' <<<"$commit_out")"
  case "$commit_rc" in
    0) echo "   committed: $(git -C "$MIKE" rev-parse --short HEAD)" ;;
    2) echo "   (mọi file staged đều bị cổng từ chối — không còn gì để commit)" ;;
    *) # Push below still runs on purpose (arch-review round 2, 2026-08-12): backing up what IS
       # committed beats skipping the backup entirely — but say loudly that it is the OLD head.
       echo "   FAIL fleet commit — hôm nay KHÔNG vào backup, push dưới đây chỉ đẩy HEAD CŨ" ;;
  esac
  if [ -n "$excluded" ] || [ "$commit_rc" = 1 ]; then
    n_ex="$(grep -c . <<<"$excluded")"
    list="$(head -25 <<<"$excluded" | sed 's/^/• /')"
    [ "$n_ex" -gt 25 ] && list="$list
… và $((n_ex-25)) file khác (xem logs/backup.log)"
    if [ "$commit_rc" = 1 ]; then head_line="🔴 fleet_backup: commit FAIL — hôm nay KHÔNG vào backup (xem logs/backup.log)."
    else head_line="🔴 fleet_backup: $n_ex file bị cổng pre-commit từ chối ⇒ ĐÃ GỠ khỏi index chung (git reset, file vẫn trên đĩa) và KHÔNG vào backup đêm nay; phần còn lại đã commit. Chủ file: sửa/gitignore rồi git add lại:"
    fi
    # Known limit (arch-review 29/11 #4): code_quality_gate có thể đã ghi+stage baseline ruff cho
    # 1 file .py ở vòng trước rồi file đó bị cổng KHÁC loại ⇒ baseline đã commit lệch HEAD của file
    # đó. Không tự khôi phục baseline (có thể đè sửa tay đã stage) — nói ra để người xử lý.
    if grep -qE '^bin/.*\.py$' <<<"$excluded" && git -C "$MIKE" diff --name-only HEAD~1 HEAD -- kb/code_quality_baseline.json 2>/dev/null | grep -q .; then
      head_line="$head_line
(ⓘ commit này có đổi kb/code_quality_baseline.json trong khi có file bin/*.py bị loại — kiểm baseline của các file đó có lệch không)"
    fi
    msg_red="$head_line${excluded:+
$list}"
    "$MIKE/bin/append_event.sh" Wags error "fleet-backup-excluded-rejected-$(date -u +%F)" \
      "$(python3 -c 'import json,sys; print(json.dumps({"commit_rc": int(sys.argv[1]), "excluded": [l for l in sys.argv[2].splitlines() if l]}, ensure_ascii=False))' "$commit_rc" "$excluded")" \
      >/dev/null 2>&1 || echo "   WARN: append_event báo đỏ thất bại"
    "$MIKE/bin/notify_thread.sh" "$msg_red" architecture >/dev/null 2>&1 \
      || echo "   WARN: notify_thread architecture thất bại — báo đỏ CHỈ nằm trên bus + log này"
  fi
fi
# stderr is CAPTURED, not discarded: the old 2>/dev/null + fixed "PAT expired?" hint misdiagnosed
# a GH001 large-file rejection as an auth problem for 2 nights (2026-11-10/11).
if push_err="$(git -C "$MIKE" push -q github HEAD:mike-fleet 2>&1)"; then
  echo "   OK fleet pushed: $(git -C "$MIKE" rev-parse --short HEAD)"
else
  if echo "$push_err" | grep -qiE 'GH001|large file|exceeds .*file size limit'; then
    echo "   FAIL fleet push — FILE >100MB trong lịch sử chưa push (KHÔNG phải PAT); cần gỡ khỏi history:"
  elif echo "$push_err" | grep -qiE 'authentication|401|403|invalid username|token'; then
    echo "   FAIL fleet push — lỗi AUTH (PAT hết hạn/sai?) — tạo token mới trong ~/.git-credentials:"
  else
    echo "   FAIL fleet push — lý do khác, xem stderr:"
  fi
  echo "$push_err" | grep -v -iE 'https://[^ ]*:[^ ]*@' | tail -15 | sed 's/^/     /'
fi

# 3) main workspace backup (code, docs, data reports, scrubbed Claude history)
echo "==> Main workspace backup"
/home/trido/thanhdt/backup.sh "auto-backup $ts" || echo "   FAIL main backup"

echo "==================== done $ts ===================="
