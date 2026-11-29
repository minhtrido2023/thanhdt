#!/usr/bin/env bash
# wags_autofix.sh "<label>" "<details>"          — pipeline đầy đủ (fix → review → báo cáo)
# wags_autofix.sh --review-topic "<substr>"      — chỉ chạy arch-review trên finding Wags mới nhất khớp substr
#
# CƠ CHẾ TỰ ĐỘNG cho lỗi VẬN HÀNH/TƯƠNG TÁC GIỮA CÁC AGENT team Mike (user mandate
# 2026-07-07): Wags (Fleet Ops Coordinator) tìm lỗi + tự sửa → arch-reviewer (chuyên gia
# kiến trúc tổ chức/điều phối agent, ~/.claude/agents/arch-reviewer.md, model opus — hạ từ
# fable 2026-07-17, xem note dưới, sinh ra để BÁC BỎ) audit lại → báo cáo hoàn tất vào TOPIC
# ARCHITECTURE (tên registry: architecture).
#
# Phân định domain với ops_autofix.sh (Winston): Winston = lỗi vận hành TRADING/data/
# pipeline/report; Wags = lỗi ĐIỀU PHỐI giữa agent (dispatch treo/timeout, circuit breaker,
# question tồn, job board, bus, notification routing). Xem kb/ops_runbook.md.
#
# Verdict NEEDS_CHANGES/REFUTED → báo ⚠ vào topic architecture + bus question (không tự
# ép Wags sửa vòng 2 vô hạn — con người quyết ở vòng 2, chống ping-pong).
# Chống bão: cooldown 1h/label (chung cơ chế state/autofix của ops_autofix).
#
# Xác minh theo mức rủi ro (cost-opt #2, 2026-07-17): arch-reviewer (~1500s timeout) chạy
# MẶC ĐỊNH cho MỌI fix trước đây — đúng cho fix chạm dispatch.sh/hooks (dùng chung toàn
# team), nhưng lãng phí cho fix cosmetic (sửa chữ thông báo, doc). Giờ bin/wags_risk_tier.py
# phân loại DỰA TRÊN files_changed Wags tự báo (không tin Wags tự chấm rủi ro): mọi file
# khớp allowlist ngắn, cố tình bảo thủ (kb/*.md, MIKE.md, notify.sh, chính wags_autofix.sh/
# ops_autofix.sh/jobs.sh) → "low" → bỏ qua arch-reviewer, chỉ ghi vào
# state/autofix/sample_queue.jsonl để audit lấy mẫu sau; BẤT KỲ gì khác (mặc định fail-safe
# "high" khi thiếu field/không phân loại được) → vẫn bắt buộc như cũ.
#
# Model-drift fix (2026-07-17, cùng đợt sửa với ops_autofix.sh): cả Wags-fix step lẫn
# arch-reviewer đã hạ từ fable→opus. Đo được thật: tuần 07-10→07-17, 82/94 dispatch fable
# tới Taylor/Winston là Mike TỰ dispatch tay (không phải từ pipeline tự động này), nhưng
# 2 call-site fable cứng trong file này vẫn là 1 phần cấu thành — fable chỉ nên dùng khi
# Opus thật sự không đủ (escalate tay lại, không mặc định).
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WC_ROOT="$(cd "$ROOT/.." && pwd)"
ARCH_TOPIC="architecture"
CLAUDE="/home/trido/.local/bin/claude"
AGENT_DEF="$HOME/.claude/agents/arch-reviewer.md"
AUTOFIX_COOLDOWN="${AUTOFIX_COOLDOWN:-3600}"

# stdout PHẢI câm: notify_thread.sh in {"status":"sent"} ra stdout, từng lọt vào
# `tail -1` của caller và bị parse nhầm thành verdict (sự cố 2026-07-08, 2 question
# wags-fix-not-confirmed giả dù arch-reviewer đã CONFIRMED).
_notify_arch() { "$ROOT/bin/notify_thread.sh" "$1" "$ARCH_TOPIC" >/dev/null 2>&1 || true; }

