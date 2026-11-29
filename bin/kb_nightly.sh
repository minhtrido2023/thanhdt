#!/usr/bin/env bash
# kb_nightly.sh — Nightly KB maintenance (02:00 ICT = 19:00 UTC).
#
# Phases:
#   1. Archive raw consolidation blocks in KNOWLEDGE.md older than KEEP_DAYS.
#   2. Alert if any agent working memory (kb/memory/*.md) exceeds MEM_WARN_KB.
#   3. Commit + backup + Telegram notify.
#   4. On Friday: dispatch Mike headless for LLM editorial review of canonical sections.
#
# "Hippocampal replay": events from episodic buffer → long-term archive.
# LLM reasoning (Friday) = REM phase: compress into structured canonical knowledge.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

KEEP_DAYS="${KB_KEEP_DAYS:-3}"        # hot-tier retention for raw events
MEM_WARN_KB="${KB_MEM_WARN_KB:-5}"    # alert threshold per agent memory file
LOG="$ROOT/logs/kb_nightly.log"
EVENTS_BUFFER="$ROOT/kb/events_buffer.md"

log() { echo "[$(date -u +%Y-%m-%dT%H:%M:%SZ)] $*" | tee -a "$LOG"; }

log "=== kb_nightly START ==="

# ── Phase 0: cursor/consolidate regression selfcheck ───────────────────────────
# Every phase below (1a/1/1b/1b2/1b3) depends on the content-anchored cursor logic in
# mike_json.py + the flush-order/debounce logic in consolidate.sh being correct — that logic
# has already had 3 rounds of real bugs found by independent review on 2026-07-28 (a same-day
# regression chain, see kb/INCIDENTS.md). Run its regression suite BEFORE touching anything
# tonight: it's offline, isolated (own sandbox dirs), ~1s, and its whole purpose ("so this
# never has to happen again for this pipeline") is not delivered by a test nobody runs — an
# earlier round of this exact fix chain wrote a test, then left it wired to nothing.
SELFCHECK_OK=1
if ! python3 "$ROOT/bin/cursor_advance_selfcheck.py" >> "$LOG" 2>&1; then
    SELFCHECK_OK=0
    log "FAIL: cursor_advance_selfcheck.py — cursor/consolidate pipeline regressed, see $LOG"
    "$ROOT/bin/notify.sh" "🔴 kb_nightly: cursor_advance_selfcheck.py FAILED — KB ingestion pipeline có thể đang mất event âm thầm. Phase 1b/1b2 (prune bus/inbox) SKIPPED đêm nay, KHÔNG tự sửa, cần người kiểm ngay: $LOG" >/dev/null 2>&1 || true
    "$ROOT/bin/append_event.sh" Mike error "cursor-selfcheck-failed" \
      "{\"note\": \"kb_nightly Phase 0 selfcheck FAIL — Phase 1b/1b2 SKIPPED dem nay (fail-safe pause, khong tiep tuc prune bang logic da biet loi)\", \"log\": \"$LOG\"}" \
      >/dev/null 2>&1 || true
fi

# consolidate.sh's git-commit SCOPE (separate concern from the cursor logic above — does NOT
# gate Phase 1b/1b2, which only depend on cursor/offset correctness, not commit scope): a
# repo-wide `git add -A` there twice swept an in-progress code edit into an auto-generated
# "consolidate KB vNNNN" commit message on 2026-07-28 (see kb/INCIDENTS.md), fixed by scoping
# to `-- kb/` on both add and commit. Alert-only (not a gate) — a bad commit message is an
# audit-trail annoyance, not a data-loss risk, so it doesn't warrant pausing tonight's prune.
if ! python3 "$ROOT/bin/consolidate_git_scope_selfcheck.py" >> "$LOG" 2>&1; then
    log "FAIL: consolidate_git_scope_selfcheck.py — consolidate.sh may be sweeping unrelated files into its commits again, see $LOG"
    "$ROOT/bin/notify.sh" "🟡 kb_nightly: consolidate_git_scope_selfcheck.py FAILED — consolidate.sh có thể lại cuốn file không liên quan vào commit KB tự động: $LOG" >/dev/null 2>&1 || true
    "$ROOT/bin/append_event.sh" Mike error "consolidate-git-scope-selfcheck-failed" \
      "{\"note\": \"kb_nightly Phase 0 selfcheck FAIL — consolidate.sh git-commit scope co the da regressed\", \"log\": \"$LOG\"}" \
      >/dev/null 2>&1 || true
fi

# check #5 của ops_health_check.sh (kênh backlog `question` DUY NHẤT của fleet) đọc CẢ
# bus/inbox/archive/*.jsonl.gz — nó phụ thuộc TRỰC TIẾP vào layout archive mà Phase 1b2 dưới
# đây tạo ra (EVENT_KEEP_DAYS + đường dẫn/đuôi file). Ràng buộc đó trước chỉ được canh bằng
# văn xuôi trong runbook và đã thất bại IM LẶNG 38 ngày (2 câu hỏi chưa ai trả lời biến mất
# khỏi mọi báo cáo). Chạy ở đây để đổi layout archive là test ĐỎ ngay đêm đó, thay vì phát
# hiện bằng mắt người 1 tháng sau. Alert-only, KHÔNG gate Phase 1b/1b2: check #5 chỉ ĐỌC,
# nó hỏng không làm hỏng dữ liệu prune.
if ! python3 "$ROOT/bin/ops_health_check_selfcheck.py" >> "$LOG" 2>&1; then
    log "FAIL: ops_health_check_selfcheck.py — check #5 (backlog question) regressed, see $LOG"
    "$ROOT/bin/notify.sh" "🟡 kb_nightly: ops_health_check_selfcheck.py FAILED — check #5 (backlog câu hỏi) có thể lại đang bỏ sót question âm thầm; nghi liên quan layout archive Phase 1b2: $LOG" >/dev/null 2>&1 || true
    "$ROOT/bin/append_event.sh" Mike error "ops-health-check5-selfcheck-failed" \
      "{\"note\": \"kb_nightly Phase 0 selfcheck FAIL — check #5 backlog question co the dang bo sot cau hoi (nghi doi layout archive Phase 1b2)\", \"log\": \"$LOG\"}" \
      >/dev/null 2>&1 || true
fi

# ── Phase 0b: post-condition check của Friday editorial dispatch (Wags audit 2026-07-30, P3)
# Dispatch Friday chạy NỀN (`&` ở cuối, xem Phase 5 dưới) — không exit-code check, không
# artifact check. Đã từng im lặng fail 2 TUẦN LIỀN (06-27→07-09, xem comment ở Phase 5) vì
# self-dispatch guard; nguyên nhân ĐÓ đã fix, nhưng cơ chế thiếu-verify khiến điều tương tự có
# thể tái diễn vì lý do KHÁC (phiên Mike lạc đề/chết im — đúng họ lỗi vừa vá ở daily_retro.sh
# + ops_autofix.sh hôm nay) mà không ai biết cho tới khi tự ý phát hiện. Prompt Friday đã bắt
# buộc kết bằng `append_event.sh Mike decision 'kb-weekly-editorial'` — hợp đồng đầu ra đã có
# sẵn, chỉ thiếu người đọc lại. Kiểm NGAY ở lần chạy kế tiếp (thứ Bảy, cùng biến DOW dùng ở
# Phase 5 dưới) xem event đó có xuất hiện trong ~30h qua không (đủ rộng để không kén giờ chạy
# chính xác, hẹp đủ để không lẫn tuần trước). Không tự sửa gì — chỉ log + notify, giống hệt
# tinh thần leftover-draft staleness check của daily_retro.sh.
DOW_CHECK="$(date -u +%u)"
if [ "$DOW_CHECK" -eq 6 ]; then
    SINCE_ISO="$(date -u -d '30 hours ago' +%Y-%m-%dT%H:%M:%SZ 2>/dev/null \
        || date -u -v-30H +%Y-%m-%dT%H:%M:%SZ 2>/dev/null \
        || python3 -c "import datetime; print((datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=30)).strftime('%Y-%m-%dT%H:%M:%SZ'))")"
    FRIDAY_CONFIRMED="$(python3 - "$SINCE_ISO" "$ROOT/bus/inbox/Mike.jsonl" <<'PYEOF' 2>/dev/null || echo no
import json, sys
from datetime import datetime
since_iso, path = sys.argv[1:3]
since = datetime.strptime(since_iso, "%Y-%m-%dT%H:%M:%SZ")
found = False
try:
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            if rec.get("topic") != "kb-weekly-editorial" or rec.get("event_type") != "decision":
                continue
            try:
                rts = datetime.strptime(rec.get("ts", ""), "%Y-%m-%dT%H:%M:%SZ")
            except ValueError:
                continue
            if rts >= since:
                found = True
    print("yes" if found else "no")
except FileNotFoundError:
    print("no")
PYEOF
)"
    if [ "$FRIDAY_CONFIRMED" = "yes" ]; then
        log "Phase 0b: Friday KB editorial post-condition OK (event kb-weekly-editorial tìm thấy trong ~30h qua)."
    else
        log "WARNING Phase 0b: KHÔNG tìm thấy event 'Mike decision kb-weekly-editorial' trong ~30h qua — Friday editorial review tuần này có thể đã lạc đề/chết im, không ai biết."
        "$ROOT/bin/notify.sh" "⚠️ [kb_nightly] Friday KB editorial review tuần này KHÔNG có kết quả xác nhận được (không có bus event 'kb-weekly-editorial' trong ~30h qua) — phiên Mike thứ Sáu có thể đã lạc đề/chết im. Cần người kiểm tra logs/kb_nightly.log của thứ Sáu tuần này." >/dev/null 2>&1 || true
        "$ROOT/bin/append_event.sh" Mike question "kb-weekly-editorial-unconfirmed-$(date -u +%Y-%m-%d)" \
          "{\"reason\":\"khong tim thay event Mike/decision/kb-weekly-editorial trong ~30h truoc lan chay nay\",\"checked_since\":\"$SINCE_ISO\"}" \
          >/dev/null 2>&1 || true
    fi
fi

# ── Lock: Phase 1a/1 (events_buffer.md) + 1b/1b2 (bus/inbox + offsets) ───────
# consolidate.sh holds locks/consolidator.lock while it appends to the same file, and it
# runs after EVERY dispatch (dispatch.sh, run_bot.sh, verify_finding.sh, fleet_backup.sh)
# — not just the :07 cron. Without this lock an append landing between our read and our
# os.replace is erased whole (reproduced by arch-reviewer 2026-07-28, ~23 ms window).
# Required by kb/cron_registry/_adding-cron-policy.md §"File đọc-sửa-ghi → flock cùng lock".
# Phase 1 had this hole before Phase 1a existed; one lock closes both. Phase 1b/1b2 are inside
# the same region too: they rewrite bus/inbox/*.jsonl AND move consolidate.sh's cursors
# (state/offsets), which must not shift under a consolidate run mid-flight.
# Wait, don't skip (nightly must run); if the lock can't be had, skip ONLY these buffer/bus
# phases — a night of unpruned buffer is cheap, a lost finding is not. Released after Phase 1b2.
#
# ⚠️ SCOPE: this lock only excludes consolidate.sh (the other holder of the same lock). It does
# NOT block append_event.sh, which flocks its own per-agent inbox file and can append while we
# hold this. A line appended between our read and our os.replace is therefore still dropped —
# a pre-existing, known residual race, not something Phase 1b/1b2 introduced. It is survivable
# because the appended line is NEW (above the cursor), so the write-back loses it from
# bus/inbox but consolidate has not yet ingested it either. Closing it properly means
# append_event.sh taking this same lock; deliberately not done here (it would serialise every
# agent's writes fleet-wide behind the nightly).
mkdir -p "$ROOT/locks"
exec 8>"$ROOT/locks/consolidator.lock"
BUFFER_LOCK=0
if flock -w 120 8; then
    BUFFER_LOCK=1
else
    log "WARN: không lấy được locks/consolidator.lock sau 120s → BỎ QUA Phase 1a+1 đêm nay (tránh lost-update với consolidate.sh)"
    PRUNE_WARN="buffer phases SKIPPED (lock busy)"
fi

if [ "$BUFFER_LOCK" = 1 ]; then

