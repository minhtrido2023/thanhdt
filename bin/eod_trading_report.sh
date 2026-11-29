#!/usr/bin/env bash
# eod_trading_report.sh [--account LABEL] [--date YYYY-MM-DD]
# Báo cáo tổng kết giao dịch cuối ngày: số lệnh, mua/bán, giá khớp TB, tổng giá trị.
# Đọc plan (ticker/side/ref_price) + state.json (giá khớp thực từng child order).
# Schedule: 19:10 ICT trading days (cron: 10 12 * * 1-5), sau publish DT5G 19:00 để regime là hôm nay; phiên chiều đóng ~14:50.
set -uo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WC_ROOT="$(cd "$ROOT/.." && pwd)"
# Cron không thừa hưởng PATH/CLOUDSDK_CONFIG của shell login. Thiếu env này làm
# BQ query trong report_return_gate fallback sang bq-reader và fail invalid_scope,
# khiến mọi EOD full-return chỉ gửi được account HOLD (skip gate).
if [ -f "$WC_ROOT/wc_env.sh" ]; then
  # shellcheck source=/dev/null
  source "$WC_ROOT/wc_env.sh"
fi

# Sổ nhớ truy vấn BQ của RIÊNG lượt chạy này (K1, 2026-10-10). Báo cáo ngày nay LẤY tỉ suất
# từng mã từ công cụ §21 (portfolio_status.py → report_return_gate.position_returns), rồi cổng
# giao hàng gọi lại CÙNG công cụ để kiểm: hai tiến trình, cùng ~29 truy vấn `bq` (~105s/lượt).
# Đặt biến này thì lượt thứ hai đọc lại kết quả của lượt đầu (dividend_adjusted_return._bq).
# Thư mục tạm riêng từng lượt, xoá khi thoát ⇒ không sống qua lượt chạy; backstop
# check_report_cadence.sh và báo cáo tuần/tháng KHÔNG đặt biến nên luôn hỏi BQ. mktemp lỗi ⇒
# không đặt biến ⇒ chỉ chậm hơn, không sai.
# EOD_MEMO_BEGIN — trích bởi eod_trading_report_account_filter_selfcheck.py (chạy NGUYÊN khối này
# rồi chạy đoạn python REPORT= trong cùng tiến trình bash). Đổi tên/di chuyển marker ⇒ FATAL.
# `trap … EXIT` không chạy khi bị SIGKILL (timeout cứng của cron/dispatcher) ⇒ thư mục của lượt
# bị giết nằm lại mãi. Dọn cái CŨ HƠN 1 NGÀY của chính user này ở đầu mỗi lượt; cái mới hơn có
# thể là của lượt tài khoản kia đang chạy song song ⇒ không đụng.
find "${TMPDIR:-/tmp}" -maxdepth 1 -type d -name 'eod_bq_memo.*' -user "$(id -u)" -mmin +1440 \
  -exec rm -rf {} + 2>/dev/null || true
if [ -z "${DAR_BQ_MEMO_DIR:-}" ] && _eod_memo="$(mktemp -d "${TMPDIR:-/tmp}/eod_bq_memo.XXXXXX")"; then
  export DAR_BQ_MEMO_DIR="$_eod_memo"
  trap 'rm -rf "$_eod_memo"' EXIT
fi
# EOD_MEMO_END

ACCOUNT="SpaceX"
PLAN_DATE="$(TZ='Asia/Ho_Chi_Minh' date +%Y-%m-%d)"
while [[ $# -gt 0 ]]; do
  case "$1" in
    --account) ACCOUNT="$2"; shift 2 ;;
    --date)    PLAN_DATE="$2"; shift 2 ;;
    *) echo "Unknown arg: $1" >&2; exit 1 ;;
  esac
done

# Guard ngày-không-giao-dịch (thêm 2026-08-23, ca thật: ai đó chạy tay script này một Chủ Nhật,
# in ra "KHÔNG TÌM THẤY plan — có thể lỗi DollarBill" — cảnh báo VÔ NGHĨA vì DollarBill/bot
# KHÔNG BAO GIỜ chạy cuối tuần/ngày lễ theo thiết kế (cron eod `1-5`, DollarBill cron cũng vậy).
# Cron thật (`10 12 * * 1-5`) đã tự chặn đúng — guard này chỉ bắt trường hợp CHẠY TAY/thủ công
# nhắm nhầm ngày. Không gửi Discord/email, không tạo report rác — chỉ log rồi thoát êm.
if _wd_holiday_check="$(cd "$WC_ROOT" && python3 -c "
import sys, datetime as dt
sys.path.insert(0, '.')
from trading_bot.vn_market import is_holiday
d = dt.date.fromisoformat('$PLAN_DATE')
print('1' if d.weekday() >= 5 or is_holiday(d) else '0')
" 2>/dev/null)"; then
  if [ "$_wd_holiday_check" = "1" ]; then
    echo "eod_trading_report.sh: $PLAN_DATE không phải phiên giao dịch (cuối tuần/ngày lễ) — bỏ qua, không gửi Discord/email. Có thể do chạy tay nhầm ngày; cron thật ('10 12 * * 1-5') không bao giờ gọi script này vào ngày này." >&2
    exit 0
  fi
fi
# python3/vn_market import lỗi (ImportError, cú pháp ngày sai...) → $_wd_holiday_check rỗng,
# KHÔNG chặn — fail-open để không biến 1 lỗi import thành báo cáo EOD ngày thường bị nuốt câm.

TRADING_REPORT_THREAD="trading_report"   # tên trong kb/discord_channels.json (đổi từ Trading Daily 2026-07-03, theo yêu cầu user)

# Dashboard "độ phù hợp chiến lược" đi KÈM email daily (user chọn 2026-10-11 22:10 ICT). Từ khi có
# tầng 3 (drawdown thật TỪNG tài khoản, 2026-10-12) trang KHÔNG còn là tài liệu cấp thị trường: ô
# drawdown đọc nav_history của từng account, mà dòng NAV hôm nay của account chỉ có SAU bước
# _nav_section của CHÍNH lượt chạy account đó (thứ tự cron: ZaloPay rồi SpaceX). Vì vậy trang được
# SINH LẠI ở MỖI lượt account, ngay trong _deliver_eod (tức sau _nav_section ở các nhánh có chụp
# NAV) — không dùng lại file của lượt trước. Nhánh thoát sớm không chụp NAV (không plan / không
# state) vẫn sinh trang: ô drawdown của account chưa có NAV hôm nay tự gắn CŨ (dashboard so với
# mốc 19:10 ICT). Đây là phần THÊM ngoài artifact được gate — hàm này không bao giờ
# trả lỗi và không chặn email: sinh lỗi/quá giờ ⇒ email vẫn đi, thân thêm MỘT dòng mang lỗi thật
# (§29), KHÔNG kèm file của lượt trước. Chỉ sinh khi $PLAN_DATE là hôm nay (ICT): dashboard đọc dữ
# liệu "hiện tại", sinh cho ngày cũ sẽ ra số sai ngày — ngày cũ có sẵn file thì kèm, không có thì
# gửi không kèm.
# Kết quả để ở mảng STRATEGY_FIT_ARGS (tham số chuyển cho report_delivery_gate.py).
# STRATEGY_FIT_BEGIN — trích bởi strategy_fit_email_attach_selfcheck.py. Đổi/di chuyển marker ⇒ FATAL.
_strategy_fit_attach_args() {
  STRATEGY_FIT_ARGS=()
  # SpaceX gửi nhà đầu tư BÊN NGOÀI ⇒ KHÔNG đính dashboard nội bộ (có tên tài khoản khác + chẩn đoán chiến lược;
  # user chốt 31/10/2026). ZaloPay (nội bộ) giữ nguyên.
  [ "${ACCOUNT:-}" = "SpaceX" ] && return 0
  local dir="$ROOT/reports/dashboard"
  local dash="$dir/strategy_fit_${PLAN_DATE}.html"
  local tmo="${STRATEGY_FIT_TIMEOUT_S:-120}" out rc last before
  # Hôm nay ⇒ LUÔN sinh lại (~7 giây), kể cả khi file của lượt account trước vừa sinh xong: file đó
  # chưa có NAV hôm nay của account này. Rỗng 0 byte = không có.
  if [ "$PLAN_DATE" = "$(TZ='Asia/Ho_Chi_Minh' date +%Y-%m-%d)" ]; then
    # mtime (tới nano giây) của file lượt trước, rỗng nếu chưa có: sinh xong mà mtime KHÔNG đổi nghĩa là
    # lượt này không ghi được file ⇒ không được kèm file của lượt account trước như thể là của lượt này.
    before="$(stat -c %y "$dash" 2>/dev/null || true)"
    # Bắt RIÊNG stderr (nơi script ghi lỗi thật); stdout (trạng thái từng ô) vẫn chảy ra log.
    # Gộp 2>&1 thì dòng cuối là stdout bị đệm xả lúc thoát, không phải lỗi.
    { out="$(timeout -k 5 "$tmo" "${DNA_PYEXE:-python3}" "$ROOT/bin/strategy_fit_dashboard.py" --out-dir "$dir" 2>&1 >&3)"; rc=$?; } 3>&1
    [ -n "$out" ] && printf '%s\n' "$out" >&2
    if [ "$rc" -ne 0 ] || [ ! -s "$dash" ] || [ "$(stat -c %y "$dash" 2>/dev/null || true)" = "$before" ]; then
      if [ "$rc" -eq 124 ] || [ "$rc" -eq 137 ]; then
        last="quá ${tmo} giây, đã dừng (rc=$rc)"
      else
        # Cắt theo KÝ TỰ và thay byte không phải UTF-8: `cut -c` của GNU cắt theo BYTE, dòng lỗi
        # tiếng Việt bị cắt giữa ký tự ⇒ argv hỏng ⇒ email không gửi được.
        last="$(printf '%s\n' "$out" | grep -v '^[[:space:]]*$' | tail -n 1 | python3 -c 'import sys; s = sys.stdin.buffer.read().decode("utf-8", "replace").rstrip("\n"); sys.stdout.buffer.write(s[:300].encode("utf-8"))')"
        last="rc=$rc — ${last:-script không ghi gì ra stderr}"
      fi
      STRATEGY_FIT_ARGS=(--attach-note "Dashboard độ phù hợp chiến lược KHÔNG kèm hôm nay — sinh lỗi: $last")
      return 0
    fi
  fi
  [ -s "$dash" ] && STRATEGY_FIT_ARGS=(--attach "$dash")
  return 0
}
# STRATEGY_FIT_END

