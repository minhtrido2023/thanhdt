# Code quality weekly — 2026-11-29

File đã quét: 25 (nguồn manifest T0-T2, T0 xếp đầu; hot-core round-robin: /home/trido/thanhdt/WorkingClaude/trading_bot/config.py)
Finding: 17 (từ 18 trước verify)

## deploy_golive_dt5g_v4/golive_recommend_v23.py:994 — correctness (high)
- Owner đề xuất: Taylor
- Rổ CAPIT chỉ có 1-2 mã vẫn được phát lệnh với toàn bộ vốn sleeve. Engine backtest và paper đều đứng ngoài khi dưới 3 mã.
- Bằng chứng: golive dòng 992-996: `if not e.empty: ... pick = g if len(g)>=3 else (c if len(c)>=3 else e); basket = sorted(pick['ticker'])`, không có chặn len<3. `pt_v22_dt5g.py`: `if len(names) < 3: continue`. `pt_capitulation_shadow.py:134`: `if len(pick)>=3` (nhánh còn lại ghi 'stay cash'). MD dòng 1572 in 'Basket: <3 mã quality đạt chuẩn — sleeve không kích hoạt' nhưng chỉ khi basket rỗng. Hậu quả: pool còn 1 mã sau khi loại cờ DD hoặc loại tay thì `capit_slot_target_vnd = _tot/1`, tức dồn cả sleeve vào một mã; đòn bẩy CAPIT cũng có thể áp (`_lever_active` chỉ đòi `basket` khác rỗng).
- Hướng sửa đề xuất: Sau khi lọc, nếu len(pick) < 3 thì để basket=[] và ghi lý do vào status/MD, khớp luật của engine. Nếu việc giao dịch rổ 1-2 mã là cố ý thì sửa dòng MD và ghi rõ quyết định.
- Đã qua verify độc lập: sống sót phản biện.

## mike/bin/eod_trading_report.sh:508 — correctness (medium)
- Owner đề xuất: Wags
- Khối Python dựng báo cáo giao dịch lỗi thì rc bị bỏ qua: báo cáo thiếu toàn bộ phần giao dịch vẫn được đưa đi giao.
- Bằng chứng: `REPORT="$(python3 - ... << 'PYEOF' ... PYEOF )"` (508-952) không kiểm rc; script chỉ `set -uo pipefail`, không có -e. Sau đó `FULL_REPORT=...$REPORT...$NAV_SECTION` rồi `_deliver_eod "$FULL_REPORT"` (969). Comment ở dòng 774-775 ghi sự cố 2026-10-16 một crash trong khối này 'làm mất toàn bộ phần giao dịch ở cả 2 account'. Khi crash, file eod_mismatch cũng không được ghi, nên kiểm toán lệch fill không chạy.
- Hướng sửa đề xuất: Bắt rc của lệnh gán REPORT. rc khác 0 hoặc REPORT rỗng thì ghi bus error, không giao bản 'full', thoát khác 0 (gửi câu trung tính cho SpaceX).
- Đã qua verify độc lập: sống sót phản biện.

## mike/bin/portfolio_status.py:747 — correctness (medium)
- Owner đề xuất: Wags
- Không đọc được vị thế (None) bị coi như không giữ cổ phiếu nào, và báo cáo không có cảnh báo.
- Bằng chứng: `positions = broker_positions_with_cost(...) if account_no else None; if positions is None: positions = {}`. Hàm trả None khi thiếu dnse_raw_{date}.jsonl hoặc không có bản ghi positions của account. Sau đó bảng 'Cơ cấu danh mục' chỉ còn Trứng vàng và Cash, mục corp action in 'Không có corp action trong 7 ngày tới trên mã đang giữ', rc=0.
- Hướng sửa đề xuất: Khi positions is None, in lý do ra stderr và trả None/rc khác 0 (hoặc in dòng 'chưa đọc được vị thế' thay cho bảng).
- Đã qua verify độc lập: sống sót phản biện.

## mike/bin/portfolio_status.py:1011 — guideline:§29 (medium)
- Owner đề xuất: Wags
- Lỗi tra corp action bị nuốt và báo cáo khẳng định không có sự kiện nào.
- Bằng chứng: `try: ... build_report(asof=date, days_ahead_max=7) except Exception: events = []`, sau đó `else: lines.append("Không có corp action trong 7 ngày tới trên mã đang giữ.")`. Import hoặc file corp_action_daily hỏng thì báo cáo (kể cả bản gửi nhà đầu tư) vẫn khẳng định không có sự kiện.
- Hướng sửa đề xuất: Giữ cờ lỗi, in lỗi thật ra stderr và ghi 'chưa kiểm được corp action' thay vì 'không có'.
- Đã qua verify độc lập: sống sót phản biện.