# ── Phase 1a: strip heartbeats from events_buffer.md (BEFORE Phase 1 archives it) ──
# Same leak Phase 1b fixed for bus/inbox/*.jsonl, one layer up: consolidate.sh copies
# EVERY new bus event into kb/events_buffer.md hourly (cron :07) and after every dispatch
# with no filter, so the hot
# buffer is ~57% heartbeat noise (measured 2026-07-28: 355/623 lines, 200KB) and Phase 1
# below archives that noise VERBATIM into kb/archive/<date>-nightly.md, making it
# permanent (largest archive seen: 660KB).
# Unlike bus/inbox — where Phase 1b keeps the recent HB_KEEP_DAYS window because jobs.sh/
# trace.sh read it for job triage — NOTHING reads heartbeats out of events_buffer.md
# (liveness comes from bus/inbox + bus/registry), so they are worthless here at ANY age:
# drop them all. Every other event_type and every unrecognised/blank line is kept
# byte-for-byte. Also drops "## Consolidation" headers left with no event (only blocks
# that are ENTIRELY heartbeat produce one — measured 3 over a 24-day buffer, not one per
# block), else such a header sinks into Phase 1's canonical bucket and never leaves.
# Atomic write (tmp + os.replace, coding_guidelines §3) + conservation guard. NOTE the
# guard's exact scope: it re-uses HB_RE, so it validates the header-drop loop only — it
# canNOT certify HB_RE itself. KNOWN LIMITATION of HB_RE: fmt_event (mike_json.py:91-92)
# emits a STRING payload verbatim, so a payload containing a real newline renders as
# several physical lines; a heartbeat line QUOTED inside such a payload would be dropped
# mid-payload. Measured 2026-07-28: 3/1981 bus events have multi-line string payloads,
# 0 of them quote an event line → no live exposure, but keep it in mind when an ops agent
# pastes heartbeat lines into an incident report.
# Guarded so a failure can't abort the nightly. Existing kb/archive/*.md = historical
# record, NOT rewritten.
log "Pruning heartbeat lines from kb/events_buffer.md (all ages; nothing reads them here)..."
PRUNE_OUT="$(python3 - "$EVENTS_BUFFER" 2>&1 <<'PYEOF'
import sys, re, os, pathlib

path = pathlib.Path(sys.argv[1])
if not path.exists():
    print("SKIP: no events_buffer.md")
    sys.exit(0)

lines = path.read_text(encoding="utf-8").splitlines(keepends=True)

# A rendered bus event line (mike_json.fmt_event): "- [<ts>] <agent>/<event_type> — <topic>: <payload>"
HB_RE    = re.compile(r'^- \[\d{4}-\d{2}-\d{2}[^\]]*\] [^/\s]+/heartbeat — ')
EVENT_RE = re.compile(r'^- \[\d{4}-\d{2}-\d{2}')
HDR_RE   = re.compile(r'^## Consolidation ')

survivors = [l for l in lines if not HB_RE.match(l)]
removed = len(lines) - len(survivors)

out, i, dropped_hdr = [], 0, 0
while i < len(survivors):
    if HDR_RE.match(survivors[i]):
        j = i + 1
        while j < len(survivors) and not HDR_RE.match(survivors[j]):
            j += 1
        body = survivors[i + 1:j]
        if any(EVENT_RE.match(b) for b in body):
            out.extend(survivors[i:j])
        else:
            out.extend(b for b in body if b.strip())   # keep any stray non-blank text
            dropped_hdr += 1
        i = j
    else:
        out.append(survivors[i])
        i += 1

if removed == 0 and dropped_hdr == 0:
    print("SKIP: no heartbeat lines in events_buffer.md")
    sys.exit(0)

want = [l for l in lines if not HB_RE.match(l) and not HDR_RE.match(l) and l.strip()]
got  = [l for l in out   if not HDR_RE.match(l) and l.strip()]
if want != got:
    print(f"SKIP: conservation FAIL (want={len(want)} got={len(got)}) — events_buffer.md untouched")
    sys.exit(0)

tmp = str(path) + ".tmp"
with open(tmp, "w", encoding="utf-8") as fh:
    fh.writelines(out)
os.replace(tmp, path)
print(f"EVENTS-BUFFER-PRUNE: removed {removed} heartbeat line(s), {dropped_hdr} empty block header(s)")
PYEOF
)" || PRUNE_OUT="events-buffer-prune: python error (non-fatal, buffer untouched) :: $PRUNE_OUT"
echo "$PRUNE_OUT" | tee -a "$LOG"
# Surface only the ABNORMAL outcomes to Phase 4's notification — a prune that quietly
# stops working (conservation FAIL / python error) would otherwise be discoverable only
# by re-measuring the buffer months later, i.e. exactly how this leak was found.
case "$PRUNE_OUT" in
    *"EVENTS-BUFFER-PRUNE:"*|*"SKIP: no heartbeat"*|*"SKIP: no events_buffer"*) ;;
    *) PRUNE_WARN="events_buffer prune: ${PRUNE_OUT%%$'\n'*}" ;;
esac

# ── Phase 1: archive stale raw events ─────────────────────────────────────────
CUTOFF=$(date -u -d "-${KEEP_DAYS} days" +%Y-%m-%d 2>/dev/null \
      || date -u -v-${KEEP_DAYS}d +%Y-%m-%d 2>/dev/null \
      || python3 -c "import datetime; print((datetime.datetime.utcnow()-datetime.timedelta(days=$KEEP_DAYS)).strftime('%Y-%m-%d'))")

log "Archiving consolidator blocks older than $CUTOFF (keep_days=$KEEP_DAYS)..."

ARCHIVE_DATE=$(date -u +%Y-%m-%d)
ARCHIVE_FILE="$ROOT/kb/archive/${ARCHIVE_DATE}-nightly.md"

python3 - "$EVENTS_BUFFER" "$CUTOFF" "$ARCHIVE_FILE" <<'PYEOF'
import sys, re, pathlib, datetime, os

knowledge_path = pathlib.Path(sys.argv[1])
cutoff = sys.argv[2]         # YYYY-MM-DD
archive_path = pathlib.Path(sys.argv[3])

lines = knowledge_path.read_text(encoding='utf-8').splitlines(keepends=True)

# Find separator: line containing the consolidator-append footer marker
# Keep canonical (everything before first raw-event block line)
# A raw-event line = "- [2026-" prefixed (consolidator block entries)
EVENT_RE = re.compile(r'^- \[(\d{4}-\d{2}-\d{2})')

canonical = []
to_keep = []     # recent events (< KEEP_DAYS)
to_archive = []  # old events
last_bucket = None  # bucket của event GẦN NHẤT — None = chưa tới event nào (canonical)

for line in lines:
    m = EVENT_RE.match(line)
    if m:
        last_bucket = to_archive if m.group(1) < cutoff else to_keep
        last_bucket.append(line)
    elif last_bucket is not None:
        # non-event line after events started = continuation or blank between events
        # attach to whichever bucket the last event went to (buffer có thể xen kẽ cũ/mới)
        last_bucket.append(line)
    else:
        canonical.append(line)

archived_count = len([l for l in to_archive if EVENT_RE.match(l)])
if archived_count == 0:
    print(f"SKIP: no events older than {cutoff}")
    sys.exit(0)

# Write archive (append if file exists)
archive_path.parent.mkdir(parents=True, exist_ok=True)
with archive_path.open('a', encoding='utf-8') as f:
    if archive_path.stat().st_size == 0 if archive_path.exists() else True:
        f.write(f"# KB nightly archive — {cutoff} cutoff\n\n")
    f.writelines(to_archive)
    f.flush()
    os.fsync(f.fileno())

# Rewrite events_buffer.md without archived events — tmp+os.replace như Phase 1a (§5).
# Thứ tự archive-TRƯỚC-buffer-SAU là cố ý: kill giữa 2 bước ⇒ đêm sau archive TRÙNG (vô hại);
# đảo lại ⇒ mất to_archive. Kill giữa lúc ghi tmp ⇒ buffer gốc còn nguyên, không mất to_keep.
tmp = str(knowledge_path) + '.tmp'
with open(tmp, 'w', encoding='utf-8') as fh:
    fh.write(''.join(canonical + to_keep))
os.replace(tmp, knowledge_path)
print(f"ARCHIVED: {archived_count} events → {archive_path.name}")
PYEOF

# Phase 1b/1b2 rewrite bus/inbox/*.jsonl AND move consolidate.sh's cursors via cursor_shift —
# exactly the logic Phase 0 just tested. Detecting a regression and pruning with it anyway is
# alert-and-proceed, not fail-safe pause (arch-review round 5, 2026-07-28): a night of
# unpruned bus is cheap, a cursor moved by broken arithmetic is not easily undone.
if [ "${SELFCHECK_OK:-1}" != 1 ]; then
    log "SKIPPED Phase 1b/1b2 (cursor selfcheck failed above) — bus/inbox left untouched tonight"
else

# ── Phase 1b: prune stale heartbeats from bus inbox ───────────────────────────
# Heartbeats are liveness pings — useless once a job ends. They dominate bus/inbox
# (measured 2026-07-27: ~7.2K/8.7K lines fleet-wide, Taylor.jsonl 3MB with 88%
# heartbeat) and inflate every bus read. Drop event_type=="heartbeat" older than
# HB_KEEP_DAYS; keep EVERY other event_type (finding/question/answer/verification/
# decision/error/status/directive) and any unparseable/blank line untouched. Atomic
# per-file write (tmp + os.replace, coding_guidelines §5) so a mid-run kill leaves the
# original intact. Guarded so a prune failure can't abort the nightly commit/backup.
#
# ⚠️ MUST lower state/offsets/<file> by the lines removed BELOW the cursor. consolidate.sh
# reads each inbox from a saved cursor (see its "gather new events" loop); shrinking a file
# without fixing the cursor leaves it past EOF FOREVER, so that agent is never consolidated
# again — exactly what this phase caused fleet-wide on 2026-07-27 (incident found 2026-07-28:
# 9/11 offsets stranded, KB ingestion dead since 07:05Z).
# Do NOT assume every pruned line is inside the already-ingested prefix. It normally is
# (heartbeats older than HB_KEEP_DAYS=3d, consolidate runs hourly at :07 plus after every
# dispatch), but if consolidate has been down longer than HB_KEEP_DAYS the prune reaches
# lines the cursor never read, and subtracting those re-ingests real events as duplicates.
# mike_json.cursor_shift takes the line NUMBERS and counts only those at/below the cursor.
HB_KEEP_DAYS="${KB_HB_KEEP_DAYS:-3}"
HB_CUTOFF=$(python3 -c "import datetime; print((datetime.datetime.utcnow()-datetime.timedelta(days=$HB_KEEP_DAYS)).strftime('%Y-%m-%dT%H:%M:%SZ'))")
log "Pruning heartbeats older than $HB_CUTOFF (keep_days=$HB_KEEP_DAYS) from bus/inbox/*.jsonl..."
python3 - "$HB_CUTOFF" "$ROOT/bus/inbox" "$ROOT/state/offsets" "$ROOT/bin" <<'PYEOF' 2>&1 | tee -a "$LOG" || log "heartbeat-prune: python error (non-fatal, bus untouched)"
import sys, json, os, glob
cutoff_iso = sys.argv[1]   # ISO-8601 Zulu; ts field is same format → lexicographic compare is valid
inbox_dir = sys.argv[2]
offsets_dir = sys.argv[3]
sys.path.insert(0, sys.argv[4])
import mike_json            # the cursor format has exactly ONE owner — see cursor_shift()


def shift_offset(base, removed_idx):
    """Lower consolidate.sh's cursor by the lines deleted BELOW it. Passing the line
    NUMBERS rather than a bare count is what stops a prune that reaches past the cursor
    from over-subtracting and re-ingesting real events as duplicates."""
    moved = mike_json.cursor_shift(os.path.join(offsets_dir, base), removed_idx)
    if moved:
        print(f"    offset {base}: {moved[0]} → {moved[1]} ({len(removed_idx)} line(s) removed)")


total_removed = 0
for path in sorted(glob.glob(os.path.join(inbox_dir, "*.jsonl"))):
    removed_idx = []                       # 1-based line numbers in the PRE-prune file
    kept = []
    with open(path, encoding="utf-8") as fh:
        for idx, line in enumerate(fh, 1):
            s = line.strip()
            if not s:
                kept.append(line)          # keep blank lines untouched
                continue
            try:
                ev = json.loads(s)
            except Exception:
                kept.append(line)          # never drop an unparseable line
                continue
            if ev.get("event_type") == "heartbeat":
                ts = ev.get("ts", "")
                if ts and ts < cutoff_iso:  # only drop OLD heartbeats
                    removed_idx.append(idx)
                    continue
            kept.append(line)
    if removed_idx:
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as out:
            out.writelines(kept)
        os.replace(tmp, path)              # atomic
        total_removed += len(removed_idx)
        print(f"  {os.path.basename(path)}: pruned {len(removed_idx)} stale heartbeat(s)")
        shift_offset(os.path.basename(path), removed_idx)
print(f"HEARTBEAT-PRUNE: removed {total_removed} stale heartbeat(s) total")
PYEOF