# Delivery closure (user chốt phương án A 2026-08-15): EOD daily cũng là báo cáo client-facing,
# nên "đã render" hoặc "đã post Discord" chưa phải hoàn tất. MỌI nhánh bên dưới phải tạo
# artifact .md ổn định rồi đi qua cùng cổng hash-bound với weekly/monthly: Discord
# + email đều có durable proof; report có số liệu còn phải qua return validation. Backstop
# check_report_cadence.sh sẽ retry đúng kênh còn thiếu.
# r3 N6: rơi về bản text cũ phải có người biết — trước đó chỉ có dòng stderr trong log cron.
_v2_fallback_event() {  # stage(build|gate) rc reason
  local payload
  payload="$(python3 -c 'import json,sys; print(json.dumps({"account": sys.argv[1], "plan_date": sys.argv[2], "stage": sys.argv[3], "rc": sys.argv[4], "reason": sys.argv[5][:400], "fallback": "text-cu"}, ensure_ascii=False))' \
    "$ACCOUNT" "$PLAN_DATE" "$1" "$2" "$3")"
  "$ROOT/bin/append_event.sh" Mafee error "report_v2_fallback" "$payload" || \
    echo "eod_trading_report: KHÔNG ghi được bus event report_v2_fallback ($ACCOUNT $PLAN_DATE $1 rc=$2)" >&2
}

# r3 N7: sổ giao đã ghi kênh nào 'delivered' cho ĐÚNG sha của artifact chưa (đọc thẳng sổ — không suy).
# Không đọc được sổ ⇒ coi như ĐÃ giao (fail-safe: thà không fail-open còn hơn đăng Discord 2 lần).
_v2_any_channel_delivered() {
  python3 - "$1" "${REPORT_DELIVERY_STATE:-$ROOT/state/report_delivery.json}" <<'PY'
import hashlib, json, os, sys
art, state = sys.argv[1], sys.argv[2]
if not os.path.exists(state):
    sys.exit(1)
try:
    rec = json.load(open(state, encoding="utf-8")).get("reports", {}).get(os.path.basename(art), {})
    sha = hashlib.sha256(open(art, "rb").read()).hexdigest()
except Exception:
    sys.exit(0)
done = [c for c in ("discord", "email") if isinstance(rec.get(c), dict) and rec[c].get("status") == "delivered" and rec[c].get("sha256") == sha]
sys.exit(0 if done else 1)
PY
}

_deliver_eod() {
  local body="$1"
  local validation_mode="${2:-full}"
  local v2_used=0
  local artifact="$ROOT/reports/${ACCOUNT}_daily_report_${PLAN_DATE}.md"
  mkdir -p "$ROOT/reports"
  # r3 (arch-review): bản chuẩn đã giao (rc=5 của --promote) PHẢI còn nguyên ⇒ giữ bản cũ để khôi phục.
  local artifact_bak=""
  if [ -f "$artifact" ]; then artifact_bak="$(mktemp)"; cp "$artifact" "$artifact_bak"; fi
  printf '%s\n' "$body" > "$artifact"
  # Báo cáo v2 (user duyệt 2026-10-31, kb/projects/report-style-v2-20261031.md): PDF 1 trang + HTML cid,
  # Discord nhận bản .md tóm tắt 3 dòng (ZaloPay nội bộ: + nguyên bản text cũ bên dưới). FAIL-OPEN:
  # builder lỗi/quá giờ ⇒ ghi lại bản text cũ, báo cáo ngày không bao giờ mất. Chỉ nhánh đầy đủ (có lệnh).
  # EOD_REPORT_V2=0 = rollback một biến (giữ nguyên đường cũ).
  if [ "$validation_mode" = "full" ] && [ "${EOD_REPORT_V2:-1}" = "1" ]; then
    local v2_out v2_rc
    # --promote (r3 N4): builder dựng NHÁP ở reports/v2/draft/, chỉ ghi tên chuẩn khi nháp qua artifact
    # lint; rc=5 = bản chuẩn đã giao trước đó ⇒ không ghi đè (rơi về text cũ như mọi rc≠0 — cổng sẽ
    # COMPLETE idempotent: rc=5 giữ nguyên bản đã giao, cổng chỉ thử lại kênh còn thiếu).
    v2_out="$(timeout 600 python3 "$ROOT/bin/report_v2/build.py" daily --account "$ACCOUNT" \
      --period "$PLAN_DATE" --out-dir "$ROOT/reports" --promote 2>&1)"
    v2_rc=$?
    if [ "$v2_rc" -eq 0 ]; then
      v2_used=1
      [ "$ACCOUNT" = "SpaceX" ] || printf '\n---\n%s\n' "$body" >> "$artifact"
    elif [ "$v2_rc" -eq 5 ] && [ -n "$artifact_bak" ]; then
      # rc=5: bản chuẩn đã giao, nội dung dựng lại khác ⇒ KHÔNG ghi đè (ghi đè đổi sha ⇒ Discord+email gửi lần 2).
      # Khôi phục đúng bản đã giao rồi để cổng chỉ thử lại kênh còn thiếu.
      cp "$artifact_bak" "$artifact"
      v2_used=1
      echo "eod_trading_report: report_v2 daily rc=5 — bản chuẩn đã giao, GIỮ NGUYÊN (không ghi đè, không fallback)" >&2
    else
      local v2_err
      v2_err="$(printf '%s\n' "$v2_out" | grep -v '^[[:space:]]*$' | tail -n 3 | tr '\n' ' ')"
      echo "eod_trading_report: report_v2 daily rc=$v2_rc — GIỮ bản text cũ. Lỗi thật: $v2_err" >&2
      printf '%s\n' "$body" > "$artifact"
      _v2_fallback_event build "$v2_rc" "$v2_err"
    fi
  fi
  [ -n "$artifact_bak" ] && rm -f "$artifact_bak"
  # Alert sớm không công bố tỉ suất/vị thế, nên return gate không áp dụng;
  # delivery gate vẫn hash-bind đủ Discord + email. Report đầy đủ chạy validation.
  local gate_args=("$artifact" --topic "$TRADING_REPORT_THREAD")
  [ "$validation_mode" = "not_applicable" ] && gate_args+=(--skip-validation)
  _strategy_fit_attach_args
  gate_args+=("${STRATEGY_FIT_ARGS[@]}")
  # Capture (không để chảy thẳng ra log): khối "⚠️ LỆCH NGUỒN VENDOR" của report_return_gate
  # đi qua stdout của delivery gate, nên nếu không bám lấy ở đây thì nó chết trong logs/ và
  # user KHÔNG BAO GIỜ thấy — kể cả ca rc=0 (mã lệch nguồn không được công bố ⇒ không chặn).
  # Vẫn in nguyên văn ra ngoài để nội dung log không đổi.
  local gate_out gate_rc vendor_rc=0
  gate_out="$(python3 "$ROOT/bin/report_delivery_gate.py" "${gate_args[@]}" 2>&1)"
  gate_rc=$?
  # FAIL-OPEN cả ở cổng — CHỈ khi cổng chặn ĐÚNG ở bước artifact-lint của chính nó (chuỗi
  # "report_delivery_gate: INCOMPLETE — artifact-lint BLOCK") VÀ sổ giao chưa ghi kênh nào delivered cho
  # sha này (r3 N7). Trước đó grep 'BLOCK|CHẶN' bất kỳ ⇒ lỗi ở bước EMAIL sau khi Discord đã nhận cũng
  # rơi vào đây, ghi đè artifact ⇒ sha mới ⇒ Discord nhận lần 2. Lỗi khác ⇒ không fail-open, để
  # check_report_cadence.sh retry đúng kênh còn thiếu.
  if [ "$gate_rc" -ne 0 ] && [ "${v2_used:-0}" = "1" ] \
     && printf '%s\n' "$gate_out" | grep -q '^report_delivery_gate: INCOMPLETE — artifact-lint BLOCK' \
     && ! _v2_any_channel_delivered "$artifact"; then
    printf '%s\n' "$gate_out"
    echo "eod_trading_report: bản v2 bị cổng chặn — gửi lại bằng bản text cũ (fail-open)" >&2
    printf '%s\n' "$body" > "$artifact"
    _v2_fallback_event gate "$gate_rc" "$(printf '%s\n' "$gate_out" | grep -m1 'artifact-lint BLOCK' | cut -c1-300)"
    gate_out="$(python3 "$ROOT/bin/report_delivery_gate.py" "${gate_args[@]}" 2>&1)"
    gate_rc=$?
  fi
  printf '%s\n' "$gate_out"
  printf '%s\n' "$gate_out" | "$ROOT/bin/vendor_mismatch_alert.sh" \
    "$(basename "$artifact")" "$TRADING_REPORT_THREAD" || vendor_rc=$?
  if [ "$gate_rc" -eq 0 ]; then
    "$ROOT/bin/append_event.sh" Mafee status "eod-trading-report" \
      "{\"account\":\"$ACCOUNT\",\"plan_date\":\"$PLAN_DATE\",\"delivered_via\":\"report_delivery_gate\",\"artifact\":\"$(basename "$artifact")\"}" \
      2>/dev/null || true
    return 0
  fi
  # Nguyên nhân phải đọc từ BẰNG CHỨNG cổng vừa in ra, không quy chụp một nguyên nhân cố định
  # (§29): vendor_rc=10 chỉ nói "có vendor-lệch-nguồn HOẶC lookup_failed", KHÔNG nói được loại
  # nào — phải grep TAG THẬT trong $gate_out (arch-review vòng 5, R1-C), ĐỪNG suy từ rc=10.
  # EOD_GATE_REASON_BEGIN — trích bởi eod_trading_report_account_filter_selfcheck.py.
  # Bản trước gán sẵn "delivery chưa đủ kênh (Discord/email)" cho MỌI lần rc≠0, kể cả khi cổng
  # tỉ suất CHẶN vì số sai — bus/log chỉ sai hướng người xử lý. Giờ: có khối "❌ CHẶN" thì trích
  # dòng tiêu đề + mục đầu tiên của nó; không có thì trích DÒNG CUỐI cổng in ra (nơi
  # report_delivery_gate ghi "INCOMPLETE — <lỗi thật>"); không có dòng nào thì nói đúng là không
  # xác định được.
  local why _blk _item _last _real
  _blk="$(printf '%s\n' "$gate_out" | grep -m1 '^❌ CHẶN' || true)"
  if [ -n "$_blk" ]; then
    _item="$(printf '%s\n' "$gate_out" | grep -m1 -A1 '^❌ CHẶN' | sed -n '2p' | sed -E 's/^ *• *//')"
    why="cổng tỉ suất CHẶN — ${_blk#❌ CHẶN — } ${_item}"
  else
    _last="$(printf '%s\n' "$gate_out" | grep -v '^[[:space:]]*$' | tail -n 1 || true)"
    # Cổng tỉ suất SẬP (traceback, không có khối chặn): dòng cuối chỉ là dòng BỌC của
    # report_delivery_gate ("Command '[…]' returned non-zero exit status 1") — lỗi thật là dòng
    # không-rỗng cuối cùng TRƯỚC nó (dòng cuối của traceback). Không có dòng nào khác thì giữ dòng bọc.
    case "$_last" in *"returned non-zero exit status"*)
      _real="$(printf '%s\n' "$gate_out" | grep -v '^[[:space:]]*$' | grep -v 'returned non-zero exit status' | tail -n 1 || true)"
      [ -n "$_real" ] && _last="$_real (cổng con thoát lỗi, không in khối chặn)" ;;
    esac
    if [ -n "$_last" ]; then
      why="report_delivery_gate rc=$gate_rc — dòng cuối cổng in ra: $_last"
    else
      why="report_delivery_gate rc=$gate_rc, cổng không in dòng nào — không xác định được nguyên nhân từ output"
    fi
  fi
  # $why đi vào một chuỗi JSON ghép tay bên dưới ⇒ bỏ dấu nháy kép/gạch chéo ngược, gộp một dòng.
  why="$(printf '%s' "$why" | python3 -c 'import sys; s = sys.stdin.read(); print(" ".join(s.replace(chr(34), "").replace(chr(92), "").split())[:400], end="")')"
  # EOD_GATE_REASON_END
  # EOD_VENDOR_REASON_BEGIN — trích bởi eod_trading_report_account_filter_selfcheck.py,
  # extract-and-test 3 tổ hợp $gate_out (mismatch-only / lookup_failed-only / cả hai). Đổi
  # tên/di chuyển marker ⇒ selfcheck FATAL, không im lặng pass.
  if [ "$vendor_rc" -eq 10 ]; then
    if printf '%s\n' "$gate_out" | grep -q '^VENDOR_MISMATCH_ALERT|'; then
      why="LỆCH NGUỒN VENDOR (tiền broker ≠ tav2_bq.corporate_action) — cần Winston (data-ops), KHÔNG phải lỗi soạn báo cáo"
    elif printf '%s\n' "$gate_out" | grep -q '^VENDOR_LOOKUP_FAILED|'; then
      why="KHÔNG TRA ĐƯỢC nguồn vendor tav2_bq.corporate_action (lỗi hạ tầng BQ) — KHÔNG PHẢI hai nguồn bất đồng, thử lại khi BQ khoẻ"
    fi
  fi
  # EOD_VENDOR_REASON_END
  "$ROOT/bin/append_event.sh" Mafee error "eod-trading-report-delivery-incomplete" \
    "{\"account\":\"$ACCOUNT\",\"plan_date\":\"$PLAN_DATE\",\"artifact\":\"$(basename "$artifact")\",\"retry\":\"check_report_cadence\",\"cause\":\"$why\"}" \
    2>/dev/null || true
  echo "eod_trading_report: DELIVERY INCOMPLETE cho $(basename "$artifact") — $why" >&2
  return 1
}