## mike/bin/dispatch.sh:899 — correctness (medium)
- Owner đề xuất: Wags
- _job_watcher thoát khi job thành OVERDUE, nên cảnh báo zombie 'running quá deadline' gần như không bao giờ chạy tới.
- Bằng chứng: `[ "$jrc" -eq 2 ] || break`. `mike_json.py cmd_job_get` trả 3 khi `running` và quá deadline (`_job_display_status` ra OVERDUE), trả 2 chỉ khi còn trong hạn. Nhánh 🧟 ở dòng 906 đòi `elapsed > TIMEOUT*(MAX_EXT+1)*(RETRIES+1)+900`, trong khi record kẹt (wrapper bị SIGKILL) đã quá `deadline = attempt_start+TIMEOUT` từ lâu và watcher đã break im lặng.
- Hướng sửa đề xuất: Tiếp tục vòng lặp với cả rc 2 và 3 (`case $jrc in 2|3)`); trần elapsed ở dòng 906 vẫn chặn watcher bất tử.
- Đã qua verify độc lập: sống sót phản biện.

## mike/bin/bq_freshness_check.sh:991 — correctness (medium)
- Owner đề xuất: Wags
- Chốt 'artifact tươi' không kiểm data/golive_v23_status.json, trong khi golive ghi CSV trước status.json.
- Bằng chứng: golive_recommend_v23.py ghi CSV ở dòng 1302, status.json mới ghi ở 1404. `_run_pipeline` chỉ WARN khi script lỗi. `_assert_fresh_artifact` chỉ áp cho golive_state_today.json và golive_v23_recommendations_*.csv (991-994). Golive chết giữa hai lần ghi thì DollarBill vẫn được dispatch, CAPIT_STATE (dòng 1122-1137) và các consumer đọc status của phiên trước.
- Hướng sửa đề xuất: Thêm `_assert_fresh_artifact` cho `$WORKDIR/data/golive_v23_status.json`.
- Đã qua verify độc lập: sống sót phản biện.

## mike/bin/dispatch.sh:668 — guideline:§29 (low)
- Owner đề xuất: Wags
- Fallback provider sang claude nuốt lỗi dispatch nhưng vẫn báo 'đã fallback' và coi job đã xử lý.
- Bằng chứng: `DISPATCH_FROM="$from" "${_fb_argv[@]}" >> ... 2>&1 || true`, rồi notify '— đã fallback NGAY sang claude' và `return 0`. Nếu dispatch con bị circuit breaker (exit 4), round-cap (7) hay lỗi khác chặn thì không job nào chạy, record gốc ở provider_fallback.
- Hướng sửa đề xuất: Bắt rc của lệnh con; khác 0 thì báo lỗi kèm rc và return 1 để đi đường fail thường.

## mike/bin/mike_json.py:2158 — correctness (low)
- Owner đề xuất: Wags
- job-cancel trả 'already <st> — nothing to cancel' với rc 0 cho cả trạng thái còn sống (retrying, usage_limited, maxturns_pending).
- Bằng chứng: `if st != "running": print(...); sys.exit(0)`, trong khi LIVE_STATUSES gồm retrying/usage_limited/provider_fallback/maxturns_pending. Với usage_limited/maxturns_pending, bus/pending_resumes vẫn dispatch lại sau khi người vận hành tưởng đã huỷ.
- Hướng sửa đề xuất: Chỉ trả 0 cho TERMINAL_STATUSES; với trạng thái chờ resume thì xoá bản ghi pending hoặc từ chối với rc khác 0 và nói rõ.

## mike/bin/plan_gate_recovery.py:214 — correctness (low)
- Owner đề xuất: Wags
- unsent_plans chỉ xét approved_by, bỏ qua bí danh approved_by_user.
- Bằng chứng: `if not json.loads(...).get("approved_by"): out.append(a)`. late_plan_catchup.sh dòng 40 dùng `p.get('approved_by') or p.get('approved_by_user')`. Plan đã duyệt bằng bí danh và không có marker gửi sẽ bị báo '🚨 chưa duyệt ⇒ bot HOLD' sai.
- Hướng sửa đề xuất: Dùng `plan_presence.approval()` (gate của executor) hoặc xét cả approved_by_user.

## mike/bin/plan_gate_recovery.py:355 — correctness (low)
- Owner đề xuất: Wags
- _send_direct bỏ qua rc của send_plan_report: gửi hỏng vẫn ghi result ok và exit 0.
- Bằng chứng: `rc, out = run([... send_plan_report.sh ...]); steps.append(...)` rồi `_retry_done(nxt, rec, tag, steps, None, warn=note)`; err luôn None nên tin báo ✅. Nhánh late_plan_catchup ngay trên thì có truyền lỗi khi rc khác 0.
- Hướng sửa đề xuất: Gom các rc khác 0 (kèm out) thành err truyền vào _retry_done.

## trading_bot/config.py:341 — correctness (low)
- Owner đề xuất: Taylor
- `overrides.mode` của account bị ghi đè âm thầm bởi mode chung.
- Bằng chứng: `eff.update(overrides)` rồi `eff["mode"] = p["mode"] or cfg["mode"]`; DEFAULTS cam kết 'per-account override được' và 'override bất kỳ khóa nào'. Với overrides={"mode":"paper"}, p.mode=None, global 'live' thì account chạy LIVE mà không có cảnh báo ('mode' là khoá hợp lệ).
- Hướng sửa đề xuất: `eff['mode'] = p['mode'] or overrides.get('mode') or cfg['mode']`, hoặc raise khi overrides chứa mode.