# ── Phase 1b2: archive ALL old bus events (not just heartbeats) ───────────────
# Phase 1b only DROPS stale heartbeats. Everything else (finding/question/answer/decision/
# error/status/verification) accumulates forever in bus/inbox/*.jsonl (measured 2026-07-27:
# Taylor 5781 events / 3MB even after heartbeat prune). Move every event older than
# EVENT_KEEP_DAYS to a compressed, by-month-of-origin archive bus/inbox/archive/<id>_<YYYY-MM>
# .jsonl.gz — gzip members concatenate, so `gzip -dc` reads the whole history back. The hot
# file keeps only the recent window. Same offset rule as Phase 1b: this shrinks the hot file, so
# state/offsets/<file> must come down by the archived count too, else consolidate.sh stops ingesting
# that agent forever (incident 2026-07-28). Loss-safe: per file we assert (kept_events + archived ==
# original_events) and re-read the gz to confirm it decompresses BEFORE atomically replacing
# the hot file; on any mismatch/error that file is left untouched. Guarded so a failure can't
# abort the nightly commit.
EVENT_KEEP_DAYS="${KB_EVENT_KEEP_DAYS:-30}"
EVENT_CUTOFF=$(python3 -c "import datetime; print((datetime.datetime.utcnow()-datetime.timedelta(days=$EVENT_KEEP_DAYS)).strftime('%Y-%m-%dT%H:%M:%SZ'))")
log "Archiving bus events older than $EVENT_CUTOFF (keep_days=$EVENT_KEEP_DAYS) → bus/inbox/archive/*.jsonl.gz..."
python3 - "$EVENT_CUTOFF" "$ROOT/bus/inbox" "$ROOT/state/offsets" "$ROOT/bin" <<'PYEOF' 2>&1 | tee -a "$LOG" || log "event-archive: python error (non-fatal, bus untouched)"
import sys, json, os, glob, gzip
cutoff_iso = sys.argv[1]          # ISO-8601 Zulu; ts is same format → lexicographic compare valid
inbox_dir = sys.argv[2]
offsets_dir = sys.argv[3]
sys.path.insert(0, sys.argv[4])
import mike_json                  # single owner of the cursor format (see Phase 1b)
arch_dir = os.path.join(inbox_dir, "archive")


def shift_offset(base, removed_idx):
    """Keep consolidate.sh's cursor in step with the shrunken file (see Phase 1b). Same
    at-or-below-the-cursor rule: archiving lines the cursor never reached must not lower it."""
    moved = mike_json.cursor_shift(os.path.join(offsets_dir, base), removed_idx)
    if moved:
        print(f"    offset {base}: {moved[0]} → {moved[1]} ({len(removed_idx)} line(s) removed)")

def is_event(line):
    s = line.strip()
    if not s:
        return False
    try:
        json.loads(s); return True
    except Exception:
        return False

total_archived = 0
for path in sorted(glob.glob(os.path.join(inbox_dir, "*.jsonl"))):
    base = os.path.basename(path)[:-6]        # strip ".jsonl"
    kept, buckets = [], {}                     # buckets: 'YYYY-MM' -> [raw lines]
    orig_events = 0
    archived_idx = []                          # 1-based line numbers in the PRE-archive file
    with open(path, encoding="utf-8") as fh:
        for idx, line in enumerate(fh, 1):
            if not is_event(line):
                kept.append(line); continue    # blank/unparseable → keep untouched
            orig_events += 1
            ev = json.loads(line)
            ts = ev.get("ts", "")
            if ts and ts < cutoff_iso:
                buckets.setdefault(ts[:7], []).append(line if line.endswith("\n") else line + "\n")
                archived_idx.append(idx)
            else:
                kept.append(line)
    if not buckets:
        continue
    n_arch = sum(len(v) for v in buckets.values())
    kept_events = sum(1 for l in kept if is_event(l))
    if kept_events + n_arch != orig_events:    # conservation guard — never lose
        print(f"  {base}: SKIP conservation FAIL (orig={orig_events} kept={kept_events} arch={n_arch})")
        continue
    os.makedirs(arch_dir, exist_ok=True)
    ok = True
    for ym, lines in sorted(buckets.items()):
        apath = os.path.join(arch_dir, f"{base}_{ym}.jsonl.gz")
        try:
            with gzip.open(apath, "at", encoding="utf-8") as gz:   # append as a new gzip member
                gz.writelines(lines)
            with gzip.open(apath, "rt", encoding="utf-8") as gz:   # verify it decompresses
                sum(1 for _ in gz)
        except Exception as e:
            print(f"  {base}: archive WRITE/VERIFY error on {ym} ({e}) — hot file left intact")
            ok = False; break
    if not ok:
        continue
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as out:
        out.writelines(kept)
    os.replace(tmp, path)                       # atomic hot-file swap
    total_archived += n_arch
    print(f"  {base}: archived {n_arch} event(s) across {len(buckets)} month(s), {kept_events} kept hot")
    shift_offset(os.path.basename(path), archived_idx)
print(f"EVENT-ARCHIVE: moved {total_archived} old event(s) total")
PYEOF

fi           # end SELFCHECK_OK guard (Phase 1b + 1b2)

exec 8>&-    # release consolidator lock — no phase below touches events_buffer.md or bus/inbox
fi           # end BUFFER_LOCK guard (Phase 1a + 1 + 1b + 1b2)

# ── Phase 1b3: archive old terminal job records ───────────────────────────────
# The dispatch job board (bus/jobs/<job_id>.json) accretes one record per dispatch (1178 as
# of 2026-07-27). Once a job is long finished the record is dead weight that slows every
# job-list/job-reap scan. Move records that are TERMINAL (done/failed/timeout — NOT running/
# orphaned/usage_limited, which may still need a reap or a pending-resume) AND older than
# JOB_KEEP_DAYS into bus/jobs/archive/ (plain .json, greppable/trace-able). jobs.sh list/reap
# glob bus/jobs/*.json non-recursively so the archive/ subdir is invisible to them — active
# jobs are unaffected (verified: mike_json cmd_job_list/reap use "*.json", not os.walk). Age
# uses ended_at (epoch) falling back to started_at. Move = os.rename (atomic, no content
# change; nothing deleted). 0 records qualify today (board starts ~2026-06-27) — this is the
# mechanism for when they age. Guarded non-fatal.
JOB_KEEP_DAYS="${KB_JOB_KEEP_DAYS:-14}"
log "Archiving terminal job records older than ${JOB_KEEP_DAYS}d → bus/jobs/archive/..."
python3 - "$JOB_KEEP_DAYS" "$ROOT/bus/jobs" "$ROOT/bin/mike_json.py" <<'PYEOF' 2>&1 | tee -a "$LOG" || log "job-archive: python error (non-fatal, board untouched)"
import sys, os, json, glob, datetime, subprocess
keep_days = int(sys.argv[1]); jobs_dir = sys.argv[2]
cutoff = datetime.datetime.utcnow().timestamp() - keep_days * 86400
arch_dir = os.path.join(jobs_dir, "archive")
# ONE fleet-wide definition (mike_json.py TERMINAL_STATUSES) instead of a hardcoded copy.
# The copy that used to live here said {done,failed,timeout}, so the 26 'orphaned' records
# the fleet's own reaper writes were never archived. Fallback keeps this non-fatal.
try:
    TERMINAL = set(subprocess.run([sys.executable, sys.argv[3], "terminal-statuses"],
                                  capture_output=True, text=True, check=True).stdout.split())
except Exception:
    TERMINAL = {"done", "failed", "timeout", "orphaned", "cancelled", "aborted", "superseded"}
moved = 0
for fp in glob.glob(os.path.join(jobs_dir, "*.json")):   # non-recursive; archive/ not matched
    try:
        j = json.load(open(fp, encoding="utf-8"))
    except Exception:
        continue                                          # unparseable → leave in place
    if j.get("status") not in TERMINAL:
        continue
    ts = j.get("ended_at") or j.get("started_at") or ""
    try:
        age_ok = float(ts) < cutoff
    except (TypeError, ValueError):
        continue                                          # no usable timestamp → keep (safe)
    if not age_ok:
        continue
    os.makedirs(arch_dir, exist_ok=True)
    dest = os.path.join(arch_dir, os.path.basename(fp))
    os.replace(fp, dest)                                  # atomic move, same filesystem
    moved += 1
print(f"JOB-ARCHIVE: moved {moved} terminal job record(s) older than {keep_days}d")
PYEOF

# ── Phase 1c: archive closed/old working-memory entries ───────────────────────
# Working memories (kb/memory/<id>.md) are reloaded on EVERY session/dispatch of that
# agent. Left alone they grow into full time-ordered job diaries (measured 2026-07-27:
# Wags 22KB/26 entries, Taylor 24KB) — 95% closed jobs already consolidated to bus/
# INCIDENTS/commits. Move settled episodic entries out to kb/memory/archive/<id>_history.md
# (append-only, NOT auto-loaded); nothing deleted. CONSERVATIVE mode (--require-done): an
# entry is archived ONLY if it is older than MEM_ARCHIVE_DAYS, is NOT among the last
# MEM_ARCHIVE_KEEP, carries a done marker (XONG/DONE/…), AND does NOT match the still-open /
# durable-rule regex baked into archive_memory.py. So only provably-closed old job-logs move;
# open work + standing rules stay hot. This also rescues entries from remember.sh's silent
# 40-bullet cap (which DROPS overflow) by relocating them before the cap is reached. Guarded
# so a failure can't abort the nightly commit/backup.
# 14 ngày là quá rộng cho agent chạy nhiều: Taylor ghi ~6 entry/ngày ⇒ cửa sổ 14 ngày = ~84
# entry, vượt xa cap của remember.sh, nên thực tế phần cũ bị cap XOÁ trước khi cron kịp
# archive (đo 2026-08-10: Taylor đứng đúng 40/40, mất dòng cũ mỗi lần ghi). Cap giờ đã archive
# thay vì xoá, nhưng cửa sổ vẫn nên khớp nhịp làm việc thật: 5 ngày.
MEM_ARCHIVE_DAYS="${KB_MEM_ARCHIVE_DAYS:-5}"
MEM_ARCHIVE_KEEP="${KB_MEM_ARCHIVE_KEEP:-6}"
log "Archiving closed working-memory entries (>${MEM_ARCHIVE_DAYS}d, done-marked, keep last ${MEM_ARCHIVE_KEEP})..."
for f in "$ROOT/kb/memory/"*.md; do
    [ -f "$f" ] || continue
    python3 "$ROOT/bin/archive_memory.py" "$f" \
        --keep "$MEM_ARCHIVE_KEEP" --days "$MEM_ARCHIVE_DAYS" --require-done --apply \
        2>&1 | tee -a "$LOG" || log "mem-archive: error on $(basename "$f") (non-fatal, file untouched)"
done

# ── Phase 2: alert on oversized working memories ──────────────────────────────
log "Checking agent working memories..."
OVERSIZE=""
for f in "$ROOT/kb/memory/"*.md; do
    [ -f "$f" ] || continue
    name=$(basename "$f" .md)
    kb=$(du -k "$f" | cut -f1)
    if [ "$kb" -gt "$MEM_WARN_KB" ]; then
        log "WARNING: $name.md is ${kb}KB > ${MEM_WARN_KB}KB threshold"
        OVERSIZE="$OVERSIZE $name(${kb}KB)"
    fi
done

# ── Phase 2b: nag on stale kb/*.proposed files (coding_guidelines.md §13, 2026-07-30) ─────────
# Reminder only, NOT a gate — a `.proposed` file is inert (no script reads it, consolidate.sh
# never sweeps it into the real file), so a forgotten one costs nothing except staying unapplied.
# mtime of the file itself is the "since when" marker; no separate state file needed.
STALE_PROPOSED=""
while IFS= read -r -d '' f; do
    age_h=$(( ( $(date -u +%s) - $(stat -c %Y "$f") ) / 3600 ))
    if [ "$age_h" -gt 24 ]; then
        STALE_PROPOSED="$STALE_PROPOSED ${f#$ROOT/}(${age_h}h)"
    fi
done < <(find "$ROOT/kb" -name "*.proposed" -print0 2>/dev/null)
if [ -n "$STALE_PROPOSED" ]; then
    log "STALE .proposed files (>24h, chưa áp dụng):$STALE_PROPOSED"
    "$ROOT/bin/notify.sh" "ℹ️ [kb_nightly] File .proposed chờ Mike duyệt >24h, chưa áp dụng:$STALE_PROPOSED — diff + mv nếu OK, hoặc xoá nếu không cần nữa." >/dev/null 2>&1 || true
fi

# ── Phase 3: commit if changed ────────────────────────────────────────────────
CHANGED=$(git -C "$ROOT" status --porcelain kb/ | wc -l)
if [ "$CHANGED" -gt 0 ]; then
    git -C "$ROOT" add kb/
    # `-- kb/` on commit too, for consistency with consolidate.sh's same fix (2026-07-28):
    # `add kb/` only controls what's staged HERE — commit with no pathspec commits the whole
    # index, so a file staged (or partially staged) by another in-flight session at the wrong
    # moment would still ride along. Lower-risk here (02:00 ICT, not hourly/post-dispatch),
    # but kept consistent so this isn't miscited as the safe pattern to copy elsewhere.
    # `|| true` + an unconditional "Git committed." (arch-review round 4, 2026-08-12): the same
    # false-success shape already killed in consolidate.sh / fleet_backup.sh / Phase 4.6 was
    # still alive HERE. Reachable for real, not theoretical: `add kb/` stages
    # kb/coding_guidelines.md, which is a SHARED_TOOLING_PATH (mike_json.py:1122), so ANY live
    # Wags job makes the commit-collision gate BLOCK at tier-2 while the log said "committed".
    # Nothing downstream is deleted on the refused branch (no stamp/state assumes the commit
    # happened) — kb/ simply stays dirty and staged for a hand commit.
    if MIKE_KB_SIZE_GATE=warn git -C "$ROOT" commit -m "kb: nightly cleanup $(date -u +%Y-%m-%d) — archive+trim" \
            --author="Mike <mike@fleet>" -- kb/ >> "$LOG" 2>&1; then
        log "Git committed."
    else
        log "Git commit BỊ TỪ CHỐI (commit-collision gate?) — kb/ còn dirty, KHÔNG có commit nào xảy ra. CẦN COMMIT TAY. Chi tiết: $LOG"
        "$ROOT/bin/notify.sh" "⚠️ [kb_nightly] Phase 3: git commit kb/ BỊ TỪ CHỐI (commit-collision gate?) — dọn dẹp KB đã ghi lên đĩa nhưng CHƯA COMMIT, kb/ còn dirty. CẦN COMMIT TAY, xem $LOG" >/dev/null 2>&1 || true
    fi