PLAN_FILE="$WC_ROOT/data/trade_plans/plan_${ACCOUNT}_${PLAN_DATE}.json"
STATE_FILE="$WC_ROOT/data/execution_logs/exec_${ACCOUNT}_${PLAN_DATE}_state.json"

# --- Gate DT4 (candidate streak clock) + Value Radar — bối cảnh CẤP THỊ TRƯỜNG (không theo account) ---
# Tái dùng build_dt_gate_line() / build_value_radar_line() của dna_report.py (html=False →
# text sạch cho Discord markdown, không thẻ <i>/<b>). Chỉ dùng ở case HOLD-day + full-render
# (không chèn vào cảnh báo lỗi vận hành case 1/3 để không làm loãng cảnh báo). Fail-safe: mọi
# lỗi (thiếu BQ cred / thiếu CSV hazard / thiếu cache radar / import lỗi) → in "" → bỏ qua dòng
# lặng lẽ, KHÔNG crash report.
# 2 account chạy report riêng cùng ngày sẽ hiện dòng này 2 lần — chấp nhận được (info thị trường).
_dt_gate_line() {
  cd "$WC_ROOT" && timeout 180 python3 -c "
import sys
sys.path.insert(0, '$WC_ROOT')
try:
    from dna_report import build_dt_gate_line
    line = build_dt_gate_line(html=False)
    if line:
        print('🛰️ ' + line)
except Exception:
    pass
try:
    # Value Radar (định giá, phân vị rolling 10 năm) — đặt NGAY CẠNH khối regime DT5G để
    # có cả góc định giá lẫn góc tâm lý/kỹ thuật. THUẦN HIỂN THỊ, không phải tín hiệu.
    from dna_report import build_value_radar_line
    # norm5 (P/E chuẩn hoá 5Y + cờ LỢI NHUẬN ĐỈNH): CHỈ ZaloPay (nội bộ). SpaceX = báo cáo nhà đầu tư ngoài ⇒ giữ nguyên.
    vr = build_value_radar_line(html=False, with_norm5=('$ACCOUNT' == 'ZaloPay'))
    if vr:
        print('🧭 ' + vr)
except Exception:
    pass
try:
    # Shadow-log spread định giá: EY median (universe_pit, PIT) − lãi vay THẬT gói 1840
    # (12,5%/năm, đọc từ trading_rules.json — không hardcode). THUẦN HIỂN THỊ theo mandate:
    # KHÔNG nối vào sizing/gate nào. Cổng đòn bẩy đang chạy vẫn chỉ là capit_margin_lever
    # (dd52<=-20%). Thêm ở job Taylor_20260823_120317 (việc B, tách rời kết quả việc A).
    from dna_report import build_margin_spread_line
    ms = build_margin_spread_line(html=False)
    if ms:
        print('💵 ' + ms)
except Exception:
    pass
" 2>/dev/null || true
  # CAP_SIGNAL advisory (DIVERGE VN-vs-EM + xác nhận DXY/UST) — user duyệt 2026-08-30 21:33
  # ICT làm tín hiệu ADVISORY THAM KHẢO (KHÔNG production). THUẦN HIỂN THỊ, cùng mẫu DT4-
  # gate/Value Radar phía trên. Gọi từ đây cũng là nhịp ghi registry hàng ngày (idempotent
  # per ngày, an toàn khi 2 account cùng chạy) — không cần cron riêng, theo
  # kb/projects/cap-signal-advisory-20260830.md §4. TÁCH RIÊNG khỏi block python3 ở trên vì
  # nó cần $DNA_PYEXE (yfinance chỉ có trong venv đó, không có trong python3 hệ thống —
  # dùng nhầm python3 sẽ ModuleNotFoundError và fail-safe nuốt lỗi, không ai biết dòng này
  # chưa từng chạy được).
  "${DNA_PYEXE:-python3}" -c "
import sys
sys.path.insert(0, '$WC_ROOT')
try:
    from dna_report import build_cap_signal_advisory_line
    cs = build_cap_signal_advisory_line()
    if cs:
        print('🧲 ' + cs)
except Exception:
    pass
" 2>/dev/null || true
}
# --- Cảnh báo độ tươi DT5G (audit §14, job Winston_20260731_062642) ---------------------
# Report chạy 19:10 trong khi chuỗi daily_refresh 18:30 worst-case ~90'. Khối regime bên
# dưới chỉ đọc GIÁ TRỊ state, không biết chain đã publish xong hôm nay chưa — và bảng
# dt5g_live có writer thứ hai (kaffa_v2 ~17:12) nên MAX(time)=hôm nay KHÔNG chứng minh được
# gì. Bằng chứng thật = golive_state_today.json, đọc qua dt5g_freshness.py: CÙNG artifact +
# CÙNG luật với gate bq_freshness_check.sh 19:00, không dựng cơ chế freshness thứ hai.
# CHỈ CẢNH BÁO: báo cáo không gửi được là rủi ro vận hành lớn hơn regime trễ 1 phiên.
# Đặt ĐẦU báo cáo (không phải cạnh khối regime ở cuối) để người đọc thấy trước mọi con số.
# Case 1/3 (cảnh báo lỗi vận hành) CỐ Ý không chèn — giữ nguyên nguyên tắc của file này là
# không pha bối cảnh thị trường vào cảnh báo lỗi.
# Đặt biến DT5G_WARN (1 dòng, "" khi state tươi) thay vì in ra stdout: `$(f)` NUỐT newline
# cuối nên nếu in "dòng cảnh báo\n\n" thì nó dính liền tiêu đề báo cáo. Chèn bằng
# ${DT5G_WARN:+...} giữ được dòng trống ngăn cách.
DT5G_WARN=""
_dt5g_warn_set() {
  DT5G_WARN="$(cd "$WC_ROOT" && timeout 60 python3 dt5g_freshness.py --warn-line 2>/dev/null || true)"
}

