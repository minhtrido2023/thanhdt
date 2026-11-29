#!/usr/bin/env bash
# Selfcheck: second-chance của send_plan_report.sh so hash LỆNH (orders_md5), không so md5 cả file.
# Ca thật: retro 26/11 #5 — lượt 21:45 ghi lại khối merge_park/park_trim/jit/inject ⇒ md5 file đổi
# ⇒ gửi lại "cần duyệt lại" dù 4 lệnh y nguyên. Extract-and-test (không chạy script thật: phần sau
# của nó chạm signal_holds/DNSE/Discord). Fixture = bản plan THẬT 27/11 chép vào mktemp -d.
# Checklist guard (~/.claude/agents/arch-reviewer.md): ca nội dung KHÔNG đổi, ca VỪA có sự kiện
# (lệnh đổi thật), ca marker cũ (chuyển giao).
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="$HERE/send_plan_report.sh"
FIX="${PLAN_FIXTURE:-$HERE/fixtures/send_plan_report_plan_SpaceX_2026-11-27.json}"   # bản plan THẬT 27/11 (chép từ data/trade_plans/*.bak_20261127_preapprove)
blk="$(awk '/^plan_content_hash\(\) \{/{p=1} p{print} p&&/^  PLAN_CHANGED_AFTER_SEND=1$/{q=1;next} q&&/^fi$/{exit}' "$SRC")"
[ -n "$blk" ] || { echo "FAIL không extract được khối hash/second-chance từ $SRC"; exit 1; }
[ -f "$FIX" ] || { echo "FAIL thiếu fixture $FIX"; exit 1; }
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
pass=0; fail=0
ck(){ if [ "$2" = "$3" ]; then pass=$((pass+1)); echo "  ok   $1"; else fail=$((fail+1)); echo "  FAIL $1 (muốn '$3', được '$2')"; fi; }

# run <plan_file> <marker_file> → in NOOP hoặc CHANGED
run(){ ( ACCOUNT=SpaceX EXPECTED_DATE=2026-11-27 MARKER_DIR="$T/m" SECOND_CHANCE=1 NOW_ICT="23:00 ICT"
         PLAN_FILE="$1"; eval "$blk"; [ "$MARKER_FILE" = "$2" ] || echo "BADMARKER"
         echo "CHANGED=$PLAN_CHANGED_AFTER_SEND" ) | grep -oE "NO-OP|CHANGED=1|BADMARKER" | head -1; }
mkdir -p "$T/m"; MK="$T/m/SpaceX_2026-11-27.json"
P="$T/plan.json"; cp "$FIX" "$P"
# marker như lúc gửi 21:00 (bản mới: có orders_md5)
hashes="$( ACCOUNT=SpaceX EXPECTED_DATE=2026-11-27 MARKER_DIR="$T/m" SECOND_CHANCE=0 PLAN_FILE="$P"
            eval "$blk"; echo "$CUR_HASH $CUR_ORD_HASH" )"
read -r H_C H_O <<<"$hashes"
ck "fixture có hash cả 2 loại" "$([ -n "$H_C" ] && [ -n "$H_O" ] && echo y)" y
printf '{"content_md5":"%s","orders_md5":"%s","sent_at":"2026-11-26 21:00 ICT"}' "$H_C" "$H_O" >"$MK"