else
    log "No KB changes to commit."
fi

# Backup (fix 2026-08-01, cron_health_check.py audit: đã trỏ sai đường dẫn "$ROOT/bin/backup.sh"
# — file đó CHƯA TỪNG tồn tại kể từ khi dòng này được thêm 2026-06-30 (commit 044c63ca9), silent
# "No such file or directory" mỗi đêm suốt hơn 1 tháng vì có `|| true`. Đích đúng là script backup
# top-level WorkingClaude (nhận message argument), không phải mike/bin/.
#
# 2026-08-12: cái `|| true` cũ nuốt luôn exit THẬT của backup.sh, nên hết đĩa / git push bị từ
# chối / credential hỏng đều chìm vào log trong khi Phase 4 vẫn bắn "🌙 KB nightly done" ra
# Discord + topic architecture. Cùng họ false-success với chuỗi commit-collision-gate.
# QUYẾT ĐỊNH: backup fail KHÔNG chặn dòng "done" — nén/archive KB và backup là hai việc độc
# lập, KB nén xong thật; chặn cả dòng done sẽ nuốt luôn cảnh báo OVERSIZE/PRUNE_WARN và biến
# "im lặng" thành không phân biệt được với cron chết. Nó đi kèm dòng done như một cảnh báo
# NÓI RÕ backup hỏng, để người đọc không tưởng cả đêm ổn.
BACKUP_WARN=""
if _bk_out="$("$ROOT/../../backup.sh" "kb_nightly $(date -u +%Y-%m-%d)" 2>&1)"; then
    printf '%s\n' "$_bk_out" >> "$LOG"
else
    _bk_rc=$?
    printf '%s\n' "$_bk_out" >> "$LOG"
    printf '%s\n' "$_bk_out" >&2
    BACKUP_WARN="BACKUP THẤT BẠI (exit $_bk_rc) — KB đã nén xong nhưng KHÔNG có backup đêm nay, xem $LOG"
    log "Backup THẤT BẠI (exit $_bk_rc) — xem $LOG"
fi

# ── Phase 4: notify ──────────────────────────────────────────────────────────
MSG="🌙 KB nightly done ($(date -u +%Y-%m-%d))"
[ -n "${OVERSIZE:-}" ] && MSG="$MSG — ⚠️ oversized memories:$OVERSIZE"
[ -n "${PRUNE_WARN:-}" ] && MSG="$MSG — ⚠️ $PRUNE_WARN"
# Backup đi TRƯỚC, trên DÒNG RIÊNG (option A, bus question
# Mike/retro-2026-09-08-backup-silent-failure-recurring-3rd): cả 3 lần backup hỏng trong 5
# tuần, cảnh báo nằm ở CUỐI một dòng digest chung sau OVERSIZE/PRUNE_WARN — chìm nghỉm, cả 3
# lần đều do người đọc chủ động soi mới thấy, không lần nào do dòng này báo.
[ -n "${BACKUP_WARN:-}" ] && MSG="🚨 $BACKUP_WARN
$MSG"
"$ROOT/bin/notify.sh" "$MSG" 2>/dev/null || true
# Topic CỐ ĐỊNH (Architecture) — trước 2026-07-22 đọc con trỏ global
# state/ccdb_thread_id = "topic Mike mở phiên gần nhất", nên tin bảo trì KB đêm nào cũng
# rơi vào topic user vừa đọc, bất kể topic đó về việc gì.
_tid="architecture"
"$ROOT/bin/notify_thread.sh" "$MSG" "$_tid" 2>/dev/null || true

# ── Phase 4.5: weekly ops-vs-research spend trend (cost-opt #5, 2026-07-17) ──
# Deterministic, no LLM needed — just appends one row/week to state/spend_history.csv
# so the 4 optimizations made 2026-07-17 (context tiering, risk-tiered arch-review,
# batched research dispatch, model-config smoke-test) can be checked against real
# trend data instead of relying on a one-off manual count staying accurate forever.
python3 "$ROOT/bin/spend_report.py" --days 7 --csv-append "$ROOT/state/spend_history.csv" >> "$LOG" 2>&1 || true

# ── Phase 4.6: SAME-DAY context-bloat check (2026-07-30, user directive) ──────────────────────
# Root cause fixed: the hard-threshold check (context_pack.md 20KB / MIKE.md 40KB) only ran
# inside the Friday block below, so a breach on any other day sat unaddressed up to 6 days.
# Runs EVERY night now. SIMPLIFIED after arch-review NEEDS_CHANGES on the first draft: that
# version auto-dispatched a headless Mike EVERY breached non-Friday night with no post-condition
# check / rc=5(usage-limit) handling / cooldown — and the breach that same night was STRUCTURAL
# (context_pack.md ~38KB vs 20KB even after a careful trim pass, because canonical.md/
# projects/INDEX.md are evergreen must-know content, not compressible narrative) => would have
# treadmilled a real Mike session every non-Friday night indefinitely. This version only
# DETECTS + ESCALATES same-day (Telegram + Architecture topic + 1 bus `question`), debounced to
# one alert per open episode (stamp file, cleared once the breach shape changes or resolves) —
# a human/Mike-in-a-live-session does the actual edit, keeping a reviewer in the loop for the
# single most-injected file in the fleet (this exact file class already produced 2 real fact
# errors in past trims — see kb/INCIDENTS.md).
# POSTSCRIPT (same day, 2026-07-30): user accepted the 20KB context_pack.md target could not be
# hit without cutting real facts (canonical.md/projects/INDEX.md are evergreen, not prose to
# trim) -> threshold RAISED to 45KB below (MIKE.md stays 40KB, unchanged). Deep OKF-restructure
# of canonical.md is a separate follow-up, not required to land this mechanism.
# 2026-10-08 (user duyệt, job Wags_20261008_133659/_143309): context_pack 78KB → trim
# chỉ-di-chuyển current_ops/canonical sang kb/projects/ + bỏ projects/INDEX.md khỏi pack ⇒ 42KB.
# Ngưỡng GIỮ 45KB (không hạ): sàn thật sau trim chỉ-di-chuyển là ~42KB, ngưỡng 40KB sẽ mở
# episode CP:OVER vĩnh viễn ngay hôm đầu (mọi đêm báo/auto-nén vô ích) và che tái phình;
# 45KB chừa ~3KB đệm nên tái phình thật mới báo. Chặn phía commit nằm ở pre-commit
# bin/kb_hot_size_gate.py (current_ops+canonical >30000 byte và tăng so với HEAD).
# Phase này KHÔNG chỉ cảnh báo: khi vượt ngưỡng nó tự chạy nén Opus (_ctxbloat_try, ~dòng 930)
# TỐI ĐA 1 lần/episode + commit tự động nếu qua ctxbloat_fact_check.py, rồi mới escalate;
# không bao giờ làm fail cron.
_ctx_kb_or_missing() {  # "MISSING" beats silently reporting 0KB as healthy when the file is gone
    # -s (not -f): publish_context.sh:46 truncates-in-place (no tmp+rename), so a kill mid-write
    # leaves an EMPTY or TRUNCATED file, not a missing one — -f alone would silently treat that
    # as "0KB, healthy" (arch-review catch, 2026-07-30).
    [ -s "$1" ] || { echo "MISSING"; return; }
    echo $(( $(wc -c < "$1") / 1024 ))
}
_CP_KB=$(_ctx_kb_or_missing "$ROOT/kb/context_pack.md")
_MIKE_KB=$(_ctx_kb_or_missing "$ROOT/MIKE.md")
_CG_KB=$(_ctx_kb_or_missing "$ROOT/kb/coding_guidelines.md")
SAME_DAY_BREACH=""       # human-readable, WITH numbers — for the alert text/payload only
_BREACH_KEY=""           # stable membership key, NO numbers — debounce compares THIS
if [ "$_CP_KB" = "MISSING" ]; then
    SAME_DAY_BREACH="${SAME_DAY_BREACH}kb/context_pack.md MẤT/rỗng (publish_context.sh có thể đã chết); "
    _BREACH_KEY="${_BREACH_KEY}CP:MISSING|"
elif [ "$_CP_KB" -gt 45 ]; then
    SAME_DAY_BREACH="${SAME_DAY_BREACH}kb/context_pack.md=${_CP_KB}KB(ngưỡng 45KB); "
    _BREACH_KEY="${_BREACH_KEY}CP:OVER|"
fi
if [ "$_MIKE_KB" = "MISSING" ]; then
    SAME_DAY_BREACH="${SAME_DAY_BREACH}MIKE.md MẤT/rỗng; "
    _BREACH_KEY="${_BREACH_KEY}MIKE:MISSING|"
elif [ "$_MIKE_KB" -gt 40 ]; then
    SAME_DAY_BREACH="${SAME_DAY_BREACH}MIKE.md=${_MIKE_KB}KB(ngưỡng 40KB); "
    _BREACH_KEY="${_BREACH_KEY}MIKE:OVER|"
fi
# coding_guidelines.md — thêm 2026-08-01 (user mandate, gap tìm thấy: file này ĐÃ 32KB, tăng đều
# 6KB→26KB→32KB trong 4 tuần (~1KB/bài học mới), KHÔNG có ngưỡng cứng nào từ trước — chỉ 2 file
# context_pack.md/MIKE.md được canh, file này lọt lưới dù cũng inject vào 4/8 agent mỗi dispatch.
if [ "$_CG_KB" = "MISSING" ]; then
    SAME_DAY_BREACH="${SAME_DAY_BREACH}kb/coding_guidelines.md MẤT/rỗng; "
    _BREACH_KEY="${_BREACH_KEY}CG:MISSING|"
elif [ "$_CG_KB" -gt 40 ]; then
    SAME_DAY_BREACH="${SAME_DAY_BREACH}kb/coding_guidelines.md=${_CG_KB}KB(ngưỡng 40KB); "
    _BREACH_KEY="${_BREACH_KEY}CG:OVER|"