# NAV section, phân biệt "thiếu dữ liệu thật" (rc=2/3, cần người) vs "lệch giá TẠM THỜI,
# tự retry được" (rc=4 — gate PRICE_XCHECK của daily_nav_snapshot.py; ca PVT 2026-09-08:
# marketPrice của vị thế broker tự đồng bộ trễ ~65' sau EOD, không phải corp-action).
# rc=4 → ghi marker cho `nav_sync_retry.sh` (cron 15'/lần, 19:15-21:15 ICT) tự chạy lại,
# hiển thị dòng nhẹ thay vì "❌ ... kiểm tra thủ công" (phần lớn case tự hết <90').
# Set biến toàn cục NAV_SECTION — dùng "$(...)" trực tiếp (không pipe) để không mất $?
# (bug cũ: "cmd | grep -v ..." khiến exit code của cmd bị pipe nuốt mất).
_nav_section() {
  local raw rc
  raw="$(python3 "$ROOT/bin/daily_nav_snapshot.py" --account "$ACCOUNT" --date "$PLAN_DATE" 2>&1)"
  rc=$?
  raw="$(printf '%s\n' "$raw" | grep -v '^\[dnse\]')"
  if [ "$rc" = "4" ]; then
    mkdir -p "$ROOT/state/nav_pending_retry"
    printf '%s\n' "$raw" > "$ROOT/state/nav_pending_retry/${ACCOUNT}_${PLAN_DATE}.log"
    NAV_SECTION="⏳ [$PLAN_DATE] NAV tạm hoãn — giá vị thế broker đang tự đồng bộ (thường xong trong ~90'), sẽ tự cập nhật, không cần kiểm tra tay."
  else
    NAV_SECTION="$raw"
  fi
  # Chi tiết đẳng thức tiền của lượt chụp này (mã, số lượng, phân rã, tên file) đi kênh VẬN HÀNH;
  # NAV_SECTION ở trên chỉ mang một dòng trung tính. Chỉ gọi khi NAV đã ghi xong (rc=0); lỗi gửi
  # hiện ở stderr của lượt cron, không đổi báo cáo và không đổi mã thoát.
  if [ "$rc" = "0" ]; then
    python3 "$ROOT/bin/cash_identity.py" --account "$ACCOUNT" --notify-snapshot "$PLAN_DATE" \
      --channel trading_daily >&2 || true
  fi
}

# Trả về block (có newline dẫn đầu) khi có dữ liệu, "" khi lỗi/không có. Gọi LAZY — chỉ
# ở case HOLD-day + full-render, tránh chạy BQ trong nhánh cảnh báo lỗi (case 1/3).
# Có thể nhiều dòng (gate + base-rate) — prefix đã gắn sẵn từng dòng trong python.
_dt_gate_block() {
  local out; out="$(_dt_gate_line)"
  [ -n "$out" ] && printf '\n%s' "$out"
}

# --- Hit Details (nội bộ, CHỈ ZaloPay — user duyệt phương án A, 2026-09-16) --------------
# Nhúng nguyên văn data/hit_details_<date>.md (đã tính sẵn bởi hit_details_daily.sh) vào cuối
# báo cáo ZaloPay để tiện quan sát 1 nơi, không cần mở file riêng. Cron hit_details_daily.sh
# ĐÃ dời sang 19:00 ICT (cùng lúc bq_freshness_check khởi động, tự chờ artifact bên trong nó)
# để chạy XONG trước 19:10 khi report này khởi động — xem kb/cron_registry.md.
# CHỈ ZaloPay: SpaceX là account nhà đầu tư ngoài, hit_details lộ công thức + ngưỡng điểm
# sống của chiến lược (nặng hơn Value Radar/CAP_SIGNAL) — giữ nguyên tinh thần quyết định
# 2026-09-11 (không đưa audit detail vào báo cáo investor-facing), chỉ nới cho ZaloPay
# (account vận hành nội bộ) theo yêu cầu mới của user.
# Freshness theo NỘI DUNG (dòng đầu file phải khớp PLAN_DATE), không chỉ theo file tồn tại —
# đúng pattern coding_guidelines §14 (producer chậm/lỗi thì bỏ qua lặng lẽ, không hiện số cũ).
_hit_details_block() {
  [ "$ACCOUNT" = "ZaloPay" ] || return 0
  local f="$WC_ROOT/data/hit_details_${PLAN_DATE}.md"
  [ -f "$f" ] || return 0
  head -1 "$f" | grep -qF "# Hit Details — ${PLAN_DATE}" || return 0
  printf '\n\n📋 **Hit Details (nội bộ, %s)** — công thức + giá trị factor thật đằng sau mỗi tín hiệu BAL/LAG hôm nay:\n' "$PLAN_DATE"
  cat "$f"
}

# --- Văn phong investor-facing cho SpaceX (job Taylor_20260903_144623) -------------------
# SpaceX = tài khoản dành cho nhà đầu tư ngoài; ZaloPay giữ nguyên văn phong vận hành nội bộ
# hiện có (không đổi). Hàm này CHỈ đổi CÁCH TRÌNH BÀY của chuỗi văn bản cuối cùng — không
# đụng tới bất kỳ phép tính/logic đối soát/escalation nào phía trên. Lọc bỏ các dòng tín hiệu
# định lượng nội bộ (Gate DT4/Value Radar/spread định giá/CAP_SIGNAL advisory — monthly/weekly
# investor-facing vốn không hiển thị các dòng này) và diễn giải lại 1-2 câu còn mang thuật ngữ
# vận hành (tên script/log nội bộ) sang câu văn phổ thông, giữ nguyên số liệu.
_investor_polish() {
  if [ "$ACCOUNT" != "SpaceX" ]; then
    cat
    return
  fi
  sed -E \
    -e 's/📊 \*\*EOD Trading Report — SpaceX/📈 **Báo cáo giao dịch ngày — SpaceX/' \
    -e 's/Bot đã trực phiên đồng bộ trạng thái\./Không phát sinh giao dịch mới trong phiên hôm nay theo kế hoạch đã duyệt trước đó\./' \
    -e 's/verify_account_snapshot \(cross-check journal\) rc=[0-9]+ — NAV vẫn tính từ vị thế broker thật; cần xem cost-basis\/đối soát riêng\./Số liệu NAV được tính trực tiếp từ vị thế và số dư thực tại công ty chứng khoán lưu ký tài khoản\./' \
    -e 's/Đối soát broker: fill thật khớp đúng state nội bộ, không lệch\./Đã đối chiếu số liệu khớp lệnh trong ngày với công ty chứng khoán, khớp đúng\./' \
    -e 's/Leg 3 \(statement DNSE, độc lập với state\/dnse_raw\): số khớp trùng khớp state nội bộ, không có fill ngoài kế hoạch\./Đã đối chiếu độc lập với sao kê giao dịch của công ty chứng khoán, số khớp lệnh trùng khớp, không phát sinh giao dịch ngoài kế hoạch\./' \
    -e 's/Không đối soát được \(không có dnse_raw log — bình thường nếu account paper\)\./ /' \
    -e 's/\*\*CẢNH BÁO ĐỐI SOÁT — FILL THẬT \(broker\) ≠ STATE NỘI BỘ\*\* — khả năng có tiến trình chạy trùng hoặc lỗi đồng bộ:/**Đang xác minh lại số liệu khớp lệnh** — phát hiện chênh lệch giữa số liệu nội bộ và xác nhận từ công ty chứng khoán, đội ngũ đang đối chiếu:/' \
    -e 's/👉 Kiểm tra ngay — xem có process bot_execute\.py trùng lặp, hoặc đối chiếu dnse_raw_[^ ]* thủ công\./👉 Số liệu NAV\/vị thế cuối kỳ vẫn lấy từ dữ liệu thực tại công ty chứng khoán lưu ký, không bị ảnh hưởng bởi chênh lệch tạm thời này\./' \
    -e 's/\bgate\b/ngưỡng lọc/g' \
    -e 's/\bcircuit breaker\b/cơ chế dừng khẩn cấp/gI' \
    -e 's/\bdispatch\b/điều phối nội bộ/gI' \
    -e 's/\bbug\b/lỗi kỹ thuật/gI' \
    -e 's/sự cố/sự kiện cần theo dõi/g' \
  | awk '
      /^🛰️|^🧭|^💵|^🧲/ { skip_next=1; next }
      skip_next && /^ *↳/ { skip_next=0; next }
      { skip_next=0; print }
    ' \
  | sed -E '/^ *$/{ N; /^\n *$/D }'
}