ck "1 không đổi gì ⇒ NO-OP" "$(run "$P" "$MK")" NO-OP
python3 - "$P" <<'PY'
import json,sys; p=json.load(open(sys.argv[1]))
p["merge_park_orders"]["warnings"].append("21:45 rerun"); p["park_trim_proposal"]["cash_total_vnd"]=123.0
p["discretionary_inject_notes"][0]["at"]="2026-11-26T21:45:01+07:00"
json.dump(p,open(sys.argv[1],"w"),ensure_ascii=False)
PY
ck "2 ca THẬT 26/11: chỉ khối merge/park/inject đổi, lệnh y nguyên ⇒ NO-OP" "$(run "$P" "$MK")" NO-OP
# consumer: probe plan-t1 so content_md5 ⇒ NO-OP phải làm mới content_md5, giữ sent_at + mtime
H_C2="$( ACCOUNT=SpaceX EXPECTED_DATE=2026-11-27 MARKER_DIR="$T/m" SECOND_CHANCE=0 PLAN_FILE="$P" eval "$blk"; echo "$CUR_HASH" )"
ck "2b NO-OP làm mới content_md5 trong marker = md5 plan hiện tại" "$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["content_md5"])' "$MK")" "$H_C2"
ck "2c giữ sent_at + orders_md5" "$(python3 -c 'import json,sys;m=json.load(open(sys.argv[1]));print(m["sent_at"],m["orders_md5"])' "$MK")" "2026-11-26 21:00 ICT $H_O"
touch -d '2026-11-26 21:00' "$MK"; run "$P" "$MK" >/dev/null
ck "2d NO-OP lần nữa (đã khớp) ⇒ mtime marker giữ nguyên" "$(date -r "$MK" +%F' '%H:%M)" "2026-11-26 21:00"
python3 - "$P" <<'PY'
import json,sys; p=json.load(open(sys.argv[1])); p["merge_park_orders"]["warnings"].append("23:30 rerun"); json.dump(p,open(sys.argv[1],"w"),ensure_ascii=False)
PY
run "$P" "$MK" >/dev/null
ck "2e NO-OP có làm mới md5 ⇒ mtime marker vẫn giữ nguyên" "$(date -r "$MK" +%F' '%H:%M)" "2026-11-26 21:00"
python3 - "$P" <<'PY'
import json,sys; p=json.load(open(sys.argv[1])); p["approved_by"]="user"; json.dump(p,open(sys.argv[1],"w"))
PY
ck "3 user duyệt (approved_by) ⇒ NO-OP" "$(run "$P" "$MK")" NO-OP
python3 - "$P" <<'PY'
import json,sys; p=json.load(open(sys.argv[1])); p["orders"][0]["qty"]=int(p["orders"][0]["qty"])+100; json.dump(p,open(sys.argv[1],"w"))
PY
ck "4 VỪA có sự kiện: qty 1 lệnh đổi ⇒ gửi lại (CHANGED)" "$(run "$P" "$MK")" CHANGED=1
cp "$FIX" "$P"; python3 - "$P" <<'PY'
import json,sys; p=json.load(open(sys.argv[1])); p["deferred_orders"].append({"ticker":"XXX"}); json.dump(p,open(sys.argv[1],"w"))
PY
ck "5 deferred_orders đổi ⇒ CHANGED" "$(run "$P" "$MK")" CHANGED=1
cp "$FIX" "$P"; python3 - "$P" <<'PY'
import json,sys; p=json.load(open(sys.argv[1])); p["orders"]=p["orders"][:-1]; json.dump(p,open(sys.argv[1],"w"))
PY
ck "6 bớt 1 lệnh ⇒ CHANGED" "$(run "$P" "$MK")" CHANGED=1
# marker CŨ (trước bản vá, chỉ content_md5) — đêm chuyển giao
cp "$FIX" "$P"; printf '{"content_md5":"%s","sent_at":"2026-11-27 21:00 ICT"}' "$H_C" >"$MK"
ck "7 marker cũ + file y nguyên ⇒ NO-OP (không gửi lại hàng loạt đêm chuyển giao)" "$(run "$P" "$MK")" NO-OP
python3 - "$P" <<'PY'
import json,sys; p=json.load(open(sys.argv[1])); p["merge_park_orders"]["n_generated"]=9; json.dump(p,open(sys.argv[1],"w"))
PY
ck "8 marker cũ + file đổi ⇒ CHANGED (đường cũ, bảo thủ)" "$(run "$P" "$MK")" CHANGED=1
# plan hỏng/không có orders ⇒ hash rỗng ⇒ không được NO-OP nhờ orders
printf '{"content_md5":"x","orders_md5":"%s"}' "$H_O" >"$MK"; echo '{"account":"SpaceX"}' >"$P"
ck "9 plan mất danh sách lệnh ⇒ CHANGED" "$(run "$P" "$MK")" CHANGED=1
# 10 (arch-review 29/11): ESCALATE ⇒ gỡ orders_md5 ⇒ plan dựng lại CÙNG lệnh (created_at mới) ⇒
# second-chance PHẢI gửi lại để ghi marker mới cho probe plan-t1 (consumer của marker).
cp "$FIX" "$P"; printf '{"content_md5":"%s","orders_md5":"%s","sent_at":"2026-11-26 21:00 ICT"}' "$H_C" "$H_O" >"$MK"
( ACCOUNT=SpaceX EXPECTED_DATE=2026-11-27 MARKER_DIR="$T/m" SECOND_CHANCE=0 PLAN_FILE="$P"
  eval "$blk"; invalidate_marker_orders_hash "$MARKER_FILE" )