# ---------- arch-review 1 finding của Wags (dùng chung cho cả 2 mode) ----------
_arch_review() {  # $1 = topic substring để chọn finding; $2 = (tuỳ chọn) mốc ISO — chỉ nhận finding ts >= mốc; in verdict_json ra stdout
  local substr="$1" since="${2:-}"
  local inbox="$ROOT/bus/inbox/Wags.jsonl"
  [ -f "$inbox" ] || { echo '{"verdict":"INCONCLUSIVE","summary":"Wags chưa có finding nào trên bus"}'; return 1; }
  local sel
  sel="$(python3 - "$inbox" "$substr" "$since" <<'PY'
import json, sys
inbox, sub, since = sys.argv[1], sys.argv[2], sys.argv[3]
pick = None
for ln in open(inbox, encoding="utf-8"):
    ln = ln.strip()
    if not ln: continue
    try: e = json.loads(ln)
    except Exception: continue
    if e.get("event_type") != "finding": continue
    # Cùng label (coord-<ngày>) chạy nhiều vòng/ngày: không có mốc này thì vòng mà Wags
    # KHÔNG ghi finding mới sẽ nhặt finding CŨ của vòng trước rồi báo ✅ HOÀN TẤT.
    if since and str(e.get("ts") or "") < since: continue
    if sub and sub.lower() not in (e.get("topic","") + json.dumps(e.get("payload",""))).lower(): continue
    pick = e
if not pick: sys.exit(3)
print(json.dumps({"topic": pick.get("topic",""), "finding": pick, "trace_id": pick.get("trace_id","")}, ensure_ascii=False))
PY
)" || { echo '{"verdict":"INCONCLUSIVE","summary":"không tìm thấy finding Wags khớp"}'; return 1; }
  local topic finding trace_id
  topic="$(printf '%s' "$sel" | python3 -c 'import json,sys; print(json.load(sys.stdin)["topic"])')"
  finding="$(printf '%s' "$sel" | python3 -c 'import json,sys; print(json.dumps(json.load(sys.stdin)["finding"], ensure_ascii=False))')"
  trace_id="$(printf '%s' "$sel" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("trace_id") or "")')"

  local sys_prompt log verdict_json rev_dir
  sys_prompt="$(awk 'NR==1&&/^---$/{f=1;next} f&&/^---$/{f=0;next} !f' "$AGENT_DEF")"
  rev_dir="$("$ROOT/bin/isolated_reviewer_dir.sh" 2>/dev/null || echo "$ROOT/agents/_reviewers")"
  [ -d "$rev_dir" ] || rev_dir="$WC_ROOT"
  mkdir -p "$ROOT/logs"
  log="$ROOT/logs/arch_review_$(date -u +%Y%m%d_%H%M%S).log"
  ( cd "$rev_dir" && MIKE_SKIP=1 "$CLAUDE" -p "$sys_prompt

--- FINDING CỦA WAGS CẦN AUDIT ---
$finding

Codebase: $WC_ROOT (fleet tooling ở $ROOT). Mở artifact thật finding trích dẫn (file/commit/
log/bus event), chạy đủ 7 hướng tấn công, rồi in ĐÚNG khối VERDICT_JSON." \
      --permission-mode auto --allowedTools "Bash Read Grep Glob" \
      --add-dir "$WC_ROOT" --model opus --effort "${ARCH_REVIEW_EFFORT:-high}" \
      --strict-mcp-config --mcp-config '{"mcpServers":{}}' --disable-slash-commands \
      --max-turns 40 > "$log" 2>"$log.err" ) || true

  # Parser tách ra file riêng (2026-08-12) để CÓ selfcheck: bin/wags_verdict_parse_selfcheck.py.
  # Nó vá được khối JSON thiếu dấu đóng ở cuối — sự cố thật 08-11: arch-reviewer kết luận
  # CONFIRMED/high nhưng in JSON thiếu đúng 1 dấu `}` ⇒ verdict bị vứt về INCONCLUSIVE ⇒
  # question `wags-arch-review-inconclusive` GIẢ. Phép vá chỉ THÊM dấu đóng vào cuối nên
  # không thể nâng verdict; hỏng nặng vẫn rơi về INCONCLUSIVE (xem docstring parser).
  verdict_json="$(python3 "$ROOT/bin/wags_verdict_parse.py" "$log" "$topic")"
  # ghi verdict lên bus (deterministic, ngoài agent) — cùng trace với finding gốc.
  # SANITIZE trace_id kế thừa trước khi gọi (giống bin/verify_finding.sh — sửa 1 nơi thì
  # sửa cả nơi kia): `$trace_id` đọc từ finding trên bus APPEND-ONLY, nơi còn tồn tại vĩnh
  # viễn các giá trị nhiễm độc ('thêm', chuỗi 232 ký tự có khoảng trắng…). append_event.sh
  # chặn FATAL các giá trị đó, mà lời gọi này bọc `|| true` ⇒ hậu quả là VERDICT arch-review
  # BIẾN MẤT KHÔNG DẤU VẾT, rồi wags_bus_verdict.py không thấy gì và pipeline đẻ ra
  # `wags-arch-review-inconclusive` GIẢ. Thà mất liên kết timeline còn hơn mất verdict.
  if [ -n "$trace_id" ] && ! printf '%s' "$trace_id" \
       | grep -qE '^[A-Za-z0-9_.:-]+_[0-9]{8}_[0-9]{6}$'; then
    echo "wags_autofix.sh: trace_id kế thừa SAI HÌNH DẠNG ($(printf '%q' "$trace_id")) — BỎ trace_id, VẪN ghi verdict arch-review." >&2
    trace_id=""
  fi
  "$ROOT/bin/append_event.sh" arch-reviewer verification "ARCH-REVIEW: $topic" "$verdict_json" "$trace_id" >/dev/null 2>&1 || true
  printf '%s\n' "$verdict_json"
}

# ---------- mode: review-only ----------
if [ "${1:-}" = "--review-topic" ]; then
  substr="${2:?usage: wags_autofix.sh --review-topic <substr>}"
  v="$(_arch_review "$substr" "${3:-}")"
  echo "$v"
  verdict="$(printf '%s' "$v" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("verdict","?"))')"
  summary="$(printf '%s' "$v" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("summary",""))')"
  _notify_arch "🧪 **Arch-review (ad-hoc)** — finding Wags khớp '$substr': **$verdict** — $summary"
  exit 0
fi

# ---------- mode: pipeline đầy đủ ----------
LABEL="${1:?usage: wags_autofix.sh \"<label>\" \"<details>\"  |  --review-topic <substr>}"
DETAILS="${2:-"(không có chi tiết — đọc log checker gọi tới)"}"

STATE_DIR="$ROOT/state/autofix"; mkdir -p "$STATE_DIR"
SLUG="$(printf '%s' "wags-$LABEL" | tr -cs 'a-zA-Z0-9' '-' | cut -c1-60)"
STAMP="$STATE_DIR/$SLUG.last"; NOW=$(date +%s)
if [ -f "$STAMP" ] && [ $((NOW - $(cat "$STAMP" 2>/dev/null || echo 0))) -lt "$AUTOFIX_COOLDOWN" ]; then
  _notify_arch "🔁 [wags-autofix] Vấn đề '$LABEL' TÁI DIỄN trong cooldown — fix trước có thể chưa ăn, cần người xem: $DETAILS"
  exit 0
fi
echo "$NOW" > "$STAMP"

_notify_arch "🔧 **[wags-autofix] Nhận issue điều phối: '$LABEL'** — Wags đang chẩn đoán + sửa; arch-reviewer sẽ audit trước khi báo hoàn tất. Chi tiết issue:
$DETAILS"

# Known-issue lookup (cost-opt #2, 2026-07-30): grep kb/incidents/ by keyword before
# dispatch — same rationale/caveats as ops_autofix.sh's identical wiring (see there): only
# shortcuts the search step, Wags still must verify a match actually applies.
KNOWN_ISSUE="$(python3 "$ROOT/bin/incident_lookup.py" "$LABEL" "$DETAILS" 2>/dev/null || true)"

# Commit-resolver hint (Pattern B lần 3, 2026-09-29): việc đã được SỬA và COMMIT rồi, chỉ thiếu
# event `answer` ⇒ checker §5 vẫn thấy câu hỏi treo và đốt trọn một vòng wags_autofix để đọc lại
# git log. `dispatch_question_hint.py` đã bịt nhánh DISPATCH; đây là nhánh COMMIT. GỢI Ý, không
# tự đóng; fail-open (script tự nuốt lỗi, `|| true` là chốt thứ hai).
# `timeout 25` như 2 call site của dispatch_question_hint (dispatch.sh:1612/:1732): lời gọi
# này nằm FOREGROUND, trước setsid ⇒ treo là giữ luôn caller cron (ops_health_check.sh).
COMMIT_HINT="$(timeout 25 python3 "$ROOT/bin/question_commit_hint.py" 2>/dev/null || true)"