# Mọi ngày PHẢI có 1 dòng báo cho account này — "im lặng" không phân biệt được với hệ
# thống chết (user 2026-07-07). Trước đây "plan hoặc state thiếu" gộp chung 1 case rồi bỏ
# qua — bug thật hôm nay: plan HOLD (0 lệnh) khiến bot_execute.py thoát ngay KHÔNG tạo
# state file → bị coi như "không có phiên" → SpaceX không có report dù bot chạy đúng kế
# hoạch. Giờ tách 3 case rõ ràng, luôn gửi 1 trong 3:
N_ORDERS_TODAY="?"
if [ -f "$PLAN_FILE" ]; then
  N_ORDERS_TODAY="$(python3 -c "import json; print(len(json.load(open('$PLAN_FILE')).get('orders', [])))" 2>/dev/null || echo "?")"
fi

if [ ! -f "$PLAN_FILE" ]; then
  # Case 1: KHÔNG TÌM THẤY file plan — script này KHÔNG phân biệt tự động được giữa
  # (i) lỗi thật (DollarBill fail 17:30/19:30) và (ii) quyết định CHỦ ĐỘNG không lập plan
  # (vd ZaloPay 2026-07-14: transition xong 07-13, không phát sinh lệnh — bản cũ khẳng
  # định chắc "KHÔNG phải ngày nghỉ bình thường" là kết luận sai, fix 2026-07-14).
  # Không có bằng chứng → nêu cả 2 khả năng, để người đọc xác nhận, không buộc kết luận.
  if [ "$ACCOUNT" = "SpaceX" ]; then
    MSG="🟡 **Báo cáo giao dịch ngày — SpaceX ($PLAN_DATE)** — Chưa ghi nhận kế hoạch giao dịch cho phiên hôm nay. Đội ngũ quản lý danh mục đang xác nhận và sẽ cập nhật báo cáo sớm nhất có thể."
  else
    MSG="🟡 **EOD $ACCOUNT ($PLAN_DATE)** — KHÔNG TÌM THẤY file plan hôm nay. 2 khả năng: (i) CHỦ ĐỘNG không lập plan cho account này (quyết định HOLD có chủ đích — bình thường), hoặc (ii) DollarBill lỗi lúc 17:30/19:30 hôm qua. Kiểm tra plan channel / bus để xác nhận là chủ động hay lỗi — báo cáo này không đủ bằng chứng tự kết luận."
  fi
  echo "$MSG"
  _deliver_eod "$MSG" not_applicable
  exit $?
elif [ "$N_ORDERS_TODAY" = "0" ]; then
  # Case 2: HOLD hợp lệ (0 lệnh) — không cần state file (bot_execute.py thoát sớm đúng
  # thiết kế). Vẫn báo NAV để xác nhận hệ thống sống + số đúng, không phải im lặng.
  # grep -v [dnse]: lọc log kết nối broker debug (connect()/token) — không thuộc về
  # report client-facing, giữ minh bạch/gọn (user 2026-07-07).
  _nav_section
  _dt5g_warn_set
  MSG="${DT5G_WARN:+$DT5G_WARN

}📊 **EOD Trading Report — $ACCOUNT ($PLAN_DATE)**
✅ HOLD — kế hoạch hôm nay không có lệnh nào (đúng thiết kế, không phải lỗi). Bot đã trực phiên đồng bộ trạng thái.

$NAV_SECTION$(_dt_gate_block)$(_hit_details_block)"
  MSG="$(printf '%s' "$MSG" | _investor_polish)"
  echo "$MSG"
  _deliver_eod "$MSG" not_applicable
  exit $?
elif [ ! -f "$STATE_FILE" ]; then
  # Case 3: CÓ lệnh trong plan nhưng KHÔNG có state file — bot chưa từng chạy/crash trước
  # khi ghi state đầu tiên. Vấn đề thật, khác hẳn case 1/2.
  if [ "$ACCOUNT" = "SpaceX" ]; then
    MSG="🟡 **Báo cáo giao dịch ngày — SpaceX ($PLAN_DATE)** — Báo cáo đang được xử lý, dữ liệu giao dịch trong ngày chưa sẵn sàng để tổng hợp. Đội ngũ sẽ cập nhật báo cáo đầy đủ ngay khi hoàn tất."
  else
    MSG="🔴 **EOD $ACCOUNT ($PLAN_DATE)** — Plan có $N_ORDERS_TODAY lệnh nhưng KHÔNG có state file thực thi. Bot có thể chưa chạy được lần nào hôm nay (kiểm tra run_bot.sh log / bot_heartbeat) — cần xem ngay."
  fi
  echo "$MSG"
  _deliver_eod "$MSG" not_applicable
  exit $?
fi
# Case 4 (bình thường: có lệnh + có state) rơi xuống phần render đầy đủ bên dưới.

# Chụp NAV TRƯỚC khối REPORT (2026-10-31): portfolio_status.py bên trong khối đọc nav_history_{account}.csv —
# chụp sau thì dòng hôm nay chưa có ⇒ cảnh báo "NAV hôm nay CHƯA có" lặp mỗi ngày dù NAV vẫn ra ở cuối báo cáo.
_nav_section

# stderr của khối dựng báo cáo được gom tạm (fd 3 giữ stderr thật) để cảnh báo mang LỖI THẬT (§29).
# Đặt trong thư mục memo (trap EXIT dọn) để không rò file khi script bị dừng giữa chừng.
_report_err="$(mktemp "${_eod_memo:-${TMPDIR:-/tmp}}/eod_report_err.XXXXXX")"
exec 3>&2 2>"$_report_err"
REPORT="$(python3 - "$PLAN_FILE" "$STATE_FILE" "$ACCOUNT" "$PLAN_DATE" "$WC_ROOT" << 'PYEOF'
import sys, json, os

plan_file, state_file, account, plan_date, wc_root = sys.argv[1:6]

# Dùng trading_bot.plan.load_plan() thay vì tự json.load() + dictcomp trực tiếp trên orders
# thô — plan_file có thể ở schema v2+ (DollarBill's combined-trim, dùng priority/mtm_price_ref
# thay vì id/ref_price). load_plan() đã có sẵn shim normalize (trading_bot/plan.py) — tự parse
# ở đây từng bị crash KeyError 'id' hôm 2026-07-06 (xem kb/INCIDENTS.md) đúng plan v2 mà
# bot_execute.py xử lý bình thường vì nó qua load_plan() còn script này thì không.
sys.path.insert(0, wc_root)
from trading_bot.plan import load_plan as _load_plan

plan_obj = _load_plan(plan_date, account=account)
with open(state_file, encoding='utf-8') as f:
    state = json.load(f)

orders_by_id = {o.id: {'ticker': o.ticker, 'side': o.side, 'qty': o.qty, 'ref_price': o.ref_price,
                       'dcf_check': getattr(o, 'dcf_check', None)}
                for o in plan_obj.orders}

# DCF check echo (Pha 2, informational — user directive 2026-07-15: hiện trong MỌI report
# mua/bán). Echo field từ plan; BUY thiếu field → tính fallback từ cache local với ref_price
# + as-of plan_date (khớp đúng số report duyệt plan tối hôm trước, KHÔNG dùng giá EOD).
# Fail-safe: lỗi import/tính → không có dòng DCF, report vẫn nguyên vẹn.
try:
    from trading_bot.strategies import (_dcf_check_for_order, format_dcf_check,
                                        log_dcf_history)
    from dcf_valuation import DCF_DISCLAIMER
except Exception:
    _dcf_check_for_order = format_dcf_check = log_dcf_history = None
    DCF_DISCLAIMER = ''
# R11: ref_price (DNSE) không mang phiên ⇒ khớp với Price chưa điều chỉnh của phiên trong cache local
# (dcf_valuation.price_sessions_for; prime một lô khi live). Lỗi/WC chưa có helper ⇒ hành vi trước R11.
_dcf_pd = None
if format_dcf_check and _dcf_check_for_order:
    try:
        from dcf_valuation import price_sessions_for as _psf
        _dcf_pd = _psf([(o['ticker'], o['ref_price']) for o in orders_by_id.values()
                        if o.get('side') == 'buy' and not o.get('dcf_check')
                        and isinstance(o.get('ref_price'), (int, float)) and o.get('ref_price')], plan_date)
    except Exception:
        _dcf_pd = None

def _dcf_str(o):
    if not format_dcf_check:
        return ''
    dcf = o.get('dcf_check')
    if not dcf and o.get('side') == 'buy' and _dcf_check_for_order \
            and isinstance(o.get('ref_price'), (int, float)) and o.get('ref_price'):
        try:
            _kw = ({'price_date': _dcf_pd[(o.get('ticker'), o.get('ref_price'))]}
                   if _dcf_pd is not None and (o.get('ticker'), o.get('ref_price')) in _dcf_pd else {})
            dcf = _dcf_check_for_order(o.get('ticker'), o.get('ref_price'), plan_date, **_kw)
        except Exception:
            dcf = None
    s = format_dcf_check(dcf, o.get('side') or 'buy', ticker=o.get('ticker'))
    if s and log_dcf_history:
        log_dcf_history(o.get('ticker'), dcf, 'eod_trading_report', asof=plan_date)
    return s

# Due-diligence tổng hợp cho lệnh MUA (mandate user 2026-07-21) — informational, không gate.
# skip_dcf=True: dòng DCF đã echo riêng ngay trên (_dcf_str).
try:
    from trading_bot.due_diligence import run_due_diligence, DD_DISCLAIMER
except Exception:
    run_due_diligence = None
    DD_DISCLAIMER = ''