## trading_bot/config.py:321 — correctness (low)
- Owner đề xuất: Taylor
- Thông báo tạo file mặc định in ra stdout, trái chính lý do đã chuyển cảnh báo khoá lạ sang stderr.
- Bằng chứng: Dòng 321 và 389: `print(f"[config] tạo file ... {path}")` không có file=sys.stderr; comment dòng 333-336 nói stdout của live_dnse_labels() được cron word-split thành danh sách account. Chạy trên cây thiếu secrets (worktree/máy mới) sẽ sinh nhãn account rác.
- Hướng sửa đề xuất: Thêm file=sys.stderr cho hai print này.

## mike/bin/preflight_check.sh:79 — dead-code (low)
- Owner đề xuất: Wags
- Biến nav_b không được dùng nhưng có thể làm crash cả khối kiểm plan.
- Bằng chứng: `nav_b = (d.get("nav_basis") or {}).get("account_nav", 0) / 1e9`; trong heredoc, dòng print (203) không dùng nav_b. Plan có `"account_nav": null` sẽ gây TypeError, PLAN_INFO rỗng, preflight RED dù plan không sao.
- Hướng sửa đề xuất: Xoá dòng nav_b.

## mike/bin/preflight_check.sh:393 — correctness (low)
- Owner đề xuất: Wags
- Nội dung các dòng kết quả được nội suy vào mã nguồn `python3 -c` để dựng JSON.
- Bằng chứng: `python3 -c "import json; print(json.dumps($(printf '[%s]' ... printf '"%s",' "${LINES[@]}" ...)))" || echo '[]'`. LINES chứa đuôi log refresh (`_rwhy`) và lỗi thật; có dấu nháy kép hoặc backslash thì cú pháp hỏng và bus event ghi checks=[] đúng lúc cần bằng chứng, và văn bản log được thực thi như mã Python.
- Hướng sửa đề xuất: Truyền LINES qua argv: `python3 -c 'import json,sys; print(json.dumps(sys.argv[1:]))' "${LINES[@]}"`.

## mike/bin/portfolio_status_selfcheck.py:164 — correctness (low)
- Owner đề xuất: Wags
- Assertion §12 'SpaceX và ZaloPay cho output khác nhau' không bao giờ fail được.
- Bằng chứng: `check(..., out_sx != out_zp)`; build_output luôn in header `TÌNH TRẠNG DANH MỤC — {account} ({date})` có tên account, nên hai chuỗi khác nhau kể cả khi vị thế bị đọc lẫn account.
- Hướng sửa đề xuất: Bỏ ca này (ca 5 đã kiểm lọc account bằng fixture) hoặc so tập vị thế với fixture hai account.

## mike/bin/portfolio_status_selfcheck.py:145 — guideline:§23 (low)
- Owner đề xuất: Wags
- Các ca khung chạy build_output trên dữ liệu production mà không stub sổ lô, dù đã có stub _no_ledger.
- Bằng chứng: Dòng 145, 155, 162-163, 172, 324 chỉ truyền returns_fn và lag_lots_fn, không truyền `ledger_split_fn=_no_ledger`, nên gọi `ledger_book_split` → `park_holdings`. Docstring `_no_ledger` ghi park_holdings gọi broker LIVE; kết quả selfcheck phụ thuộc broker/mạng.
- Hướng sửa đề xuất: Truyền ledger_split_fn=_no_ledger cho các ca khung.

## mike/bin/report_v2/build.py:1004 — code-smell:Duplicated Code (low)
- Owner đề xuất: Wags
- build_quarterly chép tay khung weekly/monthly và đã lệch: thiếu cột tiết kiệm và mục 'Hiệu suất lũy kế'.
- Bằng chứng: Weekly (793) và monthly (409) gọi `savings_cols(...)`; quarterly dựng thẳng `cx.tbl(["Giai đoạn", ...], per_rows)`. Md weekly (913) và monthly (588) có `S.period_table_md`; md quarterly (1123-1134) không có. Công thức per_rows lặp 3 lần, parse ngược `float(r[4].replace(...))` lặp 4 lần.
- Hướng sửa đề xuất: Gọi savings_cols và period_table_md trong build_quarterly (nếu việc thiếu không cố ý); tách helper dựng per_rows.

## File đã đọc kỹ, không có vấn đề (13)
- anomaly_gate.py
- bull_div_boost.py
- dna_report.py
- mike/bin/book_clearing.py
- mike/bin/dd_price_zone_watch.py
- mike/bin/derivative_margin.py
- mike/bin/gate_block_question.py
- mike/bin/hnx_transfer_reminder.py
- mike/bin/hose_membership_refresh.py
- mike/bin/incident_lookup.py
- mike/bin/late_plan_catchup.sh
- mike/bin/plan_presence.py
- mike/bin/prune_depth_gate.py