# Pipeline chạy nền tách session (setsid) — caller (cron/Mike turn) không bị giữ; job
# board + bus vẫn theo dõi được từng bước (nguyên tắc MIKE.md §1: không canh foreground).
PIPELOG="$ROOT/logs/wags_pipeline_$(date -u +%Y%m%d_%H%M%S).log"
# Mốc THẬT trước khi dispatch (không phải "N giờ trước") — dùng cho has-event ở bước 1.5
# dưới, đúng nguyên tắc mike/kb/dispatch_output_contract.md (chống khớp nhầm finding cũ).
DISPATCH_START_ISO="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
setsid bash -c '
  ROOT="'"$ROOT"'"; LABEL='"$(printf %q "$LABEL")"'; DETAILS='"$(printf %q "$DETAILS")"'
  KNOWN_ISSUE='"$(printf %q "$KNOWN_ISSUE")"'
  COMMIT_HINT='"$(printf %q "$COMMIT_HINT")"'
  ARCH_TOPIC="'"$ARCH_TOPIC"'"; DISPATCH_START_ISO="'"$DISPATCH_START_ISO"'"
  _notify_arch() { "$ROOT/bin/notify_thread.sh" "$1" "$ARCH_TOPIC" >/dev/null 2>&1 || true; }

  # WAGS_POSTQ_BEGIN — ghi bus question, KHÔNG nuốt lỗi (marker cho selfcheck)
  # Đây là ĐƯỜNG ESCALATION DUY NHẤT của pipeline: checker ops_health_check §5 đọc BUS, nó
  # không đọc pipelog và không đọc Discord. Bản cũ dùng `>/dev/null 2>&1 || true` ⇒ nếu
  # append_event.sh hỏng (payload bị shell word-split — đã xảy ra THẬT 13 event/6 agent từ
  # 07-14, quota, disk đầy) thì vòng fix kết thúc IM LẶNG: Discord vẫn báo "cần người xem"
  # nhưng backlog câu hỏi TRỐNG, không ai theo dõi tiếp. Cùng phép sửa đã áp cho
  # check_report_cadence.sh (commit 2ce53d7a, RC_BASH_CLOSE_BEGIN).
  # Fail LOUD qua 3 chốt ĐỘC LẬP nhau (một chốt chết không kéo theo chốt kia):
  #   1. stderr → pipelog (cùng file log, đọc được sau);
  #   2. event `error` payload TỐI GIẢN — chính payload phức tạp mới hay chết vì word-split,
  #      nên đường tối giản còn cửa sống; nếu nó cũng chết thì nói thẳng "bus coi như chết";
  #   3. Discord — kênh KHÔNG đi qua bus, là cái duy nhất tới được người khi bus hỏng hẳn.
  _post_q() {   # $1=topic  $2=payload_json
    _rc=0
    "$ROOT/bin/append_event.sh" Wags question "$1" "$2" >/dev/null 2>&1 || _rc=$?
    [ "$_rc" = 0 ] && return 0
    echo "[wags-autofix] GHI BUS THAT BAI (exit=$_rc): question \"$1\" KHONG len duoc bus — escalation MAT, checker §5 se KHONG thay muc nay" >&2
    "$ROOT/bin/append_event.sh" Wags error "wags-autofix-bus-write-failed" \
      "{\"failed_topic\":\"$1\",\"exit\":\"$_rc\",\"label\":\"$LABEL\"}" >/dev/null 2>&1 \
      || echo "[wags-autofix] ca event error toi gian CUNG khong ghi duoc — bus coi nhu CHET" >&2
    _notify_arch "🔴 **[wags-autofix] KHÔNG ghi được question lên bus** (exit=$_rc, topic \"$1\") — vòng fix \"$LABEL\" kết thúc mà backlog câu hỏi KHÔNG có mục nào cho nó. ĐỪNG tin checker §5 cho ca này; theo dõi thủ công. Log: '"$PIPELOG"'"
    return "$_rc"
  }
  # WAGS_POSTQ_END

  # KHONG co _post_s / event `status` trong pipeline nay (arch-review coord-2026-08-18,
  # required_change #3). Event `status` la EVENT MO COI: khong checker nao doc no, nen mot
  # ket luan "con no arch-review, can nguoi xem" ghi bang `status` la ghi vao hu khong. MOI
  # ket luan can nguoi phai di duong _post_q voi tien to NAM TRONG WAGS_SELF_Q_PREFIXES
  # (bin/ops_health_check.sh) — the moi vua hien [WARN-ONLY] trong bao cao ops hang ngay
  # (nguoi thay), vua KHONG keo COORD_WARN dispatch lai chinh vong fix nay (khong tu nuoi).

  # 1) Wags fix (đồng bộ trong pipeline nền; timeout rộng vì job chẩn đoán sâu). Wags
  #    tự nhận context ops-mini qua chính agents/Wags/CLAUDE.md (cost-opt #1b,
  #    2026-07-17) — không cần cờ gì ở đây. BẮT BUỘC báo files_changed (mảng đường dẫn
  #    tương đối) trong payload finding — đây là
  #    input DUY NHẤT cho phân loại rủi ro ở bước 2 (không dựa vào Wags tự chấm "rủi ro
  #    thấp", tránh Wags tự miễn review cho chính nó — verify ARTIFACT, không tin
  #    self-report, cùng nguyên tắc đã áp dụng ở idempotency guard/ghost-order).
  #    NGUỒN CHUẨN TẮC cho ranh giới trong prompt "Quy trình" dưới = kb/ops_runbook.md §
  #    Nguyên tắc phân quyền tự sửa — domain ĐIỀU PHỐI (Wags, KHÁC bảng OPS/TRADING của
  #    ops_autofix.sh). Sửa ranh giới ở đó thì PHẢI sửa lại câu "(2) SỬA trong ranh giới"
  #    dưới cho khớp (khảo sát vận hành 2026-08-01).
  out="$("$ROOT/bin/dispatch.sh" Wags "NHIỆM VỤ WAGS-AUTOFIX (issue điều phối giữa agent, mandate 2026-07-07): '"'"'$LABEL'"'"'