def _dd_str(o):
    if not run_due_diligence or o.get('side') != 'buy':
        return ''
    # dd_override_reason đi kèm để dòng cờ đỏ (2026-08-03) nói ĐÚNG trạng thái: lệnh đã có
    # lý do override thì không được báo "cần dd_override_reason" trong báo cáo sau phiên.
    ctx = {'asof': plan_date, 'skip_dcf': True, 'side': 'buy',
           'dd_override_reason': o.get('dd_override_reason') or ''}
    px = o.get('ref_price')
    if isinstance(px, (int, float)) and px:
        ctx['price'] = px
        if isinstance(o.get('qty'), (int, float)):
            ctx['est_value_vnd'] = px * o['qty']
    return run_due_diligence(o.get('ticker'), o.get('book'), ctx) or ''
plan = {'orders': list(orders_by_id.values())}
parents = state.get('parents', {})

# ---- Đối soát fill THẬT (broker) vs state.json nội bộ ------------------------
# state.json["parents"][*]["filled"] bị CAP ở qty_plan (xem Executor._sync_fills:
# `ps["filled"] = min(total, o.qty)`) — nếu có 2 tiến trình cùng khớp 1 lệnh (như
# sự cố double-buy 2026-07-02), state.json vẫn báo "đúng 100% kế hoạch", che mất
# sự cố hoàn toàn. Đối soát trực tiếp với dnse_raw_{date}.jsonl (log thô từ DNSE,
# account-agnostic theo ngày) để phát hiện lệch — không phụ thuộc vào state nội bộ
# của chính tiến trình có thể đã bị lỗi.
plan_tickers = {o.get('ticker') for o in plan.get('orders', [])}
dnse_raw_file = os.path.join(wc_root, 'data', 'execution_logs', f'dnse_raw_{plan_date}.jsonl')
real_filled_by_ticker = {}
reconciled = False
latest_by_oid = {}  # order id thật -> bản ghi DNSE mới nhất (giá khớp ATC/MP, xem vòng fills dưới)
# Lấy account_no cho account này để filter dnse_raw (file chung cả SpaceX+ZaloPay).
# FAIL-CLOSED (§12, code-quality 2026-09-13): không tra được account ⇒ BỎ đối soát và nói rõ lỗi;
# trước đây `except: pass` + lọc có điều kiện ⇒ gộp order của MỌI account ⇒ lệch giả/che lệch thật.
_target_account_no = None
_target_account_err = None
try:
    _secrets_file = os.path.join(wc_root, 'secrets', 'trading_bot_accounts.json')
    with open(_secrets_file, encoding='utf-8') as _sf:
        _s = json.load(_sf)
    _accts_list = _s.get('accounts', [])
    if isinstance(_accts_list, list):
        _acct = next((a for a in _accts_list if a.get('label') == account), None)
        if _acct:
            _target_account_no = _acct.get('account_id') or _acct.get('account_no')
    elif isinstance(_accts_list, dict):
        _acct = _accts_list.get(account) or {}
        _target_account_no = _acct.get('account_id') or _acct.get('account_no')
    if not _target_account_no:
        _target_account_err = (f"không có account_id cho label '{account}' trong "
                               f"secrets/trading_bot_accounts.json")
except Exception as _e:
    _target_account_err = f"đọc secrets/trading_bot_accounts.json lỗi: {type(_e).__name__}: {_e}"
if os.path.exists(dnse_raw_file) and _target_account_err:
    # Chi tiết lỗi (path/exception) CHỈ đi kênh ops — báo cáo gửi nhà đầu tư chỉ nhận câu trung tính.
    _skip_msg = f"eod_trading_report: BỎ đối soát FILL-vs-STATE ({account} {plan_date}): {_target_account_err}"
    print(_skip_msg, file=sys.stderr)
    try:
        import subprocess
        subprocess.run([os.path.join(wc_root, 'mike', 'bin', 'notify.sh'), '🟡 ' + _skip_msg],
                       timeout=60, capture_output=True)
    except Exception as _ne:
        print(f"eod_trading_report: notify.sh lỗi: {type(_ne).__name__}: {_ne}", file=sys.stderr)
elif os.path.exists(dnse_raw_file):
    reconciled = True
    with open(dnse_raw_file, encoding='utf-8') as f:
        for line in f:
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            # Chỉ giữ record CỦA account này (dnse_raw chứa cả SpaceX+ZaloPay); thiếu account_no ⇒ loại
            if str(rec.get('account_no') or '') != str(_target_account_no):
                continue
            kind = rec.get('kind')
            seen = []
            if kind == 'orders':
                seen = rec.get('payload', {}).get('orders') or []
            elif kind == 'place_order':
                r = rec.get('payload', {}).get('resp') or {}
                if r.get('id') is not None:
                    seen = [r]
            for o in seen:
                oid, sym = o.get('id'), o.get('symbol')
                if oid is None or sym not in plan_tickers:
                    continue
                latest_by_oid[oid] = o  # ghi đè -> giữ bản ghi MỚI NHẤT mỗi order id thật
    for o in latest_by_oid.values():
        fq = o.get('fillQuantity') or 0
        if fq > 0:
            sym = o.get('symbol')
            real_filled_by_ticker[sym] = real_filled_by_ticker.get(sym, 0) + fq

state_filled_by_ticker = {}
for oid, p in parents.items():
    o = orders_by_id.get(oid, {})
    sym = o.get('ticker')
    if sym:
        state_filled_by_ticker[sym] = state_filled_by_ticker.get(sym, 0) + p.get('filled', 0)

# Lệnh tay ĐÃ KHAI + broker xác nhận (mike/bin/manual_actions.py, 29/10): hiện ℹ️, không 🚨; chỉ
# phần dư KHÁC khai mới escalate (leg 2 dưới đây + leg 3). Không có file sổ ⇒ không import gì, y hệt
# bản cũ. Sổ hỏng ⇒ 1 dòng ⚠️ trung tính trong báo cáo (bản SpaceX gửi nhà đầu tư: không lộ exception),
# lý do THẬT ra stderr ⇒ log (§29); lệnh tay khi đó hiện như lệch — fail-closed.
_manual_key, manual_lines = {}, []
_manual_file = (os.environ.get('MIKE_MANUAL_ACTIONS_FILE')
                or os.path.join(wc_root, 'data', 'user_manual_actions.json'))
try:
    if not os.path.exists(_manual_file):
        raise FileNotFoundError
    sys.path.insert(0, os.path.join(wc_root, 'mike', 'bin'))
    import manual_actions
    from broker_fill_confirm import account_no_for
    _acct_no = account_no_for(wc_root, account)
    _manual_key = manual_actions.by_key(manual_actions.gate_fills(
        account, _acct_no, '', plan_date, path=_manual_file).get(plan_date, []))
    manual_lines = manual_actions.report_lines(account, _acct_no, plan_date, path=_manual_file)
except FileNotFoundError:
    pass
except Exception as e:
    print(f"manual_actions: KHÔNG đọc được sổ lệnh tay ({account} {plan_date}) — "
          f"{type(e).__name__}: {e}", file=sys.stderr)
    manual_lines = ["⚠️ Chưa đối chiếu được sổ lệnh tay đã khai hôm nay — đội vận hành đang kiểm tra; "
                    "lệnh tay (nếu có) hiện như lệch bên dưới."]
_manual_by_sym = {}
for (_t, _s), _q in _manual_key.items():
    _manual_by_sym[_t] = _manual_by_sym.get(_t, 0) + _q

mismatches = []
if reconciled:
    for sym in plan_tickers:
        real = real_filled_by_ticker.get(sym, 0)
        internal = state_filled_by_ticker.get(sym, 0)
        if _manual_by_sym.get(sym) and real - internal == _manual_by_sym[sym]:
            continue          # phần lệch = đúng KL lệnh tay đã khai
        if real != internal:
            mismatches.append((sym, internal, real, real - internal))

# ---- LEG 3: statement DNSE tự phát hành (email ~16:30 ICT) -------------------
# Hai leg trên (state.json, dnse_raw) ĐỀU do tiến trình bot của mình ghi ⇒ cùng chết chung khi
# bot lỗi/bị kill, và cả hai đều MÙ với fill trên mã ngoài plan (leg dnse_raw lọc thẳng
# `sym not in plan_tickers`). Leg 3 đi qua đường dữ liệu khác hẳn: file DNSE tự phát hành.
# Fail-safe tuyệt đối: report chạy 19:10 ICT còn email tới ~16:30 — nhưng nếu email trễ/thiếu
# thì chỉ in 1 dòng "bỏ qua", KHÔNG được làm hỏng báo cáo (coding_guidelines §27 + skill
# dnse-fill-reconciliation). Chi tiết cơ chế: mike/bin/broker_fill_confirm.py.
broker_lines = []
broker_escalate = []
try:
    sys.path.insert(0, os.path.join(wc_root, 'mike', 'bin'))
    from broker_fill_confirm import load_broker_fills, reconcile_lines

    plan_by_key = {}
    for o in orders_by_id.values():
        k = (o.get('ticker'), o.get('side'))
        if k[0] and k[1]:
            plan_by_key[k] = plan_by_key.get(k, 0) + (o.get('qty') or 0)
    state_by_key = {}
    for oid, p in parents.items():
        o = orders_by_id.get(oid, {})
        k = (o.get('ticker'), o.get('side'))
        if k[0] and k[1]:
            state_by_key[k] = state_by_key.get(k, 0) + p.get('filled', 0)

    _bk = load_broker_fills(plan_date, account, wc_root)
    broker_lines = manual_lines + reconcile_lines(_bk, plan_by_key, state_by_key,
                                                  *([_manual_key] if _manual_key else []))
    if _bk.available:
        # CHỈ escalate khi hai nguồn ĐỘC LẬP bất đồng (nghi bug/lệnh ngoài luồng). Khớp thiếu
        # so với kế hoạch KHÔNG escalate — đó là thanh khoản mỏng, hành vi thị trường bình
        # thường (ca TV1 2026-08-11), escalate sẽ thành báo động giả mỗi phiên.
        for k in set(plan_by_key) | set(state_by_key) | set(_bk.by_key):
            real, internal = _bk.qty(*k), state_by_key.get(k, 0)
            if _manual_key.get(k) and real - internal == _manual_key[k]:
                real -= _manual_key[k]
            if real != internal or (k not in plan_by_key and real > 0):
                broker_escalate.append({'ticker': k[0], 'side': k[1],
                                        'state_filled': internal, 'broker_filled': real,
                                        'in_plan': k in plan_by_key})