ck "10a ESCALATE gỡ orders_md5 khỏi marker" "$(python3 -c 'import json,sys; print("orders_md5" in json.load(open(sys.argv[1])))' "$MK")" False
python3 - "$P" <<'PY'
import json,sys; p=json.load(open(sys.argv[1])); p["created_at"]="2026-11-26T23:40:00+07:00"; json.dump(p,open(sys.argv[1],"w"))
PY
ck "10b dựng lại cùng lệnh sau ESCALATE ⇒ GỬI LẠI (không NO-OP), marker được làm mới" "$(run "$P" "$MK")" CHANGED=1
# 11 end-to-end consumer THẬT: ESCALATE mở câu hỏi 22:30 → recover-send 22:40 ghi marker → catchup
# 23:30 ghi lại khối merge_park (lệnh y nguyên) → second-chance NO-OP ⇒ probe plan-t1 phải rc=0.
GBQ="$HERE/gate_block_question.py"
PD="$T/plans"; mkdir -p "$PD"; P2="$PD/plan_SpaceX_2026-11-27.json"; cp "$FIX" "$P2"
read -r H_C3 H_O3 <<<"$( ACCOUNT=SpaceX EXPECTED_DATE=2026-11-27 MARKER_DIR="$T/m" SECOND_CHANCE=0 PLAN_FILE="$P2" eval "$blk"; echo "$CUR_HASH $CUR_ORD_HASH" )"
printf '{"content_md5":"%s","orders_md5":"%s","mode":"second-chance","sent_at":"2026-11-26 22:40 ICT"}' "$H_C3" "$H_O3" >"$MK"
TZ=Asia/Ho_Chi_Minh touch -d '2026-11-26 22:40' "$MK"
python3 - "$P2" <<'PY'
import json,sys; p=json.load(open(sys.argv[1])); p["merge_park_orders"]["warnings"].append("23:30 catchup"); json.dump(p,open(sys.argv[1],"w"),ensure_ascii=False)
PY
ck "11a catchup sau recover-send, lệnh y nguyên ⇒ NO-OP" "$(run "$P2" "$MK")" NO-OP
python3 "$GBQ" probe plan-t1 --account SpaceX --date 2026-11-27 --since "2026-11-26 22:30" --marker-dir "$T/m" --plan-dir "$PD" >"$T/probe.out" 2>&1; prc=$?
ck "11b probe plan-t1 THẬT sau NO-OP ⇒ rc=0 (câu hỏi đóng được)" "$prc" 0
[ "$prc" = 0 ] || sed 's/^/       /' "$T/probe.out"
echo; echo "$pass/$((pass+fail)) PASS"; [ "$fail" = 0 ]