CHI TIẾT: $DETAILS
${KNOWN_ISSUE:+
$KNOWN_ISSUE
}
${COMMIT_HINT:+
$COMMIT_HINT
}
Quy trình: (1) chẩn đoán từ artifact thật (jobs.sh list cột HB_AGE, trace.sh, bus, log) — đọc kb/ops_runbook.md + working memory của bạn trước (nếu có mục \"khớp từ khoá\" ở trên, tự xác nhận có thực sự cùng root cause không trước khi áp lại cách sửa cũ); (2) SỬA trong ranh giới: được sửa tooling điều phối (dispatch.sh/jobs.sh/mike_json.py/ops_autofix/wags_autofix/checker) sau khi test, TUYỆT ĐỐI không đụng trading (plan/executor/cron thực thi/trading_rules); (3) verify artifact sau sửa (chạy lại lệnh lỗi, xác nhận hết); (3b) COMMIT AN TOÀN: chạy git status TRƯỚC git add — CHỈ git add đúng các file bạn thực sự sửa (liệt kê tường minh), TUYỆT ĐỐI không git add -A / git add . ; và \`git add <files>\` CHƯA ĐỦ: index là TÀI SẢN DÙNG CHUNG của repo, phiên khác stage trước thì \`git commit\` cuốn cả phần của họ (sự cố thật 2026-09-29: commit a9c4a421 cuốn 2 file WIP của Taylor) ⇒ LUÔN commit bằng \`git commit -o <file1> <file2> -m ...\` (hoặc \`git commit <files>\`) để giới hạn phạm vi ở đúng file bạn liệt kê; có thể có phiên Wags/Mike KHÁC đang sửa file khác CÙNG LÚC, add rộng sẽ cuốn thay đổi CHƯA XONG của người khác vào commit của bạn (sự cố thật 2026-08-02: 2 job Wags cùng sửa ops_health_check.sh); tôi thấy file đã modify mà KHÔNG phải do bạn sửa, đừng add file đó, ghi rõ trong finding; (4) ghi bus finding topic bắt đầu bằng '"'"'wags-fix: $LABEL'"'"' kèm root_cause/fix/verify/commit + field \"files_changed\": [danh sách ĐẦY ĐỦ đường dẫn tương đối bạn đã sửa, vd [\"bin/dispatch.sh\",\"MIKE.md\"]] — field này quyết định fix có cần arch-reviewer audit đầy đủ hay không, KHÔNG được bỏ trống hay báo thiếu file." --timeout 1500 --retries 0 --model sonnet 2>&1)" && dispatch_rc=0 || dispatch_rc=$?
  echo "$out" >> "'"$PIPELOG"'"
  echo "[wags-autofix] dispatch Wags exit=$dispatch_rc" >> "'"$PIPELOG"'"

  # 1.5) Kiểm tường minh Wags có thật sự ghi finding "wags-fix: $LABEL" không (khảo sát vận
  #      hành 2026-08-01, xem mike/kb/dispatch_output_contract.md). wags_risk_tier.py bước 2
  #      dưới ĐÃ fail-safe về "high" khi không tìm thấy finding (đã verify code), nên gap
  #      thực tế nhỏ hơn khảo sát ban đầu nêu — nhưng check tường minh ở đây làm hợp đồng RÕ
  #      RÀNG thay vì dựa ngầm vào fail-safe của 1 script khác, và báo sớm hơn (ngay bước
  #      này) thay vì đợi hết cả chuỗi risk-tier + arch-review mới lộ ra là INCONCLUSIVE.
  #      PHẢI dùng has-event-PREFIX: prompt bước 1 yêu cầu topic "BẮT ĐẦU BẰNG wags-fix:
  #      $LABEL" và Wags luôn nối thêm mô tả tự do phía sau ("... — gate state_source báo
  #      động giả..."), nên has-event khớp TUYỆT ĐỐI không bao giờ trúng — bug thật, làm
  #      pipeline báo "Wags KHÔNG ghi finding" mỗi ngày suốt 08-04→08-11 dù finding có thật
  #      trên bus (kb/coding_guidelines.md §26).
  if ! python3 "$ROOT/bin/mike_json.py" has-event-prefix "$ROOT/bus" Wags "$DISPATCH_START_ISO" \
       "finding:wags-fix: $LABEL" >>"'"$PIPELOG"'" 2>&1; then
    # DỪNG HẲN khi dispatch CHẾT: không có finding + dispatch exit != 0 ⇒ agent sửa lỗi
    # CHƯA TỪNG CHẠY, nên KHÔNG có gì để arch-review. Trước bản này pipeline vẫn đi tiếp,
    # đốt một lượt arch-reviewer trên hư không, rồi kết quả rỗng rơi vào nhánh cuối và được
    # đóng gói thành question `wags-arch-review-inconclusive` — một cái tên nói rằng
    # ARCH-REVIEW không kết luận được, trong khi sự thật là DISPATCH chết.
    # CA THẬT 2026-08-13T01:20Z: logs/wags_pipeline_20260813_012008.log ghi "Failed to
    # authenticate: OAuth session expired" + "dispatch Wags kết thúc bất thường (exit=1)",
    # thế mà question treo 3 ngày lại mang nhãn arch-review — không ai đi gia hạn OAuth vì
    # không ai đọc được nguyên nhân từ cái nhãn. Đúng close-the-loop root-cause-B: MỘT LẦN
    # TRA CỨU THẤT BẠI ĐỘI LỐT MỘT KẾT LUẬN. Hai sự việc khác nhau ⇒ hai topic khác nhau.
    # dispatch_rc=0 mà vẫn không có finding thì GIỮ hành vi cũ (agent có chạy, chỉ lạc đề)
    # — nhánh đó fail-safe sang tier=high và vẫn đáng được arch-review.
    # WAGS_DISPATCH_DEAD_BEGIN  (marker cho bin/wags_dispatch_dead_selfcheck.py — nó TRÍCH
    # đúng khối này chạy trên stub, KHÔNG chép lại logic. Đổi/xoá marker ⇒ selfcheck FAIL.)
      # exit 5 KHONG phai chet. dispatch.sh dung ma nay cho DUY NHAT nhom "da len lich TU
      # RESUME": het usage window, fallback provider, va het turn budget (--max-turns). Ca
      # ba deu TU chay tiep va deu KHONG trip circuit breaker, nhung KHONG cung mot duong:
      # usage-limit + max-turns di qua bin/resume_pending.py, con provider-fallback thi
      # dispatch.sh spawn thang mot job --bg voi provider khac (khong qua pending_resumes).
      # Vi vay dung neo thong bao vao "qua bin/resume_pending.py" — sai 1/3 so ca.
      # Coi no la chet gay 2 hai:
      #   1. post question "agent sua loi CHUA CHAY" trong khi agent DANG chay tiep — dung
      #      hinh thai da cam nhieu lan: mot BIEU DIEN TUC THOI (luc quet chua xong) bi ghi
      #      thanh SU THAT BEN (that bai). Ca that 2026-08-18T00:29:30Z: job
      #      Wags_20260818_001950 het max-turns -> exit 5 -> question false-alarm, va chinh
      #      lan resume ke tiep phai bo cong don.
      #   2. `exit 0` ben duoi cat pipeline, nen khi ban resume ghi finding THAT thi khong
      #      con ai goi arch-reviewer. Khoang trong do co THAT va khong tu lanh => phai noi
      #      TO ra (question co tien to trong WAGS_SELF_Q_PREFIXES + Discord) chu khong duoc
      #      im lang. Va cau chu phai tach 2 ve: vong RETRY khong can nguoi, ARCH-REVIEW thi
      #      CAN — ban cu noi trong "khong can ai ra tay" cho ca hai ve la sai (rc #4).
      # Co y KHONG tu doi/cho resume o day: uu tien quan sat tu nhien hon tu dong phuc hoi.
      # KHONG duoc tin rieng con so 5. `dispatch_rc` la ma thoat cua CA LENH dispatch.sh, ma
      # 5 chi mang nghia "da len lich tu resume" khi chinh dispatch.sh di qua 1 trong 3 site
      # do; bat ky duong nao KHAC lam CLI/wrapper tra ve 5 (oauth het han, loi cau hinh, mot
      # nhanh tuong lai chon lai ma nay) se doi lot "dang tu chay tiep" va vong fix bien mat
      # im lang — dung ho "mot lan tra cuu that bai doi lot mot ket luan". Nen: doi chieu voi
      # NOI DUNG log. Ca 3 site exit 5 deu in mot dong NOTE rieng (bin/dispatch.sh ~1596-1610)
      # va `2>&1` o buoc 1 da gom stderr vao $out.
      # Regex phu CA 3 site, khong chi 2: site provider-fallback KHONG in "KHONG PHAI loi
      # task" lan "len lich resume" (no in "da fallback NGAY sang claude (job moi chay nen)"),
      # nen mau chi bat 2 cum kia se fail-closed OAN cho dung nhanh fallback. Giu ca ban co
      # dau lan ban ASCII: nguon in co dau, nhung log da tung di qua lop chuyen tu.
      # Fail-CLOSED co chu dich: khong khop => roi xuong nhanh `!= 0` ben duoi va thanh
      # question dispatch-failed. "Khong ro" phai nghieng ve escalation.
      _EXIT5_RESUME_RE="KHÔNG PHẢI lỗi task|KHONG PHAI loi task|lên lịch resume|len lich resume|Đã tự động lên lịch|Da tu dong len lich|fallback NGAY sang|scheduled.*resume"
      if [ "$dispatch_rc" = 5 ] && grep -qE "$_EXIT5_RESUME_RE" <<< "$out"; then
        _notify_arch "⏳ **[wags-autofix] $LABEL — dispatch.sh exit=5: DA LEN LICH TU RESUME / TU FALLBACK, khong phai that bai.** Vong retry tu chay tiep, khong can ai can thiep VAO VONG RETRY. Nhung pipeline dung tai day, nen ARCH-REVIEW cho vong fix do se KHONG tu chay — arch-review VAN LA VIEC CUA NGUOI: neu ban resume ghi finding cham file rui ro cao, phai goi arch-reviewer THU CONG. Da ghi question '"'"'wags-autofix-review-needed: $LABEL'"'"' de con no nay hien trong bao cao ops. Log: '"$PIPELOG"'"
        _post_q "wags-autofix-review-needed: $LABEL" \
          "{\"dispatch_exit\":\"5\",\"note\":\"da len lich tu resume/tu fallback (usage-limit / provider-fallback / max-turns) - KHONG phai that bai, vong retry tu chay khong can can thiep\",\"arch_review\":\"CON NO: se KHONG tu chay cho vong resume nay - arch-review van la viec cua nguoi, goi thu cong neu finding cham file rui ro cao\",\"pipelog\":\"'"$PIPELOG"'\"}"
        exit 0
      fi
      # exit 7 = CAU CHI VONG POLISH cua dispatch.sh (bin/dispatch_round_cap.py, 2026-10-05): chuoi
      # nhanh trong prompt da >=3 vong/24h toi Wags. Agent KHONG chet, KHONG chay — dispatch bi
      # CHAN co chu dich, can Mike/user override. Bao "DISPATCH CHET" la sai nguyen nhan (par.29).
      # Cung ky luat exit 5: KHONG tin rieng con so, doi chieu dong thong bao that trong $out;
      # khong khop => roi xuong nhanh != 0 (fail-closed ve escalation).
      if [ "$dispatch_rc" = 7 ] && grep -qE "cầu chì vòng polish|cau chi vong polish" <<< "$out"; then
        _chain="$(printf "%s" "$out" | grep -oE "chuỗi [^ ]+ đã có [0-9]+ vòng" | head -1 | tr -d "\042\047\134")"
        _notify_arch "⛔ **[wags-autofix] $LABEL — dispatch.sh exit=7: BỊ CẦU CHÌ VÒNG POLISH chặn, KHÔNG phải dispatch chết.** ${_chain:-（không trích được tên chuỗi, xem log）}. Wags chưa chạy. Cần Mike/user quyết: chuyển chế độ B, hoặc override từ phiên tương tác (DISPATCH_ROUND_CAP_OVERRIDE=1). Log: '"$PIPELOG"'"
        _post_q "wags-autofix-round-capped: $LABEL" \
          "{\"dispatch_exit\":\"7\",\"chain\":\"$_chain\",\"note\":\"bi cau chi vong polish chan (bin/dispatch_round_cap.py) - KHONG phai dispatch chet; can Mike/user quyet che do B hoac override tu phien tuong tac\",\"pipelog\":\"'"$PIPELOG"'\"}"
        exit 0
      fi
    if [ "$dispatch_rc" != 0 ]; then
      # tr dùng ESCAPE BÁT PHÂN \042 \047 \134 (nháy kép, nháy đơn, backslash) — CỐ Ý.
      # Khối này nằm trong chuỗi nháy đơn của setsid bash -c, nên MỘT dấu nháy đơn gõ
      # thẳng vào đây (kể cả trong comment) đóng luôn chuỗi và làm hỏng cả script — đã
      # cắn thật khi viết chính dòng này. Sạch quote là bắt buộc vì _err_tail được nội
      # suy vào payload JSON của _post_q.
      # `iconv -c` SAU `cut` là bắt buộc, không phải cho đẹp: locale máy là LANG="C"
      # (/etc/default/locale) nên `cut -c` đếm theo BYTE. Dòng lỗi thật của ca 08-13 dài
      # 383 byte (vuot 300) và có tiếng Việt — cắt ở byte 300 trúng giữa một ký tự 3 byte
      # là 2/3 khả năng. Byte hỏng đi lọt qua gate JSON (surrogateescape) và nằm VĨNH VIỄN
      # trong bus append-only, khiến load_jsonl chết cho mọi consumer của Wags.jsonl —
      # gồm chính đường escalation này. `iconv -c` vứt phần ký tự dở. Tầng chặn thứ hai
      # (cho caller chưa biết) nằm ở mike_json.py::_utf8_safe.
      _err_tail="$(printf "%s" "$out" | grep -iE "authenticat|expired|credential|quota|rate.?limit|usage limit|timeout|exit=" | tail -3 | tr -d "\042\047\134" | tr "\n" " " | cut -c1-300 | iconv -f utf-8 -t utf-8 -c)"
      _notify_arch "🔴 **[wags-autofix] DISPATCH CHẾT — chưa hề có bản vá nào cho '"'"'$LABEL'"'"'** (dispatch.sh exit=$dispatch_rc, Wags không ghi finding). Đây KHÔNG phải arch-review, KHÔNG phải fix bị bác: agent sửa lỗi chưa chạy được. Dấu vết: ${_err_tail:-（không trích được dòng lỗi, xem log）}. Bỏ qua arch-reviewer (không có gì để review). Log: '"$PIPELOG"'"
      _post_q "wags-autofix-dispatch-failed: $LABEL" \
        "{\"dispatch_exit\":\"$dispatch_rc\",\"wags_finding\":\"KHONG\",\"err_tail\":\"$_err_tail\",\"note\":\"agent sua loi CHUA CHAY - khong phai arch-review, khong phai fix bi bac\",\"pipelog\":\"'"$PIPELOG"'\"}"
      exit 0
    fi
    # WAGS_DISPATCH_DEAD_END
    _notify_arch "🟡 [wags-autofix] Wags KHÔNG ghi finding '"'"'wags-fix: $LABEL'"'"' sau dispatch (nhưng dispatch exit=0 — agent CÓ chạy, có thể lạc đề). Tiếp tục qua bước phân loại rủi ro (fail-safe mặc định high nếu không tìm thấy)."
  else
    # WAGS_DISPATCH_FAILED_CLOSE_BEGIN — vong fix SAU cua CUNG label da ghi finding THAT
    # => question "wags-autofix-dispatch-failed: $LABEL" cua vong TRUOC (dispatch chet vi
    # loi ha tang thoang qua: API 529 Overloaded, OAuth het han...) khong con dung nua:
    # da co ban va roi. Khong co duong tu dong thi muc pending do treo den khi roi khoi
    # cua so 48h, VA no tu chui vao danh sach pending cua chinh lan dispatch ke tiep —
    # vong lap tu nuoi, ca that 2026-09-22: job Wags_20260922_054509 nhan 3 question,
    # 1 trong do la loi 529 cua chinh vong truoc no. Dung luat kb/ops_runbook.md
    # "may hoi thi may tu dong": dong bang ARTIFACT (finding that tren bus sau moc
    # dispatch), khong phai self-report. close_bus_question.py idempotent (ALREADY_CLOSED
    # -> exit 0) nen vong nao khong co question treo cung khong sinh nhieu.
    _dfclose_rc=0
    python3 "$ROOT/bin/close_bus_question.py" "Wags/wags-autofix-dispatch-failed: $LABEL" \
      --resolution "vong wags-autofix sau cua CUNG label da chay duoc va ghi finding that - dispatch chet lan truoc la loi ha tang thoang qua, khong con can nguoi can thiep" \
      --evidence "bus finding prefix [wags-fix: $LABEL] co that sau moc $DISPATCH_START_ISO (mike_json.py has-event-prefix), pipelog '"$PIPELOG"'" \
      --actor Wags >>"'"$PIPELOG"'" 2>&1 || _dfclose_rc=$?
    if [ "$_dfclose_rc" != 0 ]; then
      echo "[wags-autofix] close_bus_question.py cho dispatch-failed $LABEL loi exit=$_dfclose_rc - KHONG nuot lang" >> "'"$PIPELOG"'"
      _notify_arch "🟠 **[wags-autofix] Đóng câu hỏi dispatch-failed '"'"'$LABEL'"'"' THẤT BẠI (exit=$_dfclose_rc)** — câu hỏi có thể VẪN PENDING dù vòng fix sau đã chạy xong. Xem log '"$PIPELOG"'."
    fi
    # WAGS_DISPATCH_FAILED_CLOSE_END
  fi

  # 2) Phân loại rủi ro (cost-opt #2, 2026-07-17): fix chỉ đụng path an toàn tuyệt đối
  #    (kb/docs, notify.sh, chính wags_autofix.sh/ops_autofix.sh/jobs.sh) -> bỏ qua
  #    arch-reviewer đắt tiền, chỉ log vào hàng đợi audit lấy mẫu. Bất kỳ gì khác
  #    (đặc biệt dispatch.sh/hooks — plumbing DÙNG CHUNG toàn team) -> vẫn bắt buộc như
  #    cũ. Fail-safe mặc định "high" nếu không phân loại được (xem wags_risk_tier.py).
  tier="$("$ROOT/bin/wags_risk_tier.py" "'"$ROOT"'/bus/inbox/Wags.jsonl" "wags-fix: $LABEL" "$DISPATCH_START_ISO" 2>>"'"$PIPELOG"'" || echo high)"

  if [ "$tier" = "low" ]; then
    mkdir -p "'"$ROOT"'/state/autofix"
    printf "%s\n" "{\"ts\":\"$(date -u +%Y-%m-%dT%H:%M:%SZ)\",\"label\":\"$LABEL\",\"topic\":\"wags-fix: $LABEL\"}" \
      >> "'"$ROOT"'/state/autofix/sample_queue.jsonl"
    _notify_arch "✅ **[wags-autofix] HOÀN TẤT issue '"'"'$LABEL'"'"'** (LOW-RISK — chỉ đụng docs/tooling tự chứa, bỏ qua arch-reviewer đầy đủ, đưa vào hàng đợi audit lấy mẫu). Wags đã tự verify. Chi tiết: bus finding '"'"'wags-fix: $LABEL'"'"'; log pipeline: '"$PIPELOG"'"
  else
  # arch-review finding vừa tạo — KHÔNG tail -1 mù: chọn dòng JSON cuối có key
  # "verdict" (chống output lạ chen vào stdout, vd {"status":"sent"} của notify)
  v="$("$ROOT/bin/wags_autofix.sh" --review-topic "wags-fix: $LABEL" "$DISPATCH_START_ISO" 2>>"'"$PIPELOG"'" | python3 -c "import json,sys