except Exception as e:
    broker_lines = manual_lines + [f"ℹ️ Đối soát broker-statement (leg 3): bỏ qua — lỗi {type(e).__name__}."]

rows = []
tot_value_planned = 0
tot_value_filled = 0
tot_buy_value = tot_sell_value = 0
n_buy = n_sell = 0
n_full = n_partial = n_zero = 0
n_buy_full = n_buy_partial = n_buy_zero = 0
n_sell_full = n_sell_partial = n_sell_zero = 0

for oid, p in parents.items():
    o = orders_by_id.get(oid, {})
    ticker = o.get('ticker', oid)
    side = o.get('side', '?')
    qty_plan = o.get('qty', 0)
    ref_price = o.get('ref_price', 0)
    filled = p.get('filled', 0)

    fills = [c for c in p.get('children', []) if c.get('filled')]
    # Lệnh ATC/MP: child 'price' = None (bot không đặt giá) ⇒ lấy averagePrice DNSE theo order id
    # thật. Không có nguồn giá nào ⇒ bỏ child đó khỏi bình quân thay vì crash cả báo cáo (sự cố
    # 2026-10-16: SELL-*-AUTOEXIT-CAPIT ATC làm mất toàn bộ phần giao dịch ở cả 2 account).
    def _fill_px(c):
        if c.get('price'):
            return c['price']
        try:
            b = latest_by_oid.get(int(c.get('oid')))
        except (TypeError, ValueError):
            b = None
        return (b or {}).get('averagePrice') or None
    priced = [(c['filled'], _fill_px(c)) for c in fills]
    priced = [(q, px) for q, px in priced if px]
    if priced:
        avg_price = sum(q * px for q, px in priced) / sum(q for q, _ in priced)
    else:
        avg_price = 0

    value_filled = filled * avg_price
    value_planned = qty_plan * ref_price
    tot_value_planned += value_planned
    tot_value_filled += value_filled

    pct = 100.0 * filled / qty_plan if qty_plan else 0
    if filled == 0:
        _cat = 'zero'
    elif filled >= qty_plan:
        _cat = 'full'
    else:
        _cat = 'partial'

    if side == 'buy':
        n_buy += 1
        tot_buy_value += value_filled
        if _cat == 'full': n_buy_full += 1
        elif _cat == 'partial': n_buy_partial += 1
        else: n_buy_zero += 1
    elif side == 'sell':
        n_sell += 1
        tot_sell_value += value_filled
        if _cat == 'full': n_sell_full += 1
        elif _cat == 'partial': n_sell_partial += 1
        else: n_sell_zero += 1

    if _cat == 'full': n_full += 1
    elif _cat == 'partial': n_partial += 1
    else: n_zero += 1

    rows.append({
        'ticker': ticker, 'side': side, 'qty_plan': qty_plan, 'filled': filled,
        'pct': pct, 'avg_price': avg_price, 'value': value_filled, 'dcf': _dcf_str(o),
        'dd': _dd_str(o)
    })

rows.sort(key=lambda r: -r['value'])

lines = []
lines.append(f"📊 **EOD Trading Report — {account} ({plan_date})**")
lines.append("")

# Tình trạng danh mục (PM view: sleeve BAL/PARK/LAG/CAPIT/Discretionary + corp action sắp tới).
# Chạy như subprocess độc lập, fail-safe: lỗi/không dữ liệu → 1 dòng cảnh báo, không crash report.
PORTFOLIO_BLOCK_MISSING = ("⚠️ Chưa có bảng tình trạng danh mục cho báo cáo hôm nay — đội vận hành "
                           "đang kiểm tra.")
try:
    import subprocess
    _ps = subprocess.run(
        [sys.executable, os.path.join(wc_root, "mike", "bin", "portfolio_status.py"),
         "--account", account, "--date", plan_date],
        # 60s → 600s (K1, 2026-10-10): portfolio_status nay gọi công cụ tỉ suất §21 (đo ~110-145s,
        # phần lớn là ~29 truy vấn bq) thay vì tự tính trên costPrice.
        capture_output=True, text=True, cwd=wc_root, timeout=600,
    )
    # stderr của portfolio_status mang LÝ DO THẬT của từng mã không có tỉ suất ⇒ phải vào log cron
    # (stdout của khối này là nội dung báo cáo, stderr thì không). Chỉ chuyển các dòng của chính
    # nó và của công cụ tỉ suất — bỏ FutureWarning/UserWarning của thư viện google.
    for _el in _ps.stderr.splitlines():
        if _el.startswith(("portfolio_status:", "ℹ️", "⚠️")):
            print(_el, file=sys.stderr)
    if _ps.returncode == 0 and _ps.stdout.strip():
        lines.extend(_ps.stdout.splitlines())
        lines.append("")
    else:
        # Báo cáo này đi tới nhà đầu tư (bản SpaceX): KHÔNG in tên script, lệnh hay thông báo lỗi
        # nội bộ vào nội dung. Lý do THẬT ra stderr ⇒ logs/eod_trading_report.log.
        print("portfolio_status: KHÔNG ra khối danh mục (" + account + " " + plan_date + ") — "
              + (_ps.stderr.strip().splitlines()[-1] if _ps.stderr.strip() else "không in gì ra stderr")
              + f" [rc={_ps.returncode}]", file=sys.stderr)
        lines.append(PORTFOLIO_BLOCK_MISSING)
        lines.append("")
except Exception as _e:
    print(f"portfolio_status: KHÔNG gọi được ({account} {plan_date}) — {type(_e).__name__}: {_e}",
          file=sys.stderr)
    lines.append(PORTFOLIO_BLOCK_MISSING)
    lines.append("")

if mismatches:
    lines.append("")
    lines.append("🚨 **CẢNH BÁO ĐỐI SOÁT — FILL THẬT (broker) ≠ STATE NỘI BỘ** — "
                  "khả năng có tiến trình chạy trùng hoặc lỗi đồng bộ:")
    for sym, internal, real, diff in sorted(mismatches, key=lambda x: -abs(x[3])):
        lines.append(f"  ⚠️ {sym}: state báo {internal:,} nhưng broker thật khớp "
                      f"{real:,} (lệch {diff:+,})")
    lines.append("👉 Kiểm tra ngay — xem có process bot_execute.py trùng lặp, "
                  "hoặc đối chiếu dnse_raw_{}.jsonl thủ công.".format(plan_date))
    lines.append("")
elif reconciled:
    lines.append("✅ Đối soát broker: fill thật khớp đúng state nội bộ, không lệch.")
    lines.append("")
elif os.path.exists(dnse_raw_file) and _target_account_err:
    lines.append("⚠️ Chưa đối chiếu được số liệu khớp lệnh hôm nay với công ty chứng khoán — "
                 "đội vận hành đang kiểm tra.")
    lines.append("")
else:
    lines.append("ℹ️ Không đối soát được (không có dnse_raw log — bình thường nếu account paper).")
    lines.append("")
for _bl in broker_lines:
    lines.append(_bl)
if broker_lines:
    lines.append("")
# Bảng tổng hợp giao dịch (viết cho người đọc, không liệt kê từng lệnh khi không có gì bất thường)
lines.append(f"Tổng lệnh: **{len(rows)}** ({n_buy} mua / {n_sell} bán) | "
             f"Khớp đủ: {n_full} | Khớp một phần: {n_partial} | Chưa khớp: {n_zero}")
lines.append("")
lines.append("| Chiều | Lệnh | Khớp đủ | Khớp thiếu | Chưa khớp | Giá trị |")
lines.append("|-------|:----:|:-------:|:----------:|:---------:|--------:|")
if n_buy > 0:
    lines.append(f"| Mua   | {n_buy} | {n_buy_full} | {n_buy_partial} | {n_buy_zero} | "
                 f"{tot_buy_value/1e6:,.1f}M |")
if n_sell > 0:
    lines.append(f"| Bán   | {n_sell} | {n_sell_full} | {n_sell_partial} | {n_sell_zero} | "
                 f"{tot_sell_value/1e6:,.1f}M |")
lines.append("")

# Chỉ liệt kê chi tiết các lệnh ĐÁNG CHÚ Ý: chưa khớp, khớp thiếu, hoặc có chú thích DCF/DD
notable = [r for r in rows if r['filled'] < r['qty_plan'] or r.get('dcf') or r.get('dd')]
if notable:
    lines.append("**Chi tiết đáng chú ý:**")
    for r in notable:
        if r['filled'] > 0:
            side_disp = 'MUA' if r['side'] == 'buy' else 'BÁN'
            lines.append(f"  • {side_disp} {r['ticker']}: {r['filled']:,}/{r['qty_plan']:,} "
                         f"({r['pct']:.0f}%) @ {r['avg_price']:,.0f}đ → {r['value']/1e6:,.1f}M")
        else:
            side_disp = 'mua' if r['side'] == 'buy' else 'bán'
            lines.append(f"  • ⚠️ {side_disp} {r['ticker']}: 0/{r['qty_plan']:,} — KHÔNG khớp")
        if r.get('dcf'):
            lines.append(f"     ↳ {r['dcf']}")
        if r.get('dd'):
            for _dl in str(r['dd']).splitlines():
                lines.append(f"     ↳ {_dl.strip()}")
    lines.append("")