fi
# _ext.md size — WARNING-only, KHÔNG chặn gì (arch-review coord-2026-08-19, long_term_ops
# fail, vòng 2: chỉ ghi `log` là im lặng thật — không script nào đọc logs/kb_nightly.log để
# tìm WARNING, "audit_ops_health" không tồn tại trong repo). OKF split là xử lý MẶC ĐỊNH của
# Phase 4.6 khi core vượt ngưỡng (mandate 2026-08-19), nhưng KHÔNG file _ext.md nào được giám
# sát kích thước — coding_guidelines_ext.md đã 25KB. Ngưỡng 35KB dùng cùng tỉ lệ ngưỡng core
# 40KB (không phải hard gate). Chủ sở hữu + hành động: Wags, xem kb/ops_runbook.md §Phân
# domain tự sửa lỗi — rà soát/nén tay, không auto-fix (khác core, không có dispatch OKF split
# cho ext quá khổ vì chưa rõ tách tiếp về đâu).
for _ext_f in "$ROOT"/*_ext.md "$ROOT"/kb/*_ext.md; do
    [ -f "$_ext_f" ] || continue
    _ext_kb=$(( $(wc -c < "$_ext_f") / 1024 ))
    if [ "$_ext_kb" -gt 35 ]; then
        log "WARNING (không chặn): $(basename "$_ext_f") = ${_ext_kb}KB > 35KB — _ext.md không có trần cứng, có thể phình không giới hạn qua các đợt OKF split. Cân nhắc rà soát/nén tay."
        "$ROOT/bin/notify.sh" "⚠️ [kb_nightly] $(basename "$_ext_f") = ${_ext_kb}KB > 35KB — _ext.md không có trần cứng (không tự chặn, không tự nén). Chủ: Wags — cần rà soát/nén tay. Xem logs/kb_nightly.log." >/dev/null 2>&1 || true
    fi
done
mkdir -p "$ROOT/state"
_CTXBLOAT_STAMP="$ROOT/state/ctxbloat_episode.txt"
_CTXBLOAT_AUTOFIX_STAMP="$ROOT/state/ctxbloat_autofix_attempted.txt"

# ── Auto-fix (2026-08-02, user directive — "làm luôn tự động khi vượt ngưỡng để giữ kỷ luật,
# không hỏi lại"): a same-day breach now gets ONE automatic compression attempt per episode
# before falling back to the question-escalation this phase always had. Bounded to exactly 1
# attempt per _BREACH_KEY (tracked in $_CTXBLOAT_AUTOFIX_STAMP, separate from $_CTXBLOAT_STAMP)
# so this can NEVER become the treadmill the first draft of this mechanism was reverted for
# (see POSTSCRIPT above / arch-review 2026-07-30): a structurally-incompressible file (e.g.
# context_pack.md, whose 45KB threshold was itself raised because canonical.md/projects/
# INDEX.md content can't shrink without cutting facts) fails its one attempt and then sits in
# human escalation exactly like before — it does not get re-dispatched every night.
#
# Safety gate is MECHANICAL, not the dispatched agent's self-report (coding_guidelines.md's own
# "Enforcement policy" + §19 verify-before-done): bin/ctxbloat_fact_check.py diffs every
# date/%/KB-VND/commit-sha/job-id token and every filename mention between the original file and
# the agent's `.proposed` output — ANY dropped fact rejects the compression outright, matching
# the existing kb/<file>.proposed convention (coding_guidelines.md §13) so a bad attempt never
# touches the live file. Only "OVER" files are auto-fix candidates — "MISSING" means the file
# itself vanished (publish_context.sh dead, or worse), a different failure that needs human eyes
# immediately, not a compression job.
# OKF-SPLIT (2026-08-19, user mandate "vượt ngưỡng thì mặc định tách, không hỏi lại"): prose
# compression alone could never fix a file whose remaining bytes ARE facts/structure — MIKE.md
# and coding_guidelines.md each hit that wall and each needed a HAND split into `<file>_ext.md`
# (2026-08-14, 2026-08-19) while this function kept re-escalating to a human every episode. The
# agent may now also emit `<file>_ext.md.proposed`; the mechanical gate then fact-checks
# core+ext CONCATENATED against old core+ext, so moving a section out is fact-preserving by
# construction while deleting one still gets rejected. Size gate stays on the CORE file only —
# the core is what auto-loads every session; the ext file is read on demand.
_ctxbloat_autofix_one() {
    local file="$1" limit_kb="$2" label="$3" old_kb="$4"
    local proposed="${file}.proposed"
    local ext="${file%.md}_ext.md"
    local ext_proposed="${ext}.proposed"
    # Cố ý dọn TRƯỚC dispatch, không dời xuống sau (arch-review coord-2026-08-19 lưu ý
    # phụ): nếu để leftover từ lần chạy trước (vd process bị kill giữa 2 mv bên dưới),
    # check `[ ! -s "$proposed" ]` sau dispatch sẽ không phân biệt được "dispatch mới vừa
    # ghi xong" với "rác cũ chưa dọn" — áp nhầm nội dung đã lỗi thời. Cái giá là lãng phí
    # tối đa 1 lần dispatch Opus khi trường hợp đó xảy ra (dispatch mới sẽ tính lại đúng
    # nội dung, qua lại đúng fact-check + size gate) — không phải mất dữ liệu.
    rm -f "$proposed" "$ext_proposed"
    log "AUTO-FIX: dispatching compression for $label (${old_kb}KB > ${limit_kb}KB)..."
    DISPATCH_FROM=user "$ROOT/bin/dispatch.sh" Mike \
"KB context-bloat auto-fix (tự động, kb_nightly.sh Phase 4.6, $(date -u +%Y-%m-%dT%H:%M:%SZ)).
File \`$file\` (label: $label) đang ${old_kb}KB, vượt ngưỡng cứng ${limit_kb}KB.
Nhiệm vụ DUY NHẤT: đọc TOÀN BỘ file, viết bản NÉN ra \`$proposed\` (file anh em cùng thư mục —
quy ước kb/coding_guidelines.md §13, KHÔNG được sửa \`$file\` gốc, KHÔNG git commit gì cả).
BẮT BUỘC tuân thủ, không có ngoại lệ: CHỈ được cắt câu văn/từ đệm THỪA (giải thích lặp lại,
diễn giải dài dòng cho cùng 1 ý). TUYỆT ĐỐI KHÔNG xoá hoặc đổi bất kỳ: số liệu (%, KB, VND, pp),
ngày tháng (YYYY-MM-DD), tên file/script/path, câu phát biểu rule/threshold, tên sự cố/incident
ID. Nếu không chắc 1 câu là narrative hay fact — GIỮ NGUYÊN câu đó, đừng đoán.
Mục tiêu: xuống dưới ${limit_kb}KB có biên độ an toàn (~2KB). Khi ghi xong \`$proposed\`, DỪNG —
không làm gì thêm. kb_nightly.sh sẽ tự kiểm bằng công cụ cơ học (ctxbloat_fact_check.py, diff
từng fact token giữa bản gốc và \`$proposed\`) rồi mới quyết định có áp dụng hay không; agent
không tự quyết định việc này.

CÁCH 2 — OKF SPLIT (dùng khi nén văn xuôi KHÔNG thể xuống dưới ${limit_kb}KB mà không mất fact;
mandate user 2026-08-19: mặc định tách, KHÔNG cần hỏi lại): ngoài \`$proposed\`, ghi thêm
\`$ext_proposed\`. Chuyển NGUYÊN VĂN (không nén, không sửa nghĩa) các mục DÙNG-THEO-TÌNH-HUỐNG
— lịch sử quyết định/rationale dài, quy trình hiếm dùng, quy tắc onboarding — sang
\`$ext_proposed\`; trong \`$proposed\` mỗi mục đó để lại 1 con trỏ 1-3 dòng, và thêm bảng
\"Mục đã tách sang \`$(basename "$ext")\` — đọc khi cần, KHÔNG auto-load\" ở đầu file.
⚠️ Con trỏ TUYỆT ĐỐI không được dùng \`@\`-import — \`@\` là đệ quy, nạp lại y nguyên, xoá sạch
tác dụng tách. Nếu \`$ext\` đã tồn tại, \`$ext_proposed\` phải chứa TOÀN BỘ nội dung cũ của nó
CỘNG phần mới (gate cơ học so core+ext cũ với core+ext mới; thiếu = REJECT).
Tiền lệ: kb/coding_guidelines_ext.md (2026-08-14), MIKE_ext.md (2026-08-19)." \
        --model opus --effort medium --timeout 900 >> "$LOG" 2>&1 || true

    if [ ! -s "$proposed" ]; then
        log "AUTO-FIX FAILED: $label — dispatch không tạo được $proposed (rỗng/thiếu)."
        return 1
    fi
    # Fact-check compares core+ext on BOTH sides so an OKF split is a no-op to the gate and a
    # deletion is not. No ext on either side => byte-identical to the old single-file compare.
    local _old_all _new_all
    _old_all="$(mktemp)"; _new_all="$(mktemp)"
    cat "$file" > "$_old_all"
    if [ -s "$ext" ]; then cat "$ext" >> "$_old_all"; fi
    cat "$proposed" > "$_new_all"
    if [ -s "$ext_proposed" ]; then
        cat "$ext_proposed" >> "$_new_all"
    elif [ -s "$ext" ]; then
        cat "$ext" >> "$_new_all"
    fi
    if ! python3 "$ROOT/bin/ctxbloat_fact_check.py" "$_old_all" "$_new_all" >> "$LOG" 2>&1; then
        log "AUTO-FIX REJECTED: $label — ctxbloat_fact_check.py phát hiện mất fact (so core+ext cũ vs mới), KHÔNG áp dụng. Chi tiết: $LOG"
        rm -f "$proposed" "$ext_proposed" "$_old_all" "$_new_all"
        return 1
    fi
    rm -f "$_old_all" "$_new_all"
    # Cơ học, không chỉ nhắc trong prompt (arch-review coord-2026-08-19, fail_silent):
    # ctxbloat_fact_check.py PASS một bản core dùng `@X_ext.md` thay vì con trỏ văn xuôi —
    # `@` là đệ quy nạp lại nguyên văn, context auto-load không giảm byte nào, nhưng core đã
    # xuống dưới ngưỡng nên Phase 4.6 sẽ không bao giờ báo động lại. Chặn TRƯỚC khi áp dụng.
    # Chỉ khớp @-pointer TRỎ ĐÚNG VÀO ext của LẦN SPLIT NÀY (không phải `^@` bất kỳ) — MIKE.md
    # tự nó có 1 dòng `@context_pack.md` HỢP LỆ ở đầu file mà bản nén PHẢI giữ nguyên; chặn mù
    # theo `^@` sẽ REJECT vĩnh viễn mọi lần nén MIKE.md, đúng lỗi đang muốn tránh (fail_silent
    # kiểu khác: gate quá tay khiến auto-fix không bao giờ chạy được, tự thấy khi viết case9).
    # KHÔNG điều kiện hoá theo `[ -s "$ext_proposed" ]` (bug arch-review vòng 2, tái lập thật
    # 2026-08-19): điều đó tắt hẳn gate cho một bản NÉN THUẦN (không ghi ext_proposed) khi
    # `$ext` ĐÃ tồn tại từ lần split trước — đúng trạng thái hiện tại của CẢ HAI file đang
    # giám sát (MIKE_ext.md, kb/coding_guidelines_ext.md), nên mọi đợt breach kế tiếp đều lọt.
    # KHÔNG neo cứng đầu dòng (arch-review vòng 4, tái lập độc lập bằng driver riêng — 6/11
    # hình dạng @-import THẬT lọt qua neo `^[[:space:]]*@`: bullet `- @x`, blockquote `> @x`,
    # ô bảng `| Mục | @x |`, heading `## ... @x`. Cả 2 file giám sát ĐÃ có tên ext trong
    # heading (MIKE.md:10, kb/coding_guidelines.md:25) và ô bảng — nếu agent nén lỡ đổi
    # backtick thành @ ngay TRÊN dòng có sẵn đó, neo đầu dòng không bắt được). Loại trừ đúng
    # ca giả (arch-review vòng 3 — văn xuôi TRÍCH DẪN trong backtick, kb/coding_guidelines.md
    # :46) bằng cách chặn @ chỉ khi KHÔNG có backtick ngay trước nó, thay vì chặn @ chỉ khi
    # Ở đẦU dòng — rộng hơn đúng chỗ cần rộng, hẹp hơn đúng chỗ cần hẹp. `[^\`]` PHẢI escape
    # backtick trong nháy kép, nếu không nó mở command substitution và regex không bao giờ
    # khớp = gate câm hoàn toàn (tự bắt lỗi này khi thử ở vòng 4).
    if grep -qE "(^|[^\`])@[^[:space:]]*$(basename "$ext")" "$proposed"; then
        log "AUTO-FIX REJECTED: $label — \$proposed dùng \`@\`-import trỏ tới $(basename "$ext") làm con trỏ (đệ quy, xoá sạch tác dụng tách), KHÔNG áp dụng."
        rm -f "$proposed" "$ext_proposed"
        return 1
    fi
    # Size gate on the CORE file only — that is the one auto-loaded every session.
    local new_kb=$(( $(wc -c < "$proposed") / 1024 ))
    if [ "$new_kb" -gt "$limit_kb" ]; then
        log "AUTO-FIX INSUFFICIENT: $label vẫn ${new_kb}KB > ${limit_kb}KB sau nén (fact-check PASS nhưng chưa đủ nhỏ) — có thể là nội dung cấu trúc (evergreen), không nén thêm được đêm nay."
        rm -f "$proposed" "$ext_proposed"
        return 1
    fi
    # EXT trước, CORE sau (arch-review coord-2026-08-19, race_idempotency fail): nếu process
    # bị kill giữa 2 lệnh mv, thứ tự cũ (core trước) để lại core đã trỏ pointer sang một
    # $ext chưa tồn tại — dangling reference. Đảo lại: kill giữa chừng nhiều nhất để lại nội
    # dung TRÙNG LẶP giữa $ext (đã cập nhật) và $file cũ (core chưa đổi, còn nguyên văn phần
    # đáng ra đã chuyển đi) — không có gì tham chiếu tới file thiếu, không hỏng.
    local _paths _split_note
    _paths=("$file"); _split_note=""
    if [ -s "$ext_proposed" ]; then
        mv "$ext_proposed" "$ext"
        _paths+=("$ext")
        _split_note=" + OKF split → $(basename "$ext")"
    fi
    mv "$proposed" "$file"
    # `|| true` + an unconditional "committed." line (arch-review round 2, 2026-08-12): the
    # pre-commit collision gate (bin/repo_commit_gate.sh) can REFUSE this commit, and swallowed
    # that way the log claimed a commit that never happened.
    # THREE exit states, not two (arch-review round 3, 2026-08-12): fixing the log line alone
    # left the CALLER blind — it saw return 0 either way and kept Discord-announcing "đã commit
    # — không cần người can thiệp" on the refused branch, i.e. the same false-success claim, on
    # the channel a human actually reads. 0 = compressed AND committed · 2 = compressed on disk
    # but NOT committed (needs a hand commit; the episode is NOT closed) · 1 = not compressed.
    # `-- "$file"` pathspec (arch-review round 4, 2026-08-12), same reason as Phase 3 above:
    # `git add "$file"` only controls what THIS function stages — a commit with no pathspec
    # commits the whole index, so anything another in-flight session left staged rides along
    # inside a commit whose message claims it is one auto-compressed file.
    if (cd "$ROOT" && git add "${_paths[@]}" && MIKE_KB_SIZE_GATE=warn git commit -q -m "kb: auto-compress $label ${old_kb}KB→${new_kb}KB${_split_note} (ctxbloat_autofix, mechanical fact-check PASS, kb_nightly.sh Phase 4.6)" -- "${_paths[@]}") >> "$LOG" 2>&1; then
        log "AUTO-FIX APPLIED: $label ${old_kb}KB → ${new_kb}KB${_split_note}, committed."
        return 0
    fi
    log "AUTO-FIX APPLIED NHƯNG CHƯA COMMIT: $label ${old_kb}KB → ${new_kb}KB${_split_note} — file ĐÃ đổi trên đĩa, git add/commit bị từ chối (commit-collision gate?) hoặc lỗi. Chi tiết: $LOG. Cần commit tay."
    return 2
}

if [ -n "$SAME_DAY_BREACH" ]; then
    log "SAME-DAY CONTEXT-BLOAT: $SAME_DAY_BREACH"
    _prev="$(cat "$_CTXBLOAT_STAMP" 2>/dev/null || true)"
    _attempted="$(cat "$_CTXBLOAT_AUTOFIX_STAMP" 2>/dev/null || true)"
    _is_new_episode=0
    if [ "$_prev" != "$_BREACH_KEY" ]; then
        # Debounce on WHICH FILE(S) breach, not the exact KB number — context_pack.md is
        # rewritten hourly by consolidate.sh and its size drifts a few KB within the same day,
        # so keying on the number would mint a "new" question every run and none would ever
        # resolve each other (ops_health_check.sh's stale-question matcher requires the
        # answer's topic to contain the question's topic verbatim) — arch-review catch.
        printf '%s' "$_BREACH_KEY" > "$_CTXBLOAT_STAMP"
        _is_new_episode=1
    fi
    # Only attempt auto-fix once per breach EPISODE (tracked separately from the alert stamp so
    # a restart mid-attempt can't silently skip it, but a second night of the SAME unresolved
    # episode never re-dispatches — that's the treadmill guard).
    if [ "$_attempted" != "$_BREACH_KEY" ]; then
        printf '%s' "$_BREACH_KEY" > "$_CTXBLOAT_AUTOFIX_STAMP"
        _ANY_FIXED=0
        _STILL_OVER=""
        _UNCOMMITTED=""
        # Route the function's THREE outcomes to three different accumulators. A file that was
        # compressed but not committed must NOT land in $_STILL_OVER (it is under the threshold
        # on disk — saying "vẫn vượt ngưỡng" would be a second false claim, and would escalate a
        # question about the wrong problem); it needs its own "commit tay" message instead.
        _ctxbloat_try() {   # file limit label kb → sets _ANY_FIXED / _UNCOMMITTED / _STILL_OVER
            local _rc=0
            # `|| _rc=$?`, not a bare call: this script runs under `set -e` (line 12), where a
            # bare command returning 2 would kill the whole nightly. The old form was exempt
            # only because it sat in an `if` condition.
            _ctxbloat_autofix_one "$1" "$2" "$3" "$4" || _rc=$?
            case "$_rc" in
                0) _ANY_FIXED=1 ;;
                2) _ANY_FIXED=1; _UNCOMMITTED="${_UNCOMMITTED}$3 " ;;
                *) _STILL_OVER="${_STILL_OVER}$3 " ;;
            esac
        }
        if [ "$_CP_KB" != "MISSING" ] && [ "$_CP_KB" -gt 45 ]; then
            _ctxbloat_try "$ROOT/kb/context_pack.md" 45 "kb/context_pack.md" "$_CP_KB"
        fi
        if [ "$_MIKE_KB" != "MISSING" ] && [ "$_MIKE_KB" -gt 40 ]; then
            _ctxbloat_try "$ROOT/MIKE.md" 40 "MIKE.md" "$_MIKE_KB"
        fi
        if [ "$_CG_KB" != "MISSING" ] && [ "$_CG_KB" -gt 40 ]; then
            _ctxbloat_try "$ROOT/kb/coding_guidelines.md" 40 "kb/coding_guidelines.md" "$_CG_KB"
        fi
        # Re-measure after the attempt(s) — a file fixed above no longer belongs in the alert.
        _REMAIN=""
        [[ "$SAME_DAY_BREACH" == *"context_pack.md MẤT"* ]] && _REMAIN="${_REMAIN}kb/context_pack.md MẤT/rỗng; "
        [[ "$SAME_DAY_BREACH" == *"MIKE.md MẤT"* ]] && _REMAIN="${_REMAIN}MIKE.md MẤT/rỗng; "
        [[ "$SAME_DAY_BREACH" == *"coding_guidelines.md MẤT"* ]] && _REMAIN="${_REMAIN}kb/coding_guidelines.md MẤT/rỗng; "
        for f in $_STILL_OVER; do _REMAIN="${_REMAIN}${f} vẫn vượt ngưỡng sau auto-fix; "; done
        # "Không cần người can thiệp" is only true when the change is BOTH under threshold AND
        # in the repo. Compressed-but-refused keeps the stamp: the episode is not closed while
        # the fix exists only in the working tree.
        _UNCOMMITTED_NOTE=""
        [ -n "$_UNCOMMITTED" ] && _UNCOMMITTED_NOTE=" ĐÃ NÉN TRÊN ĐĨA NHƯNG CHƯA COMMIT: ${_UNCOMMITTED}— git add/commit bị từ chối (commit-collision gate?), CẦN COMMIT TAY, xem $LOG."
        if [ -z "$_REMAIN" ] && [ -z "$_UNCOMMITTED" ]; then
            MSG="✅ [kb_nightly] context-bloat auto-fix: $SAME_DAY_BREACH đã tự nén xong, dưới ngưỡng, đã commit — không cần người can thiệp."
            "$ROOT/bin/notify.sh" "$MSG" >/dev/null 2>&1 || true
            "$ROOT/bin/notify_thread.sh" "$MSG" "architecture" >/dev/null 2>&1 || true
            log "Episode resolved by auto-fix, no escalation needed."
            rm -f "$_CTXBLOAT_STAMP"
        elif [ -z "$_REMAIN" ]; then
            MSG="⚠️ [kb_nightly] context-bloat auto-fix: $SAME_DAY_BREACH đã tự nén xong, dưới ngưỡng — NHƯNG chưa vào repo.${_UNCOMMITTED_NOTE}"
            "$ROOT/bin/notify.sh" "$MSG" >/dev/null 2>&1 || true
            "$ROOT/bin/notify_thread.sh" "$MSG" "architecture" >/dev/null 2>&1 || true
            log "Auto-fix applied but NOT committed (${_UNCOMMITTED})— stamp giữ nguyên, episode CHƯA đóng."
        else
            MSG="⚠️ [kb_nightly] context-bloat auto-fix KHÔNG đủ: ${_REMAIN}Đã thử tự nén 1 lần (fact-check cơ học chặn hoặc không đủ nhỏ) — cần Mike/user xử lý HÔM NAY, xem $LOG.${_UNCOMMITTED_NOTE}"
            "$ROOT/bin/notify.sh" "$MSG" >/dev/null 2>&1 || true
            "$ROOT/bin/notify_thread.sh" "$MSG" "architecture" >/dev/null 2>&1 || true
            "$ROOT/bin/append_event.sh" Mike question "context-bloat-same-day" \
"Vượt ngưỡng cứng: ${_REMAIN}Phát hiện NGOÀI Thứ Sáu (kb_nightly.sh Phase 4.6, $(date -u +%Y-%m-%dT%H:%M:%SZ)). Auto-fix ĐÃ THỬ 1 lần đêm nay (bin/ctxbloat_fact_check.py chặn mất-fact HOẶC nén không đủ nhỏ — xem $LOG để biết lý do cụ thể) — sẽ KHÔNG tự thử lại đêm sau cho cùng đợt vượt ngưỡng này (tránh treadmill, xem kb/coding_guidelines.md §Enforcement policy). Cần người/Mike quyết: nén tay sâu hơn, hay đây là nội dung evergreen không thể nén thêm mà không mất fact (như context_pack.md 2026-07-30) → nâng ngưỡng hay OKF-hoá sâu hơn.${_UNCOMMITTED_NOTE}" \
                2>/dev/null || true
            log "Escalated after auto-fix attempt (still over threshold)."
        fi
    else
        log "Same breach episode as last check -- đã tự nén 1 lần cho đợt này rồi (xem state/ctxbloat_autofix_attempted.txt), không thử lại tới khi đổi."
    fi
elif [ -f "$_CTXBLOAT_STAMP" ] || [ -f "$_CTXBLOAT_AUTOFIX_STAMP" ]; then
    rm -f "$_CTXBLOAT_STAMP" "$_CTXBLOAT_AUTOFIX_STAMP"
    log "Context-bloat episode cleared."
fi

# ── Phase 4.6b: đóng câu hỏi đã stale bằng bằng chứng cơ học ──────────────────
# Không dùng LLM/khớp ngữ nghĩa: script chỉ xử lý các lớp có probe fail-closed
# (context limits, delivery ledger hash-bound, cron path ổn định, full-sweep selfcheck PASS).
# CASH_VENDOR và mọi câu hỏi nghiệp vụ/tiền thật không có resolver nên luôn được giữ mở.
log "Daily deterministic bus-question housekeeping..."
python3 "$ROOT/bin/bus_question_housekeeping.py" >> "$LOG" 2>&1 || \
    log "bus_question_housekeeping: lỗi (non-fatal; giữ nguyên question, không đóng đoán)"

# ── Phase 4.7: hồ sơ thời lượng job → độ trễ wakeup thích ứng (Wags 2026-08-01) ──
# Sinh state/wakeup_profile.json: median/p75 thời lượng job theo (agent|model|effort),
# cửa sổ trượt 6 tuần, chỉ bucket n>=8. Mike ĐỌC file này để chọn độ trễ cho lần
# ScheduleWakeup ĐẦU TIÊN sau dispatch --bg, thay cho ladder cứng 240-270s (MIKE.md §8).
# Deterministic, không LLM, đo 0,07s trên 1294 job record → chạy MỖI ĐÊM (không phải chỉ
# Thứ Bảy): profile chỉ hữu ích khi tươi, và với ngưỡng n>=8 thì 1 bucket mới (agent mới,
# model routing đổi) vừa đủ mẫu hôm Thứ Hai sẽ phải chờ tới Thứ Bảy mới dùng được nếu chạy
# hàng tuần — trong khi chi phí chạy hàng đêm gần bằng 0. Output nằm trong state/ (đã
# gitignore) nên không đụng Phase 3 commit.
# Đặt SAU Phase 1b3 (archive job record) là cố ý: script đọc CẢ bus/jobs/ lẫn
# bus/jobs/archive/ nên thứ tự không đổi kết quả, nhưng chạy sau thì số liệu phản ánh đúng
# board vừa được dọn.
# Fail-safe: lỗi → chỉ log, KHÔNG chặn nightly; thiếu/hỏng file thì Mike tự rơi về ladder mặc định.
log "Rebuilding wakeup duration profile → state/wakeup_profile.json..."
python3 "$ROOT/bin/wakeup_profile.py" >> "$LOG" 2>&1 || log "wakeup_profile: lỗi (non-fatal, Mike dùng ladder mặc định)"

# ── Phase 5: Friday = LLM editorial review ──────────────────────────────────
DOW=$(date -u +%u)  # 1=Mon … 7=Sun; 5=Fri
if [ "$DOW" -eq 5 ]; then
    log "Friday → dispatching Mike for LLM editorial review of KNOWLEDGE.md..."
    # ── Context-file hard-threshold check (VIỆC 3, 2026-07-27) ────────────────
    # Deterministic size gate for the two files that load into EVERY Mike turn AND
    # EVERY dispatch. Over threshold → surface a clear warning in the review output
    # (logged + injected into the editorial prompt as an extra item). Do NOT auto-trim
    # — human/Mike decides what to archive. NOTE: MIKE.md is already >40KB as of
    # 2026-07-27, so this flags on the very first run BY DESIGN (wanted, not a bug).
    CTX_BLOAT_WARN=""
    ctx_check() {
        local f="$1" limit_kb="$2" label="$3"
        [ -f "$f" ] || return 0
        local kb=$(( $(wc -c < "$f") / 1024 ))
        if [ "$kb" -gt "$limit_kb" ]; then
            log "CONTEXT-BLOAT WARNING: $label = ${kb}KB > ${limit_kb}KB hard threshold"
            CTX_BLOAT_WARN="${CTX_BLOAT_WARN}
- ⚠️ $label = ${kb}KB (ngưỡng cứng ${limit_kb}KB) — VƯỢT ngưỡng, cần archive bớt."
        fi
    }
    ctx_check "$ROOT/kb/context_pack.md" 45 "kb/context_pack.md"
    ctx_check "$ROOT/MIKE.md" 40 "MIKE.md"
    ctx_check "$ROOT/kb/coding_guidelines.md" 40 "kb/coding_guidelines.md"
    if [ -n "$CTX_BLOAT_WARN" ]; then
        CTX_BLOAT_WARN="
8. **Context-bloat hard-threshold cảnh báo (VIỆC 3, 2026-07-27)** — các file dưới đây VƯỢT ngưỡng cứng và load vào MỌI turn Mike + MỌI dispatch. Đưa cảnh báo này RÕ RÀNG vào output review; **KHÔNG tự cắt nội dung** — để user/Mike quyết định phần nào archive:${CTX_BLOAT_WARN}"
    fi
    # ── Per-section STALE-by-AGE flag cho kb/current_ops.md (Wags 2026-07-28) ────
    # SONG SONG với ctx_check (ngưỡng cứng theo size) nhưng chiều KHÁC: phát hiện
    # TỪNG mục '## ...' đã im lặng quá lâu, thứ mục 7 (size+narrative chung) không
    # bắt được. Mục 7 GIỮ NGUYÊN — đây là bổ sung, không thay thế.
    # Cơ chế: với mỗi section, lấy NGÀY (YYYY-MM-DD) MỚI NHẤT xuất hiện trong nội
    # dung làm 'lần chạm cuối'. CHỈ tính ngày <= hôm nay: ngày tương lai trong nội
    # dung là DEADLINE/target (vd "tracking đến 2026-09-30", "trần ~2026-10-06"),
    # KHÔNG phải dấu thời gian chạm file — nếu lấy max() thô sẽ ra tuổi âm và che
    # mất mục thật sự cũ. Section KHÔNG có ngày cụ thể nào (Kill-switches, Cron,
    # daemon evergreen) → BỎ QUA, không flag (không phải quyết-định-theo-thời-điểm).
    # CHỈ phát hiện + liệt kê; KHÔNG tự archive — quyết định là judgment của Mike.
    STALE_SECTIONS_WARN=""
    if [ -f "$ROOT/kb/current_ops.md" ]; then
        TODAY_ISO=$(date -u +%Y-%m-%d)
        TODAY_EPOCH=$(date -u -d "$TODAY_ISO" +%s)
        while IFS=$'\t' read -r ldate title; do
            [ -n "$ldate" ] || continue
            d_epoch=$(date -u -d "$ldate" +%s 2>/dev/null) || continue
            age=$(( (TODAY_EPOCH - d_epoch) / 86400 ))
            if [ "$age" -gt 14 ]; then
                log "STALE-SECTION WARNING: current_ops.md '$title' im lặng ${age}d (ngày gần nhất=$ldate)"
                STALE_SECTIONS_WARN="${STALE_SECTIONS_WARN}
- ⚠️ **${title}** — ${age} ngày không chạm (ngày gần nhất trong mục: ${ldate})"
            fi
        done < <(awk -v today="$TODAY_ISO" '
            function scan(line,   s, d) {
                s = line
                while (match(s, /[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]/)) {
                    d = substr(s, RSTART, RLENGTH)
                    s = substr(s, RSTART + RLENGTH)
                    if (d <= today && (latest == "" || d > latest)) latest = d
                }
            }
            /^## / {
                if (title != "" && latest != "") print latest "\t" title
                title = substr($0, 4); latest = ""; scan($0); next
            }
            { scan($0) }
            END { if (title != "" && latest != "") print latest "\t" title }
        ' "$ROOT/kb/current_ops.md")
    fi
    if [ -n "$STALE_SECTIONS_WARN" ]; then
        STALE_SECTIONS_WARN="
9. **\`kb/current_ops.md\` — cờ mục IM LẶNG >14 ngày (phát hiện theo TUỔI, Wags 2026-07-28)** — các mục dưới đây có NGÀY GẦN NHẤT trong nội dung cách hôm nay hơn 14 ngày. Đây là danh sách CỜ tự động (chỉ phát hiện, KHÔNG tự archive — bổ sung cho mục 7 theo size). Với TỪNG mục, trả lời TƯỜNG MINH ngay trong review này — **không bỏ trống mục nào** (đoán sai = giấu mất quyết định thật đang treo, tệ hơn phình file): hoặc **'ĐÃ ĐÓNG → archive theo đúng mẫu \`kb/projects/<slug>.md\` + cập nhật \`kb/projects/INDEX.md\`, xoá section khỏi current_ops.md'**, hoặc **'VẪN MỞ → giữ nguyên, không đổi gì'** (mục evergreen/tham chiếu vận hành thường xuyên như workflow/onboarding thường thuộc loại này):${STALE_SECTIONS_WARN}"
    fi
    # ── Selfcheck weekly full-suite + baseline diff (2026-08-08, coding_guidelines §23) ──
    # "9 đỏ là bình thường" (trước khi vá 2026-08-08) là chính lỗ hổng khiến regression thật
    # lẫn vào nhiễu — bin/selfcheck_weekly_baseline_check.sh chạy TOÀN BỘ 51 selfcheck 1
    # lần/tuần (đúng nhịp Friday, KHÔNG chạy hàng đêm — giữ đúng nguyên tắc §23 "không chạy
    # cả bộ theo phản xạ") và so với kb/selfcheck_baseline.json. Đỏ MỚI không có trong
    # baseline mới đáng báo; đỏ đã biết (vd IAM) không gây nhiễu. Tự cập nhật baseline khi
    # 1 mục ĐỎ->XANH (không cần người sửa tay). Script tự lo đúng $DNA_PYEXE/env — KHÔNG
    # dùng system python3 (đã đo thật 2026-08-08: sai interpreter tự tạo 4 FAIL/TIMEOUT giả).
    SELFCHECK_WEEKLY_WARN=""
    if [ -x "$ROOT/bin/selfcheck_weekly_baseline_check.sh" ]; then
        log "Weekly selfcheck full-suite run (Friday, §23)..."
        if ! "$ROOT/bin/selfcheck_weekly_baseline_check.sh" >> "$LOG" 2>&1; then
            log "SELFCHECK-WEEKLY WARNING: phát hiện đỏ MỚI không có trong kb/selfcheck_baseline.json"
            SELFCHECK_WEEKLY_WARN="
10. **Selfcheck hàng tuần phát hiện ĐỎ MỚI (bin/selfcheck_weekly_baseline_check.sh, §23)** — có
    selfcheck FAIL/TIMEOUT không nằm trong \`kb/selfcheck_baseline.json\`'s known_red. Đây là tín
    hiệu regression thật (baseline chỉ chứa đỏ đã biết/đã chấp nhận có lý do). Xem file kết quả
    mới nhất \`mike/logs/selfcheck_weekly_*.json\`, đưa RÕ vào review — không tự sửa code production
    trong dispatch này, chỉ nêu rõ để escalate."
        else
            log "Weekly selfcheck: OK (không có đỏ mới; baseline tự cập nhật nếu có mục ĐỎ->XANH)"
        fi
    else
        log "SELFCHECK-WEEKLY: script chưa tồn tại ($ROOT/bin/selfcheck_weekly_baseline_check.sh), bỏ qua"
    fi
    # DISPATCH_FROM=user required: dispatch.sh blocks any non-user caller from targeting
    # Mike (agents must escalate via a question event instead) AND blocks self-dispatch
    # (from==id). This cron job's default $from is "Mike" (dispatch.sh's own default),
    # which trips BOTH guards — found 2026-07-09 while setting up the daily retro: every
    # Friday since the guard was added (2026-06-27) this dispatch has silently failed
    # with "self-dispatch blocked (Mike -> Mike)" (confirmed in logs/kb_nightly.log,
    # 2026-07-03 run), and nobody noticed because it launches in background with `&`
    # and no exit-code check. DISPATCH_FROM=user is the documented human-override path.
    DISPATCH_FROM=user "$ROOT/bin/dispatch.sh" Mike \
"KB weekly editorial review (automated, Friday nightly).
Bạn đang ở headless mode. Nhiệm vụ:
1. Đọc kb/KNOWLEDGE.md, kiểm tra 9 canonical sections có còn đúng không (facts đã outdate, mục nào nên update từ events gần đây trong context_pack.md), viết lại những section cần thiết, commit.
2. Chạy '$ROOT/bin/data_registry_audit.sh --bus' (audit correctness+freshness của kb/data_registry/ — cấu trúc OKF, 1 nguồn = 1 file, migrate 2026-07-28; kb/data_registry.md giờ là stub redirect — user directive 2026-07-11, sau sự cố SIGNAL_V11 base-leak). Đọc output: FAIL = có regression thật (nguồn TRAP/DEAD bị đọc nhầm lại, hoặc writer chết) — PHẢI điều tra + escalate Winston/dispatch fix, KHÔNG bỏ qua. WARN = cần xem xét, ghi chú vào kb/data_registry/CHANGELOG.md nếu là false-positive đã biết. Cập nhật 'last_full_audit: <date>' ở frontmatter kb/data_registry/index.md dù kết quả clean/warn/fail.
3. Rà bất kỳ nguồn nào trong kb/data_registry/ (grep -rl 'status: DEPRECATED') đã đánh dấu status=DEPRECATED nhưng KHÔNG có dòng ⚠️ SUPERSEDED BY <nguồn mới> ON <date> — nếu thiếu, đó là vi phạm quy trình obsolete (xem 'Nguyên tắc bắt buộc' mục 5 trong kb/data_registry/index.md), cần bổ sung hoặc hỏi Winston.
4. Section D của audit script (stale-duplicate scan, coding_guidelines.md §10) liệt kê file variant đã confirm bị thay thế nhưng CHƯA archive — nếu WARN mới xuất hiện (khác danh sách đã biết), dispatch Winston verify + git mv vào archive/ theo đúng quy trình (không tự archive khi đang ở headless review, chỉ dispatch việc đó).
5. Đọc '$ROOT/state/spend_history.csv' (cost-opt #5, mỗi dòng = 1 tuần; cột *_h = giờ
compute thật — chỉ báo spend TỐT HƠN *_jobs, xem bài học sự cố model-drift 2026-07-17 dưới).
Nếu ops_h có xu hướng tăng liên tục qua ≥3 tuần gần nhất so với research_h (không phải 1 tuần
bất thường do sự cố đơn lẻ) — ghi nhận vào KNOWLEDGE.md + cân nhắc đề xuất thêm biện pháp tối
ưu (không tự làm gì thêm, chỉ ghi nhận + đề xuất cho user quyết).
5b. **Model-mix drift check (bài học sự cố 2026-07-17)**: cùng file, cột fable_jobs/(sonnet_
jobs+opus_jobs+fable_jobs+default_jobs+haiku_jobs; haiku_jobs rỗng = 0). Sự cố thật: job count giảm 76% trong 3 tuần nhưng
compute TĂNG 150% vì %fable đi từ 0%→58% — chỉ đếm job/KB log đã KHÔNG bắt được, chỉ
'$ROOT/bin/spend_report.py' bản có model-mix mới bắt được. Nếu %fable tổng (mọi category)
≥30% ở tuần mới nhất → đọc lại các dispatch fable thật (bus/jobs, field prompt_summary) xem
có phải phần lớn là audit/fix routine (đáng lẽ Opus) hay thật sự \"cực kỳ phức tạp\" theo đúng
ladder MIKE.md §Model routing — ghi nhận vào KNOWLEDGE.md nếu lệch, không tự sửa thói quen
dispatch của Mike (đây là hành vi con người, không phải 1 lỗi code có thể fix 1 lần).
5c. **Opus-drift check (thêm 2026-08-01, user yêu cầu sau khi %fable=0% nhưng %opus âm thầm đi
từ ~14% (07-17) lên ~73% (07-31) — cùng dạng drift, khác tầng)**: cùng file, cột opus_jobs/
(sonnet_jobs+opus_jobs+fable_jobs+default_jobs+haiku_jobs; haiku_jobs rỗng = 0) MỖI tuần trong toàn bộ file (không chỉ tuần mới
nhất). Flag nếu (a) opus% tuần mới nhất ≥60%, HOẶC (b) opus% tăng ≥20 điểm % so với 3 tuần trước
(drift bền vững, không phải 1 tuần đột biến do 1 việc đơn lẻ). Nếu flag: lấy mẫu 5-8 dispatch
opus gần nhất (bus/jobs/*.json field prompt/prompt_summary), tự hỏi ĐÚNG câu ladder MIKE.md
§Model routing đặt ra — \"task thực sự nặng, cần planning nhiều mới dùng Opus\" (Q2/Q3), hay là
việc cơ học/lookup/fix-1-script đáng lẽ Sonnet (Q1) nhưng bị chọn Opus theo phản xạ \"nghe có vẻ
quan trọng\"? Ghi nhận tỷ lệ lệch vào KNOWLEDGE.md nếu có — cùng nguyên tắc như 5b: đây là hành
vi con người (thói quen dispatch của Mike), không tự sửa thói quen, chỉ đo + báo cáo minh bạch
để Mike tự điều chỉnh. KHÔNG cần ngưỡng cảnh báo riêng cho sonnet/default (2 tầng đó rẻ nhất,
không phải nguồn drift chi phí).
5d. **Effort-drift check (thêm 2026-08-10, token-usage audit)**: chạy '$ROOT/bin/spend_report.py
--days 7' TRỰC TIẾP (KHÔNG đọc từ spend_history.csv — cột effort chưa được thêm vào CSV, chỉ có
trong output sống của script). Đọc mục \"Effort-tier mix by agent\" ở cuối report — nếu bất kỳ
dòng nào có dấu ⚠ (n≥10 job trong 7 ngày VÀ %high≥70%), đó là drift thật (audit 08-10 tìm thấy
Taylor 88-94% high không ai giám sát, cùng dạng lỗi %fable drift 07-17 nhưng ở trục effort thay
vì model). Lấy mẫu 5-8 dispatch high gần nhất của agent đó (bus/jobs/*.json field
prompt_summary), tự hỏi đúng câu MIKE.md §Model routing đặt ra — task genuinely phức tạp
(medium không đủ), hay việc thường lệ/tiếp nối/xác nhận trạng thái bị chọn high theo phản xạ?
Cùng nguyên tắc 5b/5c: hành vi con người, không tự sửa thói quen dispatch, chỉ ghi nhận vào
KNOWLEDGE.md nếu lệch để Mike tự điều chỉnh.
5e. **Routing retrospective (thêm 2026-08-18)**: chạy '$ROOT/bin/routing_retrospective.py --days 7'
và đọc toàn bộ output. Tập trung vào 2 mục: (a) [FAIL-RATE] — agent nào có >20% job không thành
công: điều tra xem routing đúng agent chưa, hay prompt thiếu rõ ràng; (b) [RETRY-RATE] — >15%
retry sau khi đã loại auto-resume: prompt scope mismatch hoặc task quá lớn cho 1 dispatch. KHÔNG
flag [OVERSPEC] đơn lẻ là vấn đề (high-effort jobs của Taylor R&D thường dài 10-20 phút — đúng).
Flag chỉ đáng ghi vào KNOWLEDGE.md khi lặp ≥2 tuần liên tiếp — 1 tuần bất thường do sự cố đơn lẻ
không đủ mẫu. Nếu thấy anomaly bền vững, đề xuất CỤ THỂ rule nào trong MIKE.md §Routing cần cập nhật
(kèm thay đổi đề xuất bằng text), không tự sửa — để Mike cân nhắc và user duyệt.
6. Role-scoped context drift check (MIKE.md §Context theo vai trò, 2026-07-17): đọc
'$ROOT/kb/context_safety_core.md', 'context_execution_mini.md', 'context_planning_mini.md',
'context_dataops_mini.md' — đối chiếu với KNOWLEDGE.md/current_ops.md mới nhất. Fact nào đã
đổi ở nguồn canonical (account LIVE mới, đổi target NEUTRAL parking, đổi tên bảng DT5G, rule
mới ảnh hưởng thực thi/lập plan/data-ops) nhưng CHƯA lan sang (các) file role-scoped liên quan
→ sửa ngay, đúng file theo bảng trong MIKE.md (đừng sửa nhầm — fact riêng Mafee không thuộc
context_planning_mini.md và ngược lại).
7. **\`kb/current_ops.md\` bloat check (bài học sự cố context-bloat 2026-07-17 — file này phình
0→36KB trong 3 tuần, đè phí token lên MỌI dispatch qua context_pack.md; ngưỡng nâng 20→28KB
2026-07-30 sau khi context_pack.md tổng cũng nâng 20→45KB, giữ 45KB 2026-10-08 (pack hiện ~42KB); pre-commit kb_hot_size_gate.py chặn current_ops+canonical >30000 byte nếu tăng)**:
đọc kích thước file ('wc -c $ROOT/kb/current_ops.md'). Nếu >28KB HOẶC có mục nào mô tả 1 sự cố đã ghi rõ 'FIXED'/
'XONG'/'ĐÃ VÁ' + có pointer 'kb/incidents/' nhưng VẪN giữ nguyên narrative đầy đủ (thay vì
rút về 1-2 câu như quy ước ở đầu file current_ops.md) → rút gọn ngay theo đúng mẫu đã làm hôm
07-17 (giữ current-state + pointer kb/incidents/, xoá play-by-play đã có nơi khác lưu). CHỈ rút
gọn mục đã XÁC NHẬN đóng — mục còn 'CHỜ USER'/'chưa quyết' GIỮ NGUYÊN, không rút gọn nhầm việc
đang mở thành trông như đã xong.
8. **Pyramid L0→L3 audit-lens — fact đúng tầng chưa? (thêm 2026-08-17, từ TencentDB-Agent-Memory research):**
Dùng 4 tầng L0→L3 làm khung soát KB — không phải để tạo hạ tầng mới, mà để phát hiện fact bị nhầm tầng gây tốn token hoặc mất signal. Tầng cho fleet mình:
  - L3/Core (bền, áp dụng lâu dài, inject mọi phiên): \`kb/canonical.md\`, \`context_safety_core.md\`, rule trong CLAUDE.md.
  - L2/Scenario (theo project/incident, tra cứu khi cần): \`kb/projects/\`, \`kb/incidents/\`.
  - L1/Atom (1 nguồn=1 file, OKF, tra cứu theo query): \`kb/data_registry/\`.
  - L0/Raw (hội thoại/log thô, không bền): bus event, job log — KHÔNG inject thường xuyên.
Kiểm tra 3 loại vi phạm thường gặp:
  (a) **L1 bị nhầm vào L3**: fact cụ thể (schema 1 bảng BQ, rule 1 broker quirk, 1 account detail) đang nằm inline trong \`context_pack.md\` hoặc \`current_ops.md\` nhưng đúng ra thuộc \`kb/data_registry/\` — nếu có, di chuyển + thay bằng pointer 1 dòng.
  (b) **L3 bị outdate nhưng chưa xuống L2**: fact trong \`canonical.md\` hay \`context_safety_core.md\` mô tả trạng thái đã thay đổi (dự án đã đóng, gate đã bỏ, rule đã đổi) — nếu có, rút gọn/archive xuống L2 \`kb/projects/\`, giữ L3 tươi.
  (c) **Pattern L0 chín muồi chưa promote**: nếu ≥2 bus finding/decision tuần vừa rồi có cùng chủ đề kỹ thuật (ví dụ: cùng loại bug tái diễn, cùng data source gây nhầm), đó là ứng cử viên thăng L1 (thêm entry \`kb/data_registry/\`) hoặc L2 (\`kb/incidents/\` hoặc project tracker) — ghi nhận + thực hiện nếu rõ ràng, nếu chưa chắc thì ghi NOTE trong \`kb/data_registry/_todo.md\`.
Không cần soát toàn bộ KB — chỉ soát \`context_pack.md\` (hot-path) và \`kb/current_ops.md\` (inject mọi restart), vì đây là 2 file gây lãng phí token nhất nếu bị nhầm tầng. Không tạo cấu trúc file mới — chỉ di chuyển/rút gọn/thêm pointer.
9. **context_pack.md proactive trim (thêm 2026-08-20, user mandate)**: Chạy \`wc -c $ROOT/kb/context_pack.md\`.
Nếu ≥30KB (soft warning, dưới ngưỡng cứng 45KB nhưng đang phình): (a) Đọc phần MỚI NHẤT —
xác định event nào đã được ghi đầy đủ vào KNOWLEDGE.md hoặc kb/projects/ (không còn cần thiết
trong context mỗi phiên) và giảm \`RECENT_LINES\` trong \`bin/publish_context.sh\` từ 8 xuống 5–6
bằng cách đổi số trong dòng \`tail -n 8\` (hoặc tương đương); chạy lại \`bin/publish_context.sh\`
và verify MỚI NHẤT vẫn có ≥4 event tươi. (b) Đọc \`kb/current_ops.md\` — nếu bất kỳ mục nào có
narrative đầy đủ nhưng trạng thái là LIVE/ổn định không đổi từ ≥14 ngày, rút gọn về 2–3 câu +
pointer kb/incidents/ hay kb/projects/. NGƯỠNG HÀNH ĐỘNG: chỉ can thiệp khi context_pack.md ≥30KB
(không phải mỗi tuần) — nếu <30KB thì bỏ qua bước này và ghi \"context_pack = <N>KB, dưới 30KB,
không cần trim\". Mục tiêu dài hạn: giữ context_pack.md <30KB (dưới đây 20% ngưỡng cứng) để có
buffer trước khi Phase 4.6 tự động trigger.
10. **Token-saver skill audit** (thêm 2026-07-29, user yêu cầu): invoke Skill \`token-saver\`
(args: \`audit\`) — chạy đủ 6 mục checklist của nó (size-gate/hardcoded-drift/schedule-drift/
duplicate-content/ownership-scoped-import/fixed-per-call-overhead) trên toàn bộ
agents/*/CLAUDE.md + kb/*.md + bin/kb_nightly.sh + bin/dispatch.sh. Đây LÀ việc 1-10 ở trên
nhìn qua 1 lăng kính khác (không thay thế, bổ sung phát hiện các mục kia có thể bỏ sót — vd
schedule-drift từng lọt qua nhiều tuần vì không mục nào ở trên đối chiếu docs với \`crontab -l\`
thật). Finding có rủi ro cao (chạm 'ranh giới cứng' của skill — có thể làm sai lệch 1 fact
đang backing quyết định thật) → CHỈ báo cáo, KHÔNG tự sửa trong review này, để user/Mike xem lại
riêng; finding rủi ro thấp (đúng dedup/pointer thuần tuý) → sửa luôn như việc 1-6.
11. **Bus-question hygiene weekly accountability report** (thêm 2026-07-31, user mandate — \"đáng
lẽ phải làm hàng ngày, cuối tuần ít nhất phải có kiểm tra báo cáo lại đã hoàn thành chưa, không để
im im không quản lý\"). Daily surfacing ĐÃ có (\`bin/ops_health_check.sh\` check #5, 08:20+12:45,
top-5-cũ-nhất + \"…và N khác\") — việc NÀY là lớp accountability THIẾU: chạy
\`python3 $ROOT/bin/bus_question_audit.py\` (liệt kê ĐẦY ĐỦ, không cắt, quét cả hot inbox lẫn
archive — cùng thuật toán match đã hardening ở check #5, KHÔNG phải bản khác có thể lệch kết quả).
Với MỖI câu hỏi PENDING liệt kê: (a) nếu là quyết định Mike có thể tự quyết dựa trên KB/context
hiện có (không cần thẩm quyền user riêng, ví dụ câu hỏi kỹ thuật đã có đủ thông tin để trả lời) →
tự quyết NGAY trong review này, ghi answer + dispatch xuống agent đã hỏi nếu cần; (b) nếu thật sự
cần user quyết → GIỮ PENDING, liệt kê rõ trong báo cáo cuối kèm tuổi; (c) nếu đã lỗi thời/bị sự
kiện sau vượt qua (vd alert vận hành cho 1 ngày đã qua, plan ngày đó đã chạy xong) → ghi answer
\"SUPERSEDED — <lý do cụ thể>\" để đóng hình thức, KHÔNG bịa lý do nếu không chắc — chỉ đóng khi có
bằng chứng thật (grep KB/git log/bus xác nhận), câu nào không chắc thì để PENDING cho tuần sau.
Báo cáo cuối review PHẢI có: tổng số PENDING đầu review, số đã đóng tuần này (tách tự-quyết/
superseded), số CÒN LẠI kèm tuổi từng câu — post báo cáo này (không chỉ ghi bus) vào Architecture
channel qua \`bash $ROOT/bin/notify_thread.sh \"<báo cáo>\" architecture\`. Đây LÀ cơ chế
\"cuối tuần kiểm tra báo cáo lại đã hoàn thành chưa\" user yêu cầu — KHÔNG được bỏ qua mục này dù
các mục 1-10 đã chiếm nhiều thời gian.
12. **Universe-pit migration tail G7/G8/G9 — theo dõi định kỳ (thêm 2026-09-06, user duyệt)**:
đọc \`kb/projects/universe-pit-migration.md\` (chi tiết: \`agents/Taylor/research/ticker_prune_replacement_plan.md\` dòng ~1091-1094). 3 mục G7 (rà N-trial)/G8 (\`data_registry.md\`+\`cron_registry.md\`+\`coding_guidelines.md\`+\`universe_ruleset.md\` v1)/G9 (quant-skeptic full review)
KHÔNG bị chặn bởi điều kiện thị trường nào (khác P5/P6 vốn chờ \`capit_fired=false\`, KHÔNG đụng
tới P5/P6) — chỉ là backlog chưa ai làm. Nếu vẫn \"CÒN TREO\": ghi 1 dòng trong báo cáo cuối review
nêu tuổi (\`git log -1 --format=%ad -- agents/Taylor/research/ticker_prune_replacement_plan.md\`);
nếu ĐÃ xuất hiện \"CÒN TREO\" liên tục >8 tuần trong các báo cáo review trước (tra
\`bus/inbox/Mike.jsonl\` topic \`kb-weekly-editorial\`) mà vẫn chưa ai làm → escalate hỏi user có
nên bỏ hẳn G7-G9 hay ưu tiên làm dứt điểm. KHÔNG tự làm G7/G8/G9 trong review này (cần thời gian
riêng, ngoài phạm vi task điều phối).
KHÔNG xóa archive. Không cần hỏi user cho việc 1-6, 10-12 (trừ nhánh escalate của việc 12 sau >8 tuần) — đây là routine maintenance đã được user uỷ quyền. Sau khi xong: notify Telegram, VÀ BẮT BUỘC (hợp đồng đầu ra máy đọc được — dispatch này chạy nền, không ai chờ trực tiếp, kb_nightly.sh thứ Bảy tự kiểm event này để phát hiện lạc đề/chết im, đúng NGUYÊN VĂN topic sau, không viết biến thể khác dù có vẻ tương đương): append_event.sh Mike decision 'kb-weekly-editorial' \"<JSON tóm tắt thay đổi>\".${CTX_BLOAT_WARN}${STALE_SECTIONS_WARN}${SELFCHECK_WEEKLY_WARN}" \
        --timeout 900 >> "$LOG" 2>&1 &
    log "Editorial dispatch launched (background)."
fi

log "=== kb_nightly DONE ==="