last={}
for ln in sys.stdin:
    ln=ln.strip()
    if not ln: continue
    try: o=json.loads(ln)
    except Exception: continue
    if isinstance(o,dict) and \"verdict\" in o: last=o
print(json.dumps(last, ensure_ascii=False))")"
  verdict="$(printf "%s" "$v" | python3 -c "import json,sys
try: print(json.load(sys.stdin).get(\"verdict\",\"?\"))
except Exception: print(\"?\")")"
  summary="$(printf "%s" "$v" | python3 -c "import json,sys
try: print(json.load(sys.stdin).get(\"summary\",\"\"))
except Exception: print(\"\")")"

  # WAGS_VERDICT_RECONCILE_BEGIN  (marker cho bin/wags_bus_verdict_selfcheck.py — nó TRÍCH đúng
  # khối này ra chạy trên bus giả, KHÔNG copy lại thuật toán. Đổi/xoá marker ⇒ selfcheck FAIL
  # ngay chứ không im lặng bỏ qua bất biến "chỉ nâng, không hạ".)
  # 2b) BẰNG CHỨNG TRƯỚC KHI BÁO ĐỘNG (2026-08-11, skill close-the-loop): verdict ở trên đọc
  #     từ STDOUT của pipe — kênh đã bị nhiễu thật 2 lần (2026-07-08 notify in {"status":
  #     "sent"} vào stdout -> 2 question wags-fix-not-confirmed GIẢ; 2026-07-22T05:55Z
  #     INCONCLUSIVE, 8 ngày sau đóng lại là FALSE_ALARM khi đọc log arch_review thật).
  #     _arch_review ghi verdict lên bus deterministic (ngoài agent) — đó mới là ARTIFACT.
  #     Chỉ dùng bus để NÂNG lên CONFIRMED khi stdout hỏng; không bao giờ dùng để hạ xuống
  #     (bus im lặng = không có bằng chứng, giữ nguyên đường báo động).
  verdict_stdout="$verdict"
  bus_verdict="$("$ROOT/bin/wags_bus_verdict.py" "$ROOT/bus/inbox/arch-reviewer.jsonl" \
      "ARCH-REVIEW: wags-fix: $LABEL" "$DISPATCH_START_ISO" 2>>"'"$PIPELOG"'" || true)"
  if [ "$verdict" != "CONFIRMED" ] && [ "$bus_verdict" = "CONFIRMED" ]; then
    echo "[wags-autofix] verdict stdout=$verdict_stdout NHUNG bus verification=CONFIRMED -> theo bus (artifact)" >> "'"$PIPELOG"'"
    verdict="CONFIRMED"
    summary="$summary [verdict lay tu bus verification arch-reviewer; stdout pipeline cho: $verdict_stdout]"
  fi

  # 2c) CHIỀU NGƯỢC LẠI — stdout=CONFIRMED nhưng bus verification nói KHÁC (2026-08-12,
  #     arch-reviewer required_change #3). Luật "chỉ nâng, không hạ" ở 2b cố ý canh MỘT chiều,
  #     nên trước bản này ca đó rơi thẳng vào nhánh CONFIRMED và báo ✅ HOÀN TẤT trong IM LẶNG
  #     — vứt mất tín hiệu duy nhất cho thấy 2 nguồn lệch nhau. Lệch là BẤT THƯỜNG THẬT chứ
  #     không phải nhiễu bình thường: _arch_review() ghi CÙNG một $verdict_json ra stdout LẪN
  #     bus, nên 2 giá trị khác nhau chỉ có thể do (a) stdout bị nhiễu ở downstream, hoặc
  #     (b) bus dính verification của một review KHÁC khớp cùng tiền tố "ARCH-REVIEW: wags-fix:
  #     $LABEL" (wags_bus_verdict lấy latest-wins, tiền tố không phải khớp tuyệt đối).
  #     KHÔNG tự hạ verdict (giữ nguyên bất biến 2b — bus không được dùng để bác fix), nhưng
  #     PHẢI nói ra: đổi ✅ thành 🟠 + gắn cảnh báo vào chính tin báo, và ghi pipelog.
  verdict_disagree=""
  if [ "$verdict_stdout" = "CONFIRMED" ] && [ -n "$bus_verdict" ] && [ "$bus_verdict" != "CONFIRMED" ]; then
    echo "[wags-autofix] BAT DONG 2 NGUON: stdout=CONFIRMED nhung bus verification=$bus_verdict -> KHONG tu ha verdict, nhung canh bao de nguoi doi chieu" >> "'"$PIPELOG"'"
    verdict_disagree=" ⚠️ **2 NGUỒN BẤT ĐỒNG — ĐỪNG coi là đã xong khi chưa đối chiếu**: stdout pipeline=CONFIRMED nhưng bus verification=**$bus_verdict**. Cả hai lẽ ra cùng một verdict_json; lệch nghĩa là stdout bị nhiễu HOẶC bus khớp nhầm verification của review khác. Đọc bus verification '"'"'ARCH-REVIEW: wags-fix: $LABEL'"'"' + log trước khi tin."
  fi
  # WAGS_VERDICT_RECONCILE_END

  # 3) báo cáo hoàn tất vào topic architecture (user yêu cầu: báo khi issue hoàn tất)

  # WAGS_ROUND2_CLOSE_BEGIN (marker cho bin/wags_arch_review_round2_selfcheck.py — TRÍCH,
  # không copy. Đổi/xoá marker ⇒ selfcheck FAIL ngay.)
  # Đóng câu hỏi round-2-unresolved bằng BẰNG CHỨNG THẬT, không phải self-report (arch-review
  # coord-2026-09-19 round-2 audit, required_change #2/#3): gate PHẢI là `$bus_verdict`
  # (đọc thẳng từ bus/inbox/arch-reviewer.jsonl qua wags_bus_verdict.py), KHÔNG phải
  # `$verdict` (stdout đã hoà giải) — bất biến "chỉ NÂNG, không HẠ" ở WAGS_VERDICT_RECONCILE
  # phía trên cố ý GIỮ verdict=CONFIRMED ngay cả khi bus nói NEEDS_CHANGES/REFUTED
  # (xem $verdict_disagree), nên dùng $verdict ở đây sẽ đóng câu hỏi "không được tự đóng
  # bằng self-report" bằng đúng loại self-report nó được sinh ra để chặn. $bus_verdict rỗng
  # (bus im lặng, không tìm thấy verification) cũng KHÔNG được đóng — không có bằng chứng
  # không phải bằng chứng ngược.
  if [ "$bus_verdict" = "CONFIRMED" ]; then
    _r2close_rc=0
    python3 "$ROOT/bin/close_bus_question.py" "Wags/wags-arch-review-round2-unresolved: $LABEL" \
      --resolution "bus verification THAT cua arch-reviewer (topic ARCH-REVIEW: wags-fix: $LABEL) = CONFIRMED - fix da duoc xac nhan bang artifact, khong phai Wags tu dong" \
      --evidence "bus_verdict=CONFIRMED doc tu bus/inbox/arch-reviewer.jsonl (khong phai stdout pipeline), finding wags-fix: $LABEL, pipelog '"$PIPELOG"'" \
      --actor Wags >>"'"$PIPELOG"'" 2>&1 || _r2close_rc=$?
    if [ "$_r2close_rc" != 0 ]; then
      echo "[wags-autofix] close_bus_question.py cho round2-unresolved $LABEL loi exit=$_r2close_rc — xem pipelog, KHONG nuot lang" >> "'"$PIPELOG"'"
      _notify_arch "🟠 **[wags-autofix] Đóng câu hỏi round2-unresolved '"'"'$LABEL'"'"' THẤT BẠI (exit=$_r2close_rc)** — có thể đang BLOCKED bởi rollup hoặc ghi bus không sạch; câu hỏi có thể VẪN PENDING dù bus_verdict=CONFIRMED. Xem log '"$PIPELOG"'."
    fi
  fi
  # WAGS_ROUND2_CLOSE_END

  if [ "$verdict" = "CONFIRMED" ] && [ -n "$verdict_disagree" ]; then
    _notify_arch "🟠 **[wags-autofix] Issue '"'"'$LABEL'"'"': CONFIRMED nhưng 2 nguồn LỆCH NHAU** — Wags đã sửa, verdict đọc được: **CONFIRMED** ($summary).$verdict_disagree Log pipeline: '"$PIPELOG"'"
  elif [ "$verdict" = "CONFIRMED" ]; then
    _notify_arch "✅ **[wags-autofix] HOÀN TẤT issue '"'"'$LABEL'"'"'** — Wags đã sửa, arch-reviewer audit: **CONFIRMED** ($summary). Chi tiết: bus finding '"'"'wags-fix: $LABEL'"'"' + verification cùng trace; log pipeline: '"$PIPELOG"'"
  elif [ "$verdict" = "NEEDS_CHANGES" ] || [ "$verdict" = "REFUTED" ]; then
    _notify_arch "⚠️ **[wags-autofix] Issue '"'"'$LABEL'"'"' CẦN NGƯỜI XEM** — arch-reviewer verdict: **$verdict** ($summary). Fix của Wags KHÔNG được tự coi là xong; xem bus verification + log '"$PIPELOG"'."
    _post_q "wags-fix-not-confirmed: $LABEL" \
      "{\"verdict\":\"$verdict\",\"pipelog\":\"'"$PIPELOG"'\"}"
  else
    # "Không tra ra phán quyết" ≠ "phán quyết là bác fix" — 2 việc KHÁC HẲN nhau, phải ra 2
    # tín hiệu khác nhau (skill close-the-loop root-cause-B #2). Gộp chung chính là thứ làm
    # cả tuần 08-04→08-11 ai đọc cũng tưởng fix bị bác trong khi chuỗi kiểm chứng chỉ đơn
    # giản là không chạy được. Kèm luôn bằng chứng rẻ nhất phân biệt được 2 nhánh: finding
    # của Wags có thật trên bus hay không.
    _fnd="CÓ finding của Wags trên bus"
    python3 "$ROOT/bin/mike_json.py" has-event-prefix "$ROOT/bus" Wags "$DISPATCH_START_ISO" \
      "finding:wags-fix: $LABEL" >/dev/null 2>&1 || _fnd="KHÔNG tìm thấy finding của Wags"
    _notify_arch "🟠 **[wags-autofix] Issue '"'"'$LABEL'"'"': chuỗi KIỂM CHỨNG không ra phán quyết** (verdict=$verdict — **KHÔNG phải arch-reviewer bác fix**). $_fnd. Đây là lỗi tooling của chính pipeline, không phải kết luận về bản vá: $summary. Log: '"$PIPELOG"'"
    _post_q "wags-arch-review-inconclusive: $LABEL" \
      "{\"verdict\":\"$verdict\",\"verdict_stdout\":\"$verdict_stdout\",\"bus_verdict\":\"$bus_verdict\",\"wags_finding\":\"$_fnd\",\"note\":\"chuoi kiem chung KHONG ra phan quyet — KHONG phai arch-reviewer bac fix\",\"pipelog\":\"'"$PIPELOG"'\"}"
  fi

  # WAGS_ROUND2_ESCALATE_BEGIN (marker cho bin/wags_arch_review_round2_selfcheck.py — nó
  # TRÍCH đúng khối này ra chạy trên bus giả, KHÔNG copy thuật toán. Đổi/xoá marker ⇒
  # selfcheck FAIL ngay thay vì im lặng bỏ qua.)
  # Round-2-liên-tiếp escalation (user mandate 2026-09-19, retro-2026-09-17 +
  # retro-2026-09-18): 2 verdict NEEDS_CHANGES/REFUTED LIÊN TIẾP cùng topic trong ≤24h là
  # tín hiệu mạnh RIÊNG NÓ — không đợi checker aged-question 48h của ops_health_check mới
  # phát hiện (đó là lý do câu hỏi round-2 của coord-2026-09-17 treo ~43h không ai biết:
  # Wags tự đóng câu hỏi round-1 bằng self-report rồi coi như xong). Đọc THẲNG
  # bus/inbox/arch-reviewer.jsonl (nguồn thật, không đoán từ stdout pipeline — cùng
  # nguyên tắc verify-artifact-not-self-report đã áp cho wags_bus_verdict.py). Đặt SAU chuỗi
  # if/elif/else verdict ở trên (không lồng vào nhánh NEEDS_CHANGES) để không xáo thứ tự 4
  # call site _post_q đã có — wags_autofix_postq_selfcheck.py khớp theo TOPIC qua site_of(), không theo vị trí.
  if [ "$verdict" = "NEEDS_CHANGES" ] || [ "$verdict" = "REFUTED" ]; then
    _r2_prefix="ARCH-REVIEW: wags-fix: $LABEL"
    _r2_now_iso="$(date -u +%Y-%m-%dT%H:%M:%SZ)"
    _r2="$(python3 "$ROOT/bin/wags_arch_review_round2.py" "$ROOT/bus/inbox/arch-reviewer.jsonl" "$_r2_prefix" 24 "$_r2_now_iso" 2>>"'"$PIPELOG"'")"
    _r2_escalate="$(printf "%s" "$_r2" | python3 -c "import json,sys
try:
    o = json.load(sys.stdin)
    print(bool(o.get(\"escalate\")))
except Exception:
    print(\"false\")" 2>/dev/null || echo "false")"
    if [ "$_r2_escalate" = "True" ]; then
      _r2_topic="wags-arch-review-round2-unresolved: $LABEL"
      if python3 "$ROOT/bin/wags_bus_question_pending.py" "$ROOT" Wags "$_r2_topic" >>"'"$PIPELOG"'" 2>&1; then
        echo "[wags-autofix] round-2 escalate $_r2_topic dang PENDING tu truoc - khong mo trung" >> "'"$PIPELOG"'"
      else
        _notify_arch "🔴 **[wags-autofix] '"'"'$LABEL'"'"' — arch-review NEEDS_CHANGES/REFUTED 2+ VÒNG LIÊN TIẾP trong ≤24h.** Đây KHÔNG phải câu hỏi round-1 thường — escalate RIÊNG cho Mike/user, KHÔNG đợi Wags tự trả lời lần nữa. Chi tiết vòng: $_r2"
        _post_q "$_r2_topic" \
          "{\"label\":\"$LABEL\",\"note\":\"arch-review NEEDS_CHANGES/REFUTED 2+ vong lien tiep cung topic trong <=24h - CAN NGUOI XU LY THAT, khong phai Wags tu dong bang self-report. Chi dong khi (a) user/Mike quyet qua close_bus_question.py, hoac (b) vong tiep theo cua chinh topic nay tra CONFIRMED (wags_autofix.sh tu doi chieu va tu dong).\",\"detail\":$_r2,\"pipelog\":\"'"$PIPELOG"'\"}"
      fi
    fi
  fi
  # WAGS_ROUND2_ESCALATE_END
  fi
' >> "$PIPELOG" 2>&1 < /dev/null &

echo "[wags_autofix] pipeline launched for '$LABEL' (log: $PIPELOG)"