if any(r.get('dcf') for r in rows) and DCF_DISCLAIMER:
    lines.append(f"ℹ️ _{DCF_DISCLAIMER}_")
if any(r.get('dd') for r in rows) and DD_DISCLAIMER:
    lines.append(f"ℹ️ _{DD_DISCLAIMER}_")

lines.append("")
fill_rate = 100 * tot_value_filled / tot_value_planned if tot_value_planned else 0
lines.append(f"**Tổng giá trị giao dịch: {tot_value_filled/1e6:,.1f}M / kế hoạch {tot_value_planned/1e6:,.1f}M "
             f"({fill_rate:.0f}%)**")

print("\n".join(lines))

# Ghi mismatch ra file máy-đọc-được (nếu có) để bash phía dưới quyết định có kích hoạt
# kiểm toán độc lập hay không — tách khỏi text Discord để không phải parse markdown.
mismatch_file = os.path.join(os.path.dirname(state_file), f'eod_mismatch_{account}_{plan_date}.json')
if mismatches or broker_escalate:
    # Leg 3 dùng LẠI đúng cơ chế escalate sẵn có (file cờ → dispatch risk-auditor bên dưới),
    # không dựng đường escalate thứ hai song song.
    with open(mismatch_file, 'w', encoding='utf-8') as f:
        json.dump({'account': account, 'plan_date': plan_date,
                   'mismatches': [{'ticker': s, 'state_filled': i, 'broker_filled': r, 'diff': d}
                                  for s, i, r, d in mismatches],
                   'broker_statement_mismatches': broker_escalate}, f, ensure_ascii=False, indent=2)
elif os.path.exists(mismatch_file):
    os.remove(mismatch_file)  # ngày trước có lệch, hôm nay sạch -> dọn cờ cũ
PYEOF
)"
REPORT_RC=$?
exec 2>&3 3>&-
cat "$_report_err" >&2
_report_why="$(grep -v '^[[:space:]]*$' "$_report_err" | tail -n 3 | tr '\n' ' ')"
rm -f "$_report_err"
# Khối trên lỗi ⇒ KHÔNG giao bản 'full' thiếu phần giao dịch, và KHÔNG đi qua _deliver_eod (sổ giao ghi
# "delivered" sẽ làm check_report_cadence thôi đòi báo cáo thật). Exit khác 0 để chạy lại được.
if [ "$REPORT_RC" -ne 0 ] || [ -z "$REPORT" ]; then
  echo "eod_trading_report: khối dựng báo cáo giao dịch LỖI rc=$REPORT_RC ($ACCOUNT $PLAN_DATE) — KHÔNG giao báo cáo. ${_report_why}" >&2
  _report_payload="$(python3 -c 'import json,sys; print(json.dumps({"account": sys.argv[1], "plan_date": sys.argv[2], "rc": sys.argv[3], "reason": sys.argv[4][-400:]}, ensure_ascii=False))' \
    "$ACCOUNT" "$PLAN_DATE" "$REPORT_RC" "$_report_why")"
  "$ROOT/bin/append_event.sh" Mafee error "eod-trading-report-render-failed" "$_report_payload" || \
    echo "eod_trading_report: KHÔNG ghi được bus event eod-trading-report-render-failed ($ACCOUNT $PLAN_DATE)" >&2
  if [ "$ACCOUNT" = "SpaceX" ]; then
    MSG="🟡 **Báo cáo giao dịch ngày — SpaceX ($PLAN_DATE)** — Báo cáo đang được xử lý, dữ liệu giao dịch trong ngày chưa sẵn sàng để tổng hợp. Đội ngũ sẽ cập nhật báo cáo đầy đủ ngay khi hoàn tất."
  else
    MSG="🔴 **EOD $ACCOUNT ($PLAN_DATE)** — khối dựng báo cáo giao dịch LỖI (rc=$REPORT_RC), báo cáo CHƯA được giao; đối soát lệch fill chưa chạy. Lỗi thật: ${_report_why:-không có stderr}"
  fi
  echo "$MSG"
  "$ROOT/bin/notify_thread.sh" "$MSG" "$TRADING_REPORT_THREAD" || \
    echo "eod_trading_report: KHÔNG gửi được cảnh báo render-failed ($ACCOUNT $PLAN_DATE)" >&2
  exit 1
fi

# DC-book NEUTRAL waterfall (paper sleeve) MOVED OUT 2026-07-07 — user mandate: mọi
# paper-trading report gộp về MỘT nhóm (Paper Programs Daily Report,
# bin/paper_programs_daily_report.sh) để tránh trùng lặp giữa các kênh. Nó đã có mặt đầy
# đủ ở đó (registry chương trình #1) — không cần render lại ở đây nữa.

_dt5g_warn_set
FULL_REPORT="${DT5G_WARN:+$DT5G_WARN

}$REPORT

$NAV_SECTION$(_dt_gate_block)$(_hit_details_block)"
FULL_REPORT="$(printf '%s' "$FULL_REPORT" | _investor_polish)"

echo "$FULL_REPORT"
DELIVERY_RC=0
_deliver_eod "$FULL_REPORT" || DELIVERY_RC=$?

# Phương án B (user duyệt 2026-07-02): kiểm toán độc lập CÓ ĐIỀU KIỆN — chỉ kích hoạt
# risk-auditor khi đối soát cơ học phía trên đã phát hiện lệch, không chạy tốn kém mỗi
# ngày. Dispatch headless (không phải Agent() — cron không có phiên Claude sống).
#
# Post-condition check (khảo sát vận hành 2026-08-01, mike/kb/dispatch_output_contract.md):
# label gắn ngày (account+plan_date) dùng 1 lần, không có "lần gọi lại đúng label" tự nhiên —
# thay vào đó SWEEP marker CŨ mỗi lần script này chạy (hàng ngày), đúng mẫu ops_autofix.sh's
# STARTED_ISO/CONFIRM cache. Đặt TRƯỚC block dispatch mới để không tự confirm nhầm bằng
# chính lần dispatch hôm nay.
_MISMATCH_MARKER="$ROOT/state/autofix/eod-mismatch-${ACCOUNT}.started_iso"
if [ -s "$_MISMATCH_MARKER" ]; then
  _prev_started="$(cat "$_MISMATCH_MARKER" 2>/dev/null || true)"
  if [ -n "$_prev_started" ] && ! python3 "$ROOT/bin/mike_json.py" has-event "$ROOT/bus" Spyros \
       "$_prev_started" "finding:eod-mismatch-audit: $ACCOUNT" >/dev/null 2>&1; then
    "$ROOT/bin/notify.sh" "🟡 eod_trading_report ($ACCOUNT): kiểm toán risk-auditor cho lệch đối soát TRƯỚC ($_prev_started) chưa thấy finding xác nhận — có thể đã lạc đề/chết im." >/dev/null 2>&1 || true
  fi
  rm -f "$_MISMATCH_MARKER"   # đã kiểm 1 lần, không lặp cảnh báo mỗi ngày cho cùng 1 marker cũ
fi
MISMATCH_FILE="$WC_ROOT/data/execution_logs/eod_mismatch_${ACCOUNT}_${PLAN_DATE}.json"
if [ -f "$MISMATCH_FILE" ]; then
  _discord_thread="trading_report"
  "$ROOT/bin/notify_thread.sh" "🔍 Phát hiện lệch đối soát — tự động kích hoạt kiểm toán độc lập (risk-auditor)..." "$_discord_thread" 2>/dev/null || true
  mkdir -p "$ROOT/state/autofix"
  date -u +%Y-%m-%dT%H:%M:%SZ > "$_MISMATCH_MARKER"
  DISPATCH_FROM=Mafee "$ROOT/bin/dispatch.sh" Spyros \
    "$(cat <<PROMPT
EOD reconciliation vừa phát hiện LỆCH giữa state nội bộ và broker thật cho account $ACCOUNT ngày $PLAN_DATE (xem chi tiết: $MISMATCH_FILE). Bạn là risk-auditor — kiểm toán độc lập việc này:
1. Đọc $MISMATCH_FILE để biết chính xác mã nào lệch bao nhiêu.
2. Tự đối chiếu lại độc lập từ dnse_raw_${PLAN_DATE}.jsonl + state.json + plan gốc — xác nhận số liệu đúng như file mismatch báo, KHÔNG tin sẵn.
3. Điều tra nguyên nhân khả dĩ: có process bot_execute.py chạy trùng không (kiểm tra log run_bot*/autoheal* quanh thời điểm), hay lý do khác (cancel/reprice, modify-order quirk DNSE, lỗi đồng bộ khác)?
4. Đánh giá tác động: lệch làm portfolio vượt giới hạn trading_rules.json nào không (concentration, gross exposure)?
5. Kết luận rõ: đây có phải sự cố NGHIÊM TRỌNG cần escalate ngay cho user, hay là sai lệch nhỏ/false-positive của chính cơ chế đối soát (vd do lệnh bị modify đổi order id, dedup sai)?
Báo cáo ngắn gọn lên bus + Discord Trading report topic (bin/notify_thread.sh "<msg>" trading_report). BẮT BUỘC (hợp đồng đầu ra máy đọc được, xem mike/kb/dispatch_output_contract.md): kết thúc bằng đúng lệnh sau, nguyên văn topic — mike/bin/append_event.sh Spyros finding "eod-mismatch-audit: $ACCOUNT" "<JSON: plan_date, ket_luan, muc_do_nghiem_trong>". Đây là kiểm toán READ-ONLY — không sửa code/state/lệnh gì.
PROMPT
)" --bg --thread "$_discord_thread" --timeout 900 2>&1 || true
fi
exit "$DELIVERY_RC"
