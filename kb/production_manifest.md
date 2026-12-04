---
kind: reference
title: Production manifest ARIA — tự sinh, ĐỪNG sửa tay
generated_by: python3 mike/bin/production_manifest.py
generated_at: 2026-12-04T22:28:15Z
---

# Production manifest (auto-generated — sửa `mike/bin/production_manifest.py`, không sửa file này)

Tái sinh: `cd /home/trido/thanhdt/WorkingClaude && python3 mike/bin/production_manifest.py` · Kiểm drift: `bash mike/bin/production_manifest_selfcheck.sh` (lệch bản commit = FAIL).

**847 file** — T0 money-path **212** · T1 dữ liệu/regime/paper **141** · T2 fleet-ops **101** · T3 selfcheck **393** · gốc: 184 (systemd: ok).

Phương pháp: gốc = `crontab -l` + systemd user units + hook `.claude/settings*.json`; đóng bao AST import + tham chiếu exec `*.py|*.sh` resolve ra file có thật, lặp tới điểm bất động. Tầng = nhỏ nhất theo các gốc với tới, KHÔNG đi xuyên entry script của gốc khác (và dispatch.sh với gốc ngoài T2) — tầng blast radius thuần nằm ở `blast_tier` trong JSON. T3 = selfcheck ngoài bao đóng import/exec trực tiếp file T0–T2. Loại trừ: mike_paseo/, wt-*/ (mọi worktree), .claude/worktrees/, venv/__pycache__/node_modules.

**Giới hạn (không thấy được cơ học):** script do agent tự chọn khi được dispatch, kể cả script được NÊU TÊN trong prompt gửi agent (vd kb_nightly.sh bảo agent chạy data_registry_audit.sh, daily_retro.sh bảo chạy wakeup_audit.py); lệnh nằm trong chuỗi có khoảng trắng không phải `bash -c`/`python3 -c`; đường dẫn ghép từ biến runtime; `importlib.import_module`; import trong hàm tự-kiểm nội tuyến (`def _selfcheck`) CỐ Ý bỏ; file chưa track git CỐ Ý bỏ (liệt kê ở `untracked_refs` trong JSON); file config/dữ liệu (.json). Cạnh `ref` = đường dẫn trong mảng bash.

**Chủ sở hữu + nhịp:** Wags. Lệch = FAIL của `production_manifest_selfcheck.sh` trong `run_selfchecks.sh` ⇒ `weekly_ops_audit.sh` thấy MỖI TUẦN (bộ dò đỏ hằng ngày chỉ báo 1 lần/file vì `known_red`). Thay đổi cố ý (thêm/đổi cron, import mới) ⇒ tái sinh + commit cùng lúc. File không có ở đây KHÔNG chắc chắn là research — manifest là cận dưới của production.

| path | tầng | depth | cách vào | gốc quyết định tầng (+ số gốc khác) |
|---|---|---|---|---|
| `alt_valuation_lens.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+49) |
| `anomaly_gate.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+50) |
| `auto_exit_rules.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `bot_execute.py` | T0 | 0 | exec | cron `10 2 * * 1,3,5` bot_execute.py (+2) |
| `bq_local_cache.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+69) |
| `bull_div_boost.py` | T0 | 3 | import | cron `0 14 * * 1-5` send_plan_report.sh (+26) |
| `capit_episode.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+55) |
| `capit_select_v2.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+4) |
| `cctg_rate_vn.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+58) |
| `close_repair.py` | T0 | 3 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `corp_action_lib.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+60) |
| `cpi_vn.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+55) |
| `custom30.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+1) |
| `custom_basket.py` | T0 | 2 | import | cron `10 12 * * 1-5` eod_trading_report.sh (+1) |
| `dcf_rate_display.py` | T0 | 1 | import | cron `23 18 2-7 * *` fund_bench_cron.sh (+4) |
| `dcf_rstar_refresh.py` | T0 | 0 | exec | cron `23 18 2-7 * *` fund_bench_cron.sh (+3) |
| `dcf_valuation.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+54) |
| `deploy_golive_dt5g_v4/golive_recommend_v23.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+1) |
| `deploy_golive_dt5g_v4/publish_gated_state.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+1) |
| `deploy_golive_dt5g_v4/publish_run_log.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+1) |
| `deposit_rate_vn.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+58) |
| `dna_report.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+36) |
| `dnse_api.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+54) |
| `dt5g_freshness.py` | T0 | 1 | exec | cron `10 12 * * 1-5` eod_trading_report.sh (+1) |
| `edge_health_monitor.py` | T0 | 1 | exec | cron `10 12 * * 1-5` eod_trading_report.sh (+1) |
| `fetch_dnse_khoplenh_email.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+34) |
| `gdp_growth_vn.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+54) |
| `gmail_otp_reader.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+54) |
| `lag_adv_basis.py` | T0 | 2 | import | cron `10 12 * * 1-5` eod_trading_report.sh (+1) |
| `lag_forensic_filter.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+47) |
| `lag_liq_ledger.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh |
| `lag_liquidity_filter.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+1) |
| `lag_live_schedule.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+5) |
| `lag_rating_filter.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+66) |
| `macro_healthcheck.py` | T0 | 1 | exec | cron `0 12 * * 0` sunday_plan_round.sh (+5) |
| `macro_state_live.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+8) |
| `mike/agents/Mafee/push_recommend_v23_to_bq.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh |
| `mike/bin/account_cash_flows.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+35) |
| `mike/bin/append_event.sh` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+73) |
| `mike/bin/apply_book_transfers.py` | T0 | 2 | exec | cron `5 2 * * 1-5` run_bot.sh (+2) |
| `mike/bin/archive_memory.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+73) |
| `mike/bin/auto_exit_inject.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/auto_exit_inject_daily.sh` | T0 | 0 | exec | cron `40 13 * * 1-5` auto_exit_inject_daily.sh |
| `mike/bin/book_clearing.py` | T0 | 2 | import | cron `5 2 * * 1-5` run_bot.sh (+3) |
| `mike/bin/book_transfers_gate.sh` | T0 | 1 | exec | cron `5 2 * * 1-5` run_bot.sh (+2) |
| `mike/bin/bot_heartbeat.sh` | T0 | 0 | exec | cron `*/5 2-7 * * 1-5` bot_heartbeat.sh |
| `mike/bin/bq_freshness_check.sh` | T0 | 0 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh |
| `mike/bin/broker_fill_confirm.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+33) |
| `mike/bin/build_universe_pit.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh |
| `mike/bin/build_universe_pit_quality.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh |
| `mike/bin/bus_question_audit.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+74) |
| `mike/bin/capital_raise_lib.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+34) |
| `mike/bin/cash_identity.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/check_report_cadence.sh` | T0 | 0 | exec | cron `30 1 * * *` check_report_cadence.sh (+3) |
| `mike/bin/clear_books.py` | T0 | 3 | import | cron `5 2 * * 1-5` run_bot.sh (+2) |
| `mike/bin/close_bus_question.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+73) |
| `mike/bin/collect_order_history.py` | T0 | 0 | exec | cron `50 11 * * 1-5` collect_order_history.py |
| `mike/bin/commodity_nowcast_block.py` | T0 | 1 | exec | cron `0 14 * * 1-5` send_plan_report.sh (+1) |
| `mike/bin/compute_active_nav.py` | T0 | 1 | exec | cron `15 13 * * 1-5` compute_active_nav_all.sh (+2) |
| `mike/bin/compute_active_nav_all.sh` | T0 | 0 | exec | cron `15 13 * * 1-5` compute_active_nav_all.sh |
| `mike/bin/compute_jit_unpark.py` | T0 | 1 | exec | cron `40 12 * * 1-5` jit_unpark_daily.sh |
| `mike/bin/compute_park_trim.py` | T0 | 1 | exec | cron `30 12 * * 1-5` park_trim_daily.sh (+1) |
| `mike/bin/corp_action_auto_confirm.py` | T0 | 0 | exec | cron `25 12 * * 1-5` corp_action_auto_confirm.py |
| `mike/bin/corp_action_broker_detect.py` | T0 | 1 | import | cron `25 12 * * 1-5` corp_action_auto_confirm.py |
| `mike/bin/corp_action_daily.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/corp_action_daily_selfcheck.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/corp_actions.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/daily_nav_snapshot.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/dd_price_zone_watch.py` | T0 | 2 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+47) |
| `mike/bin/dd_zone_candidates_block.py` | T0 | 1 | exec | cron `0 14 * * 1-5` send_plan_report.sh (+1) |
| `mike/bin/decision_actions.py` | T0 | 2 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+73) |
| `mike/bin/decision_inbox.py` | T0 | 3 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+73) |
| `mike/bin/derivative_margin.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/discord_channel.sh` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+122) |
| `mike/bin/discord_channels.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/discretionary_accumulation_inject.py` | T0 | 1 | exec | cron `30 13 * * 1-5` inject_discretionary_orders.sh |
| `mike/bin/discretionary_margin_check_exits_daily.sh` | T0 | 0 | exec | cron `20 8 * * 1-5` discretionary_margin_check_exits_daily.sh |
| `mike/bin/discretionary_margin_gate.py` | T0 | 1 | exec | cron `20 8 * * 1-5` discretionary_margin_check_exits_daily.sh (+1) |
| `mike/bin/dispatch.sh` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+76) |
| `mike/bin/dividend_adjusted_return.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/dnse_fee_rates.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+33) |
| `mike/bin/dt5g_writer_watch.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+1) |
| `mike/bin/egg_transfer_alert.py` | T0 | 0 | exec | cron `30,45 1 * * 1-5` egg_transfer_alert.py (+2) |
| `mike/bin/eod_trading_report.sh` | T0 | 0 | exec | cron `10 12 * * 1-5` eod_trading_report.sh |
| `mike/bin/exdate_frame.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/extreme_regime_dd_alert.sh` | T0 | 1 | exec | cron `5 2 * * 1-5` run_bot.sh (+1) |
| `mike/bin/filter_lag_entry_window.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+2) |
| `mike/bin/finding_measured_by.py` | T0 | 2 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+73) |
| `mike/bin/for_each_live_account.sh` | T0 | 0 | exec | cron `50 13 * * 1-5` plan_position_drift_check.py (+10) |
| `mike/bin/fund_bench_cron.sh` | T0 | 0 | exec | cron `35 17 * * 1-5` fund_bench_cron.sh (+7) |
| `mike/bin/gate_block_question.py` | T0 | 0 | exec | cron `*/15 1-15 * * *` gate_block_question.py |
| `mike/bin/gate_source_check.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+2) |
| `mike/bin/hnx_transfer_reminder.py` | T0 | 0 | exec | cron `0 2 20 12 *` fund_bench_cron.sh |
| `mike/bin/hose_membership_refresh.py` | T0 | 0 | exec | cron `40 0 * * 6` fund_bench_cron.sh |
| `mike/bin/incident_lookup.py` | T0 | 2 | exec | cron `5 2 * * 1-5` run_bot.sh (+6) |
| `mike/bin/inject_discretionary_orders.sh` | T0 | 0 | exec | cron `30 13 * * 1-5` inject_discretionary_orders.sh |
| `mike/bin/jit_unpark_daily.sh` | T0 | 0 | exec | cron `40 12 * * 1-5` jit_unpark_daily.sh |
| `mike/bin/json_payload_diag.py` | T0 | 2 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+73) |
| `mike/bin/lag_dd_ack.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+2) |
| `mike/bin/lag_dd_pack.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+2) |
| `mike/bin/lag_entry_anchor.py` | T0 | 3 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+2) |
| `mike/bin/lag_plan_calendar_check.py` | T0 | 1 | exec | cron `0 14 * * 1-5` send_plan_report.sh (+1) |
| `mike/bin/lag_plan_consistency_check.py` | T0 | 1 | exec | cron `0 14 * * 1-5` send_plan_report.sh (+1) |
| `mike/bin/lag_rights_exit_hold.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/late_plan_catchup.sh` | T0 | 0 | exec | cron `45 14 * * 1-5` late_plan_catchup.sh (+2) |
| `mike/bin/ledger_anchor_check.py` | T0 | 0 | exec | cron `55 23 * * *` fund_bench_cron.sh |
| `mike/bin/ledger_seal_weekly.py` | T0 | 0 | exec | cron `30 0 * * 6` fund_bench_cron.sh |
| `mike/bin/livermore_common.py` | T0 | 1 | import | cron `10 12 * * 1-5` eod_trading_report.sh (+7) |
| `mike/bin/livermore_report_block.py` | T0 | 2 | import | cron `10 12 * * 1-5` eod_trading_report.sh (+6) |
| `mike/bin/livermore_run.sh` | T0 | 1 | exec | cron `10 12 * * 1-5` eod_trading_report.sh (+7) |
| `mike/bin/locked_shares.py` | T0 | 1 | import | cron `0 14 * * 1-5` send_plan_report.sh (+1) |
| `mike/bin/macro_indicator_freshness.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh |
| `mike/bin/manual_actions.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+33) |
| `mike/bin/merge_park_daily.sh` | T0 | 0 | exec | cron `20 13 * * 1-5` merge_park_daily.sh |
| `mike/bin/merge_park_orders.py` | T0 | 1 | exec | cron `20 13 * * 1-5` merge_park_daily.sh |
| `mike/bin/mike_json.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+76) |
| `mike/bin/nav_exdate_forecast.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/nav_loss_brake_monitor.py` | T0 | 0 | exec | cron `5 15 * * 1-5` nav_loss_brake_monitor.py (+1) |
| `mike/bin/nav_period_returns.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/nav_sleeve.py` | T0 | 0 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+32) |
| `mike/bin/nav_snapshot_daily.sh` | T0 | 0 | exec | cron `50 12 * * 1-5` nav_snapshot_daily.sh (+2) |
| `mike/bin/nav_sync_retry.sh` | T0 | 0 | exec | cron `*/15 12-14 * * 1-5` nav_sync_retry.sh |
| `mike/bin/nav_unit_ledger.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+35) |
| `mike/bin/notify.sh` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+78) |
| `mike/bin/notify_discord.sh` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+78) |
| `mike/bin/notify_telegram.sh` | T0 | 1 | exec | cron `0 14 * * 1-5` send_plan_report.sh (+11) |
| `mike/bin/notify_thread.sh` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+110) |
| `mike/bin/ops_autofix.sh` | T0 | 1 | exec | cron `5 2 * * 1-5` run_bot.sh (+6) |
| `mike/bin/orb_futures_run.sh` | T0 | 0 | exec | cron `30 2 * * 1-5` orb_futures_run.sh (+5) |
| `mike/bin/park_holdings.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/park_trim_daily.sh` | T0 | 0 | exec | cron `30 12 * * 1-5` park_trim_daily.sh |
| `mike/bin/period_table_32.py` | T0 | 2 | import | cron `10 12 * * 1-5` eod_trading_report.sh (+6) |
| `mike/bin/plan_approval_reminder.sh` | T0 | 0 | exec | cron `50 1 * * 1-5` plan_approval_reminder.sh |
| `mike/bin/plan_gate_recovery.py` | T0 | 0 | exec | cron `40 12 * * 1-5` plan_gate_recovery.py (+7) |
| `mike/bin/plan_position_drift_check.py` | T0 | 0 | exec | cron `50 13 * * 1-5` plan_position_drift_check.py |
| `mike/bin/plan_presence.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+13) |
| `mike/bin/pnj_q3_review_watch.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh |
| `mike/bin/portfolio_status.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/portfolio_status_selfcheck.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/prefetch_dnse_statement.sh` | T0 | 0 | exec | cron `40 9,11 * * 1-5` prefetch_dnse_statement.sh |
| `mike/bin/preflight_check.sh` | T0 | 0 | exec | cron `45 1 * * 1-5` preflight_check.sh |
| `mike/bin/prune_depth_gate.py` | T0 | 1 | import | cron `40 12 * * 1-5` plan_gate_recovery.py (+7) |
| `mike/bin/remember.sh` | T0 | 3 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+73) |
| `mike/bin/render_report_html.py` | T0 | 2 | import | cron `5 2 * * 1-5` run_bot.sh (+10) |
| `mike/bin/report_delivery_gate.py` | T0 | 1 | exec | cron `10 12 * * 1-5` eod_trading_report.sh (+6) |
| `mike/bin/report_return_gate.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/report_v2/__init__.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/report_v2/artifact_lint.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/report_v2/build.py` | T0 | 1 | exec | cron `10 12 * * 1-5` eod_trading_report.sh |
| `mike/bin/report_v2/data_sources.py` | T0 | 2 | import | cron `10 12 * * 1-5` eod_trading_report.sh |
| `mike/bin/report_v2/make_title_banner.py` | T0 | 3 | exec | cron `10 12 * * 1-5` eod_trading_report.sh |
| `mike/bin/report_v2/narrative.py` | T0 | 2 | import | cron `10 12 * * 1-5` eod_trading_report.sh |
| `mike/bin/report_v2/render.py` | T0 | 2 | import | cron `10 12 * * 1-5` eod_trading_report.sh |
| `mike/bin/report_v2/vocab.py` | T0 | 3 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/rights_issue_alert.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/rights_subscription.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/run_bot.sh` | T0 | 0 | exec | cron `5 2 * * 1-5` run_bot.sh (+1) |
| `mike/bin/savings_hurdle.py` | T0 | 3 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/sector_valuation_lens.py` | T0 | 2 | import | cron `0 14 * * 1-5` send_plan_report.sh (+1) |
| `mike/bin/send_plan_report.sh` | T0 | 0 | exec | cron `0 14 * * 1-5` send_plan_report.sh (+1) |
| `mike/bin/send_report_email.py` | T0 | 1 | exec | cron `5 2 * * 1-5` run_bot.sh (+10) |
| `mike/bin/session_announce.sh` | T0 | 0 | exec | cron `31 4 * * 1-5` session_announce.sh (+2) |
| `mike/bin/signal_holds.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+47) |
| `mike/bin/strategy_fit_dashboard.py` | T0 | 1 | exec | cron `10 12 * * 1-5` eod_trading_report.sh |
| `mike/bin/sunday_plan_round.sh` | T0 | 0 | exec | cron `0 12 * * 0` sunday_plan_round.sh (+3) |
| `mike/bin/trading_calendar.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+13) |
| `mike/bin/universe_gap_fill.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh |
| `mike/bin/vendor_mismatch_alert.sh` | T0 | 1 | exec | cron `10 12 * * 1-5` eod_trading_report.sh (+4) |
| `mike/bin/verify_account_snapshot.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `mike/bin/vnindex_total_return.py` | T0 | 0 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+33) |
| `mike/bin/vnindex_total_return_selfcheck.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+33) |
| `mike/bin/wc_paths.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+52) |
| `moat_5f.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+37) |
| `oshares_dcf.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+54) |
| `oshares_live.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+55) |
| `oshares_pit.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+54) |
| `oshares_selfcheck_fixture.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+55) |
| `paper_entry_adjust.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `paper_entry_corpaction_crosscheck.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+31) |
| `phs_flash_api.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+52) |
| `phs_flex_api.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+52) |
| `pt_dates.py` | T0 | 2 | import | cron `10 12 * * 1-5` eod_trading_report.sh (+1) |
| `pt_v22_dt5g.py` | T0 | 1 | exec | cron `10 12 * * 1-5` eod_trading_report.sh (+1) |
| `rating_8l_core.py` | T0 | 2 | import | cron `10 12 * * 1-5` eod_trading_report.sh (+5) |
| `recommend_holistic.py` | T0 | 2 | import | cron `0 14 * * 1-5` send_plan_report.sh (+26) |
| `refresh_earnings_surprise_pkl.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh |
| `regime_size_overlay.py` | T0 | 2 | import | cron `10 12 * * 1-5` eod_trading_report.sh (+1) |
| `sbv_macro_overlay.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+30) |
| `signal_v11_sql.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+3) |
| `simulate_holistic_nav.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+54) |
| `state_publish_immutable.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+2) |
| `telegram_recommend.py` | T0 | 1 | exec | cron `0 14 * * 1-5` send_plan_report.sh (+26) |
| `trading_bot/__init__.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+100) |
| `trading_bot/brokers.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+52) |
| `trading_bot/config.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+78) |
| `trading_bot/discretionary_accumulation.py` | T0 | 2 | import | cron `30 13 * * 1-5` inject_discretionary_orders.sh |
| `trading_bot/due_diligence.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+49) |
| `trading_bot/exdate_gate.py` | T0 | 1 | import | cron `10 2 * * 1,3,5` bot_execute.py (+2) |
| `trading_bot/executor.py` | T0 | 1 | import | cron `10 2 * * 1,3,5` bot_execute.py (+4) |
| `trading_bot/gdkhq_rollout.py` | T0 | 1 | import | cron `10 2 * * 1,3,5` bot_execute.py (+2) |
| `trading_bot/hnx_transfer.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+49) |
| `trading_bot/netting_recon.py` | T0 | 1 | import | cron `10 2 * * 1,3,5` bot_execute.py (+2) |
| `trading_bot/no_chase_ceiling.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+48) |
| `trading_bot/orb_futures.py` | T0 | 1 | exec | cron `0 14 * * 1-5` send_plan_report.sh (+7) |
| `trading_bot/plan.py` | T0 | 1 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+47) |
| `trading_bot/plan_cash_commitment.py` | T0 | 2 | import | cron `30 13 * * 1-5` inject_discretionary_orders.sh |
| `trading_bot/plan_funding_gate.py` | T0 | 1 | import | cron `30 13 * * 1-5` inject_discretionary_orders.sh (+8) |
| `trading_bot/price_frame.py` | T0 | 1 | import | cron `10 2 * * 1,3,5` bot_execute.py (+5) |
| `trading_bot/strategies.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+49) |
| `trading_bot/vn_market.py` | T0 | 1 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+90) |
| `value_radar.py` | T0 | 2 | import | cron `0 12 * * 1-5` bq_freshness_check.sh (+36) |
| `wc_env.sh` | T0 | 0 | exec | cron `0 12 * * 1-5` bq_freshness_check.sh (+117) |
| `append_deposit_rate.py` | T1 | 2 | import | cron `5 1 * * 1` refresh_deposit_cctg_weekly.sh |
| `assert_chain_outputs.sh` | T1 | 1 | exec | cron `30 11 * * 1-5` daily_refresh_v34b_linux.sh |
| `asset_play_detector.py` | T1 | 1 | ref | cron `20 2 * * 0` refresh_8l_lenses_weekly.sh |
| `auto_update_commodity_wb.py` | T1 | 1 | exec | cron `0 1 5 * *` auto_update_commodity_wb.sh (+1) |
| `auto_update_commodity_wb.sh` | T1 | 0 | exec | cron `0 1 5 * *` auto_update_commodity_wb.sh (+1) |
| `build_concentration_history.py` | T1 | 1 | exec | cron `30 11 * * 1-5` daily_refresh_v34b_linux.sh |
| `build_dt_4gate.py` | T1 | 1 | exec | cron `30 11 * * 1-5` daily_refresh_v34b_linux.sh |
| `c1_shadow_paper.py` | T1 | 0 | exec | cron `20 17 * * 1-5` c1_shadow_paper.py |
| `capit_v2_shadow_tracker.py` | T1 | 0 | exec | cron `25 17 * * 1-5` capit_v2_shadow_tracker.py |
| `cash_machine_screen.py` | T1 | 1 | ref | cron `20 2 * * 0` refresh_8l_lenses_weekly.sh |
| `cheap_pb_floor.py` | T1 | 1 | exec | cron `20 12 * * 1-5` pt_8l_daily.sh |
| `converge_report.py` | T1 | 1 | import | cron `0 23 * * 0-4` newdeals_daily_report.py |
| `crisis_alert_push.py` | T1 | 1 | exec | cron `5 13 * * 1-5` paper_late_feeds.sh |
| `custom30_history.py` | T1 | 1 | exec | cron `30 8 * * 1-5` papertrade_daily.sh |
| `custom30_publish_guard.py` | T1 | 2 | import | cron `30 8 * * 1-5` papertrade_daily.sh |
| `custom30_yield_labels.py` | T1 | 2 | import | cron `30 8 * * 1-5` papertrade_daily.sh |
| `cyclical_structural.py` | T1 | 1 | ref | cron `20 2 * * 0` refresh_8l_lenses_weekly.sh |
| `daily_refresh_v34b_linux.sh` | T1 | 0 | exec | cron `30 11 * * 1-5` daily_refresh_v34b_linux.sh |
| `dc_book_waterfall_paper.py` | T1 | 0 | exec | cron `15 17 * * 1-5` dc_book_waterfall_paper.py |
| `dcf_refresh_gate.py` | T1 | 0 | exec | cron `12 1 * * *` dcf_refresh_gate.py |
| `deploy_v3_4b_package/build_v3_1_clean.py` | T1 | 1 | exec | cron `30 11 * * 1-5` daily_refresh_v34b_linux.sh |
| `deploy_v3_4b_package/build_v3_4_bull_aware.py` | T1 | 1 | exec | cron `30 11 * * 1-5` daily_refresh_v34b_linux.sh |
| `deposit_cctg_trend_check.py` | T1 | 1 | exec | cron `5 1 * * 1` refresh_deposit_cctg_weekly.sh |
| `dna_card.py` | T1 | 1 | exec | cron `20 12 * * 1-5` pt_8l_daily.sh |
| `fetch_bdi_daily.py` | T1 | 1 | exec | cron `30 8 * * 1-5` papertrade_daily.sh (+1) |
| `fetch_new_listings.py` | T1 | 1 | exec | cron `10 11 * * 1-5` fetch_new_listings_daily.sh |
| `fetch_new_listings_daily.sh` | T1 | 0 | exec | cron `10 11 * * 1-5` fetch_new_listings_daily.sh |
| `freight_map.py` | T1 | 2 | import | cron `20 12 * * 1-5` pt_8l_daily.sh |
| `fundamental_rating.py` | T1 | 2 | exec | cron `15 2 * * 6` refresh_fa_ratings.sh |
| `hit_details.py` | T1 | 1 | exec | cron `0 12 * * 1-5` hit_details_daily.sh |
| `hog_price_feed.py` | T1 | 0 | exec | cron `0 2 * * 1` hog_price_feed.py |
| `lagged_cache_adjusted.py` | T1 | 2 | import | cron `30 8 * * 1-5` papertrade_daily.sh |
| `margin_cycle_detector.py` | T1 | 1 | ref | cron `20 2 * * 0` refresh_8l_lenses_weekly.sh |
| `mike/agents/Taylor/insider_flags.py` | T1 | 0 | exec | cron `45 11 * * 1-5` insider_flags.py |
| `mike/agents/Taylor/research/dcf_lvens2_pit2_20261126/calc/run_monthly_pit2.sh` | T1 | 0 | exec | cron `23 1 1-5 * *` run_monthly_pit2.sh |
| `mike/bin/adjfactor_drift_alert.sh` | T1 | 1 | exec | cron `10 0 * * 2-6` adjfactor_drift_daily.sh |
| `mike/bin/adjfactor_drift_daily.sh` | T1 | 0 | exec | cron `10 0 * * 2-6` adjfactor_drift_daily.sh |
| `mike/bin/adjfactor_drift_detect.py` | T1 | 1 | exec | cron `10 0 * * 2-6` adjfactor_drift_daily.sh |
| `mike/bin/ai_momentum_cron.sh` | T1 | 0 | exec | cron `30 14 * * 1-5` ai_momentum_cron.sh (+1) |
| `mike/bin/bq_monthly_pin.py` | T1 | 1 | exec | cron `0 15 1 * *` bq_monthly_pin.sh |
| `mike/bin/bq_monthly_pin.sh` | T1 | 0 | exec | cron `0 15 1 * *` bq_monthly_pin.sh |
| `mike/bin/capture_upcom_vwap_eod.py` | T1 | 1 | exec | cron `15 8 * * 1-5` capture_upcom_vwap_eod.sh |
| `mike/bin/capture_upcom_vwap_eod.sh` | T1 | 0 | exec | cron `15 8 * * 1-5` capture_upcom_vwap_eod.sh |
| `mike/bin/commodity_cycle_forward_tracker.py` | T1 | 0 | exec | cron `20 11 11-25 * *` commodity_cycle_forward_tracker.py |
| `mike/bin/commodity_freshness_cron.sh` | T1 | 0 | exec | cron `30 0 * * *` commodity_freshness_cron.sh |
| `mike/bin/commodity_freshness_monitor.py` | T1 | 1 | exec | cron `30 0 * * *` commodity_freshness_cron.sh |
| `mike/bin/commodity_sue_decomp_forward_tracker.py` | T1 | 0 | exec | cron `20 14 10-31 1,4,7,10 *` commodity_sue_decomp_forward_tracker.py (+1) |
| `mike/bin/corp_action_daily.sh` | T1 | 0 | exec | cron `30 0 * * 1-5` corp_action_daily.sh |
| `mike/bin/corp_action_feed_canary.py` | T1 | 0 | exec | cron `5 0 * * 1-5` corp_action_feed_canary.py |
| `mike/bin/csv_fresh_today.sh` | T1 | 1 | exec | cron `35 12 * * 1-5` telegram_run_daily.sh (+1) |
| `mike/bin/custom30v_rebalance_watch.sh` | T1 | 0 | exec | cron `5 9 * * 1-5` custom30v_rebalance_watch.sh |
| `mike/bin/dd_forward_outcome.py` | T1 | 0 | exec | cron `10 3 1 * *` dd_forward_outcome.py |
| `mike/bin/dd_zone_candidates_daily.sh` | T1 | 0 | exec | cron `45 12 * * 1-5` dd_zone_candidates_daily.sh |
| `mike/bin/discretionary_candidate_funnel.py` | T1 | 0 | exec | cron `37 12 * * 1-5` discretionary_candidate_funnel.py |
| `mike/bin/discretionary_dd_pick.py` | T1 | 1 | import | cron `37 12 * * 1-5` discretionary_candidate_funnel.py |
| `mike/bin/expected_session.py` | T1 | 1 | exec | cron `30 11 * * 1-5` daily_refresh_v34b_linux.sh |
| `mike/bin/fa_ratings_earnings_window_daily.sh` | T1 | 0 | exec | cron `30 10 * * *` fa_ratings_earnings_window_daily.sh |
| `mike/bin/fill_timing_monitor.py` | T1 | 0 | exec | cron `40 0 * * 1-5` fill_timing_monitor.py |
| `mike/bin/hit_details_daily.sh` | T1 | 0 | exec | cron `0 12 * * 1-5` hit_details_daily.sh |
| `mike/bin/intraday_cutloss_engine.py` | T1 | 1 | import | cron `30 1 * * 1-5` intraday_price_watch.py (+1) |
| `mike/bin/intraday_price_watch.py` | T1 | 0 | exec | cron `30 1 * * 1-5` intraday_price_watch.py (+1) |
| `mike/bin/livermore_score.py` | T1 | 1 | exec | cron `45 12 * * 1-5` livermore_trigger_check.py |
| `mike/bin/livermore_trigger_check.py` | T1 | 0 | exec | cron `45 12 * * 1-5` livermore_trigger_check.py |
| `mike/bin/marginability_check.py` | T1 | 1 | import | cron `37 12 * * 1-5` discretionary_candidate_funnel.py |
| `mike/bin/mbb_rights_tradeable_watch.py` | T1 | 0 | exec | cron `15 12 * * 1-5` mbb_rights_tradeable_watch.py |
| `mike/bin/opening_window_l2_poll.py` | T1 | 0 | exec | cron `13 2 * * 1-5` opening_window_l2_poll.py |
| `mike/bin/orb_drift_monitor.py` | T1 | 0 | exec | cron `50 8 * * 1-5` orb_drift_monitor.py |
| `mike/bin/orb_normstat.py` | T1 | 1 | import | cron `50 8 * * 1-5` orb_drift_monitor.py |
| `mike/bin/orb_pt_realfee.py` | T1 | 1 | exec | cron `30 8 * * 1-5` papertrade_daily.sh |
| `mike/bin/paper_corp_action.py` | T1 | 0 | exec | cron `40 1 * * 1-5` paper_corp_action.py |
| `mike/bin/paper_corp_action_selfcheck.py` | T1 | 1 | exec | cron `40 1 * * 1-5` paper_corp_action.py |
| `mike/bin/paper_late_feeds.sh` | T1 | 0 | exec | cron `5 13 * * 1-5` paper_late_feeds.sh |
| `mike/bin/paper_main_early_check.sh` | T1 | 0 | exec | cron `40 2 * * 1,3,5` paper_main_early_check.sh (+2) |
| `mike/bin/paper_main_probe_plan.py` | T1 | 0 | exec | cron `52 1 * * 1-5` paper_main_probe_plan.py |
| `mike/bin/paper_programs_daily_report.py` | T1 | 1 | exec | cron `30 0 * * 2-6` paper_programs_daily_report.sh |
| `mike/bin/paper_programs_daily_report.sh` | T1 | 0 | exec | cron `30 0 * * 2-6` paper_programs_daily_report.sh |
| `mike/bin/pillar2_live/features_p2.py` | T1 | 2 | import | cron `20 18 * * 1-5` run_daily.sh |
| `mike/bin/pillar2_live/itf_compute.py` | T1 | 2 | import | cron `20 18 * * 1-5` run_daily.sh |
| `mike/bin/pillar2_live/pull_raw.py` | T1 | 1 | exec | cron `20 18 * * 1-5` run_daily.sh |
| `mike/bin/pillar2_live/raw_manifest.py` | T1 | 2 | import | cron `20 18 * * 1-5` run_daily.sh |
| `mike/bin/pillar2_live/run_daily.sh` | T1 | 0 | exec | cron `20 18 * * 1-5` run_daily.sh |
| `mike/bin/pillar2_live/run_shadow_v22.py` | T1 | 1 | exec | cron `20 18 * * 1-5` run_daily.sh |
| `mike/bin/pillar2_live/score_v2c3.py` | T1 | 2 | import | cron `20 18 * * 1-5` run_daily.sh |
| `mike/bin/rating_8l_forward_tracker.py` | T1 | 0 | exec | cron `15 11 * * *` rating_8l_forward_tracker.py |
| `mike/bin/refresh_8l_lenses_weekly.sh` | T1 | 0 | exec | cron `20 2 * * 0` refresh_8l_lenses_weekly.sh |
| `mike/bin/refresh_fa_ratings.sh` | T1 | 0 | exec | cron `15 2 * * 6` refresh_fa_ratings.sh |
| `mike/bin/refresh_fa_ratings_8l.sh` | T1 | 0 | exec | cron `30 1 * * 6` refresh_fa_ratings_8l.sh |
| `mike/bin/send_macro_note_email.py` | T1 | 1 | exec | cron `0 20 6 * *` vn_realestate_monthly_check.sh (+2) |
| `mike/bin/shadow_v22_view.py` | T1 | 1 | import | cron `37 12 * * 1-5` discretionary_candidate_funnel.py (+1) |
| `mike/bin/snapshot_corp_action_daily.py` | T1 | 0 | exec | cron `50 23 * * *` snapshot_corp_action_daily.py |
| `mike/bin/snapshot_macro_commodity_vintage.py` | T1 | 0 | exec | cron `20 16 * * *` snapshot_macro_commodity_vintage.py |
| `mike/bin/thesis_card_watch.py` | T1 | 0 | exec | cron `33 1 * * 1-5` thesis_card_watch.py |
| `mike/bin/thesis_cards.py` | T1 | 1 | import | cron `33 1 * * 1-5` thesis_card_watch.py |
| `mike/bin/treasury_buyback_window_monitor.py` | T1 | 0 | exec | cron `10 0 * * 1` treasury_buyback_window_monitor.py |
| `mike/bin/vn_realestate_monthly_check.py` | T1 | 1 | exec | cron `0 20 6 * *` vn_realestate_monthly_check.sh |
| `mike/bin/vn_realestate_monthly_check.sh` | T1 | 0 | exec | cron `0 20 6 * *` vn_realestate_monthly_check.sh |
| `mike/bin/wait_for_artifact.sh` | T1 | 1 | exec | cron `0 12 * * 1-5` hit_details_daily.sh |
| `newdeals_daily_report.py` | T1 | 0 | exec | cron `0 23 * * 0-4` newdeals_daily_report.py |
| `newdeals_season.py` | T1 | 0 | exec | cron `45 12 * * *` newdeals_season.py |
| `oil_transmission.py` | T1 | 2 | import | cron `20 12 * * 1-5` pt_8l_daily.sh |
| `oni_index_feed.py` | T1 | 0 | exec | cron `0 2 20 * *` oni_index_feed.py |
| `orb_pt.py` | T1 | 1 | exec | cron `30 8 * * 1-5` papertrade_daily.sh |
| `papertrade_compare.py` | T1 | 1 | exec | cron `30 8 * * 1-5` papertrade_daily.sh |
| `papertrade_daily.sh` | T1 | 0 | exec | cron `30 8 * * 1-5` papertrade_daily.sh |
| `phosphorus_dgc_weekly.py` | T1 | 1 | exec | cron `30 8 * * 1-5` papertrade_daily.sh |
| `power_lens.py` | T1 | 1 | ref | cron `20 2 * * 0` refresh_8l_lenses_weekly.sh |
| `preflight_bq_cache.py` | T1 | 1 | exec | cron `45 16 * * 1-5` sync_bq_cache_daily.sh (+20) |
| `pt_8l_daily.sh` | T1 | 0 | exec | cron `20 12 * * 1-5` pt_8l_daily.sh |
| `pt_capitulation_shadow.py` | T1 | 1 | exec | cron `30 8 * * 1-5` papertrade_daily.sh |
| `pt_v11_tq34b.py` | T1 | 1 | exec | cron `30 8 * * 1-5` papertrade_daily.sh |
| `pt_v12_macro.py` | T1 | 1 | exec | cron `30 8 * * 1-5` papertrade_daily.sh |
| `pt_v4_dt5g.py` | T1 | 1 | exec | cron `30 8 * * 1-5` papertrade_daily.sh |
| `pull_us_market.py` | T1 | 1 | exec | cron `30 8 * * 1-5` papertrade_daily.sh (+1) |
| `rank_8l.py` | T1 | 1 | exec | cron `20 12 * * 1-5` pt_8l_daily.sh |
| `rank_8l_daily_alert.py` | T1 | 1 | exec | cron `20 12 * * 1-5` pt_8l_daily.sh |
| `rating_8l.py` | T1 | 1 | exec | cron `20 12 * * 1-5` pt_8l_daily.sh |
| `rating_8l_history.py` | T1 | 1 | exec | cron `30 1 * * 6` refresh_fa_ratings_8l.sh (+1) |
| `refresh_deposit_cctg_weekly.sh` | T1 | 0 | exec | cron `5 1 * * 1` refresh_deposit_cctg_weekly.sh |
| `refresh_deposit_rate_vn.sh` | T1 | 0 | exec | cron `10 1 3 * *` refresh_deposit_rate_vn.sh |
| `refresh_fa_ratings.py` | T1 | 1 | exec | cron `15 2 * * 6` refresh_fa_ratings.sh |
| `refresh_lagged_caches.py` | T1 | 1 | exec | cron `30 8 * * 1-5` papertrade_daily.sh |
| `restate_guard.sh` | T1 | 1 | exec | cron `30 11 * * 1-5` daily_refresh_v34b_linux.sh |
| `rubber_trend_break.py` | T1 | 2 | import | cron `35 11 * * 1-5` rubber_weekly.sh |
| `rubber_weekly.py` | T1 | 1 | exec | cron `35 11 * * 1-5` rubber_weekly.sh |
| `rubber_weekly.sh` | T1 | 0 | exec | cron `35 11 * * 1-5` rubber_weekly.sh |
| `saturation_detector.py` | T1 | 1 | ref | cron `20 2 * * 0` refresh_8l_lenses_weekly.sh |
| `sbv_policy_verify.py` | T1 | 1 | exec | cron `5 1 * * 1` refresh_deposit_cctg_weekly.sh |
| `scripts/build_snapshot.py` | T1 | 1 | exec | cron `30 11 * * 1-5` daily_refresh_v34b_linux.sh |
| `sector_lens_monitor.py` | T1 | 1 | exec | cron `20 12 * * 1-5` pt_8l_daily.sh (+3) |
| `snapshot_state_vintage.py` | T1 | 1 | exec | cron `30 8 * * 1-5` papertrade_daily.sh |
| `sync_bq_cache.py` | T1 | 1 | exec | cron `45 16 * * 1-5` sync_bq_cache_daily.sh |
| `sync_bq_cache_daily.sh` | T1 | 0 | exec | cron `45 16 * * 1-5` sync_bq_cache_daily.sh |
| `te_macro_crosscheck.py` | T1 | 1 | exec | cron `5 1 * * 1` refresh_deposit_cctg_weekly.sh |
| `telegram_run_daily.sh` | T1 | 0 | exec | cron `35 12 * * 1-5` telegram_run_daily.sh |
| `unified_screener.py` | T1 | 1 | exec | cron `20 12 * * 1-5` pt_8l_daily.sh |
| `update_shares_live.py` | T1 | 1 | exec | cron `40 11 * * 1-5` update_shares_live.sh |
| `update_shares_live.sh` | T1 | 0 | exec | cron `40 11 * * 1-5` update_shares_live.sh |
| `vcb_fx_feed.py` | T1 | 0 | exec | cron `15 1 * * 1-5` vcb_fx_feed.py |
| `vn30_8l.py` | T1 | 1 | exec | cron `20 12 * * 1-5` pt_8l_daily.sh |
| `vnindex_5state_dual_v3.py` | T1 | 1 | exec | cron `30 11 * * 1-5` daily_refresh_v34b_linux.sh |
| `vnindex_5state_ew_v1.py` | T1 | 1 | exec | cron `30 11 * * 1-5` daily_refresh_v34b_linux.sh |
| `dcf_backtest.py` | T2 | 2 | import | cron `20 1 * * 1-5` ops_health_check.sh (+1) |
| `dcf_earning_power.py` | T2 | 1 | exec | cron `20 1 * * 1-5` ops_health_check.sh (+1) |
| `dcf_rate_robustness.py` | T2 | 1 | exec | cron `20 1 * * 1-5` ops_health_check.sh (+1) |
| `immutable_publish_selfcheck.py` | T2 | 2 | exec | cron `30 20 * * 5` weekly_ops_audit.sh |
| `mike/agents/Taylor/anomaly_scan.py` | T2 | 1 | exec | cron `20 1 * * 1-5` ops_health_check.sh (+1) |
| `mike/bin/anomaly_escalate.py` | T2 | 1 | exec | cron `20 1 * * 1-5` ops_health_check.sh (+1) |
| `mike/bin/arch_noise_gate.py` | T2 | 0 | exec | cron `0 11 * * *` arch_noise_gate.py |
| `mike/bin/backup_freshness_check.sh` | T2 | 0 | exec | cron `35 1 * * *` backup_freshness_check.sh |
| `mike/bin/bus_question_housekeeping.py` | T2 | 1 | exec | cron `0 19 * * *` kb_nightly.sh |
| `mike/bin/ccdb_bridge_drift_check.sh` | T2 | 1 | exec | cron `25 1 * * 1-5` cron_health_check_daily.sh |
| `mike/bin/classifier_denial_count.py` | T2 | 1 | exec | cron `30 17 * * *` daily_retro.sh |
| `mike/bin/cli_provider.sh` | T2 | 2 | exec | cron `7 * * * *` consolidate.sh (+19) |
| `mike/bin/close_plan_approval_questions.py` | T2 | 1 | exec | cron `20 1 * * 1-5` ops_health_check.sh (+2) |
| `mike/bin/code_quality_scope.py` | T2 | 1 | exec | cron `0 3 * * 0` code_quality_weekly.sh |
| `mike/bin/code_quality_weekly.sh` | T2 | 0 | exec | cron `0 3 * * 0` code_quality_weekly.sh |
| `mike/bin/compact_done_watcher.sh` | T2 | 1 | exec | hook `SessionStart` session_start.sh |
| `mike/bin/consolidate.sh` | T2 | 0 | exec | cron `7 * * * *` consolidate.sh |
| `mike/bin/consolidate_git_scope_selfcheck.py` | T2 | 1 | exec | cron `0 19 * * *` kb_nightly.sh |
| `mike/bin/context_watch.py` | T2 | 1 | exec | cron `*/10 * * * *` watchdog.sh (+1) |
| `mike/bin/cron_health_check.py` | T2 | 1 | exec | cron `25 1 * * 1-5` cron_health_check_daily.sh |
| `mike/bin/cron_health_check_daily.sh` | T2 | 0 | exec | cron `25 1 * * 1-5` cron_health_check_daily.sh |
| `mike/bin/ctxbloat_fact_check.py` | T2 | 1 | exec | cron `0 19 * * *` kb_nightly.sh |
| `mike/bin/cursor_advance_selfcheck.py` | T2 | 1 | exec | cron `0 19 * * *` kb_nightly.sh |
| `mike/bin/daily_dashboard.py` | T2 | 1 | import | cron `0 1 * * *` daily_decision_topic.py |
| `mike/bin/daily_decision_topic.py` | T2 | 0 | exec | cron `0 1 * * *` daily_decision_topic.py |
| `mike/bin/daily_retro.sh` | T2 | 0 | exec | cron `30 17 * * *` daily_retro.sh |
| `mike/bin/discover_sessions.py` | T2 | 0 | exec | cron `*/10 * * * *` discover_sessions.py |
| `mike/bin/disk_guard_daily.sh` | T2 | 0 | exec | cron `20 20 * * *` disk_guard_daily.sh (+1) |
| `mike/bin/dispatch_loop_hint.py` | T2 | 2 | exec | cron `7 * * * *` consolidate.sh (+19) |
| `mike/bin/dispatch_question_hint.py` | T2 | 2 | exec | cron `7 * * * *` consolidate.sh (+19) |
| `mike/bin/dispatch_round_cap.py` | T2 | 2 | exec | cron `7 * * * *` consolidate.sh (+19) |
| `mike/bin/dispatch_wakeup_hint.py` | T2 | 2 | exec | cron `7 * * * *` consolidate.sh (+19) |
| `mike/bin/ensure_followup_wakeup.py` | T2 | 2 | exec | cron `7 * * * *` consolidate.sh (+19) |
| `mike/bin/fleet_backup.sh` | T2 | 0 | exec | cron `0 17 * * *` fleet_backup.sh |
| `mike/bin/fleet_housekeeping.sh` | T2 | 0 | exec | cron `0 15 * * *` fleet_housekeeping.sh |
| `mike/bin/forensic_flag_review_check.py` | T2 | 1 | exec | cron `20 1 * * 1-5` ops_health_check.sh (+1) |
| `mike/bin/heartbeat.sh` | T2 | 1 | exec | hook `Stop` stop.sh |
| `mike/bin/incidents_index_sync.py` | T2 | 1 | exec | cron `25 1 * * 1-5` cron_health_check_daily.sh |
| `mike/bin/is_serving.py` | T2 | 1 | exec | cron `*/10 * * * *` watchdog.sh |
| `mike/bin/isolated_reviewer_dir.sh` | T2 | 1 | exec | cron `20 1 * * 1-5` ops_health_check.sh (+3) |
| `mike/bin/job_handoff_digest.py` | T2 | 1 | exec | cron `7 * * * *` consolidate.sh (+19) |
| `mike/bin/job_telemetry.py` | T2 | 2 | exec | cron `7 * * * *` consolidate.sh (+19) |
| `mike/bin/jobs.sh` | T2 | 1 | exec | cron `7 * * * *` consolidate.sh (+19) |
| `mike/bin/kb_nightly.sh` | T2 | 0 | exec | cron `0 19 * * *` kb_nightly.sh |
| `mike/bin/limit_reset.py` | T2 | 1 | import | cron `7 * * * *` consolidate.sh (+22) |
| `mike/bin/measured_by_warn_report.py` | T2 | 1 | exec | cron `30 17 * * *` daily_retro.sh |
| `mike/bin/model_config_watch.py` | T2 | 1 | exec | cron `*/10 * * * *` watchdog.sh |
| `mike/bin/now_line.py` | T2 | 1 | exec | hook `UserPromptSubmit` user_prompt_submit.sh |
| `mike/bin/ops_health_check.sh` | T2 | 0 | exec | cron `20 1 * * 1-5` ops_health_check.sh (+1) |
| `mike/bin/ops_health_check_selfcheck.py` | T2 | 1 | exec | cron `0 19 * * *` kb_nightly.sh |
| `mike/bin/paper_checkpoint_escalation.sh` | T2 | 0 | exec | cron `40 0 * * 2-6` paper_checkpoint_escalation.sh |
| `mike/bin/production_manifest.py` | T2 | 1 | exec | cron `0 3 * * 0` code_quality_weekly.sh |
| `mike/bin/publish_context.sh` | T2 | 1 | exec | cron `7 * * * *` consolidate.sh (+1) |
| `mike/bin/question_commit_hint.py` | T2 | 2 | exec | cron `7 * * * *` consolidate.sh (+19) |
| `mike/bin/rebuild_context_mini.py` | T2 | 1 | exec | cron `7 * * * *` consolidate.sh |
| `mike/bin/recap_prev.py` | T2 | 1 | exec | hook `SessionStart` session_start.sh |
| `mike/bin/render_profile_prompt.sh` | T2 | 2 | exec | cron `7 * * * *` consolidate.sh (+19) |
| `mike/bin/resume_pending.py` | T2 | 0 | exec | cron `*/10 * * * *` resume_pending.py |
| `mike/bin/retro_escalate.py` | T2 | 1 | exec | cron `30 17 * * *` daily_retro.sh |
| `mike/bin/retro_precollect.py` | T2 | 1 | exec | cron `30 17 * * *` daily_retro.sh |
| `mike/bin/run_selfchecks.sh` | T2 | 1 | exec | cron `30 20 * * 5` weekly_ops_audit.sh |
| `mike/bin/selfcheck_baseline_diff.py` | T2 | 1 | exec | cron `30 21 * * *` selfcheck_weekly_baseline_check.sh |
| `mike/bin/selfcheck_red_owner_sweep.sh` | T2 | 0 | exec | cron `30 9 * * 5` selfcheck_red_owner_sweep.sh (+1) |
| `mike/bin/selfcheck_weekly_baseline_check.sh` | T2 | 0 | exec | cron `30 21 * * *` selfcheck_weekly_baseline_check.sh |
| `mike/bin/session_limit_resume.py` | T2 | 0 | exec | hook `Stop` session_limit_resume.py (+2) |
| `mike/bin/spend_report.py` | T2 | 1 | exec | cron `0 19 * * *` kb_nightly.sh (+1) |
| `mike/bin/spend_report_autodispatch.py` | T2 | 2 | exec | cron `0 2 * * 0` spend_report_weekly.sh |
| `mike/bin/spend_report_weekly.py` | T2 | 1 | exec | cron `0 2 * * 0` spend_report_weekly.sh |
| `mike/bin/spend_report_weekly.sh` | T2 | 0 | exec | cron `0 2 * * 0` spend_report_weekly.sh |
| `mike/bin/staleness_watch.py` | T2 | 1 | exec | cron `*/10 * * * *` watchdog.sh |
| `mike/bin/stop_wakeup_check.py` | T2 | 1 | exec | hook `Stop` stop.sh |
| `mike/bin/sync_native_agents.sh` | T2 | 1 | exec | cron `0 17 * * *` fleet_backup.sh |
| `mike/bin/time_claim_audit.py` | T2 | 1 | exec | cron `30 17 * * *` daily_retro.sh |
| `mike/bin/usage_limit_phrases.sh` | T2 | 1 | exec | cron `7 * * * *` consolidate.sh (+19) |
| `mike/bin/usage_watch.py` | T2 | 1 | exec | cron `*/10 * * * *` watchdog.sh |
| `mike/bin/wags_arch_review_round2.py` | T2 | 2 | exec | cron `20 1 * * 1-5` ops_health_check.sh (+3) |
| `mike/bin/wags_autofix.sh` | T2 | 1 | exec | cron `20 1 * * 1-5` ops_health_check.sh (+3) |
| `mike/bin/wags_bus_question_pending.py` | T2 | 2 | exec | cron `20 1 * * 1-5` ops_health_check.sh (+3) |
| `mike/bin/wags_bus_verdict.py` | T2 | 2 | exec | cron `20 1 * * 1-5` ops_health_check.sh (+3) |
| `mike/bin/wags_risk_tier.py` | T2 | 2 | exec | cron `20 1 * * 1-5` ops_health_check.sh (+3) |
| `mike/bin/wags_verdict_parse.py` | T2 | 2 | exec | cron `20 1 * * 1-5` ops_health_check.sh (+3) |
| `mike/bin/wake_thread.sh` | T2 | 1 | exec | cron `7 * * * *` consolidate.sh (+19) |
| `mike/bin/wakeup_audit.py` | T2 | 2 | import | hook `Stop` stop.sh |
| `mike/bin/wakeup_profile.py` | T2 | 1 | exec | cron `0 19 * * *` kb_nightly.sh |
| `mike/bin/watchdog.sh` | T2 | 0 | exec | cron `*/10 * * * *` watchdog.sh |
| `mike/bin/watcher_slow_threshold.py` | T2 | 2 | exec | cron `7 * * * *` consolidate.sh (+19) |
| `mike/bin/weekly_ops_audit.sh` | T2 | 0 | exec | cron `30 20 * * 5` weekly_ops_audit.sh |
| `mike/bin/weekly_orphan_review.py` | T2 | 0 | exec | cron `30 3 * * 0` weekly_orphan_review.py |
| `mike/bin/work_ledger.py` | T2 | 1 | import | cron `50 0 * * *` work_tree_build.py (+1) |
| `mike/bin/work_tree_build.py` | T2 | 0 | exec | cron `50 0 * * *` work_tree_build.py |
| `mike/bin/work_tree_server.py` | T2 | 0 | exec | unit `mike-work-tree.service` unit:mike-work-tree.service |
| `mike/bin/work_tree_tunnel.sh` | T2 | 0 | exec | unit `mike-work-tree-tunnel.service` unit:mike-work-tree-tunnel.service |
| `mike/bin/work_tree_verify_daily.sh` | T2 | 0 | exec | cron `30 0 * * *` work_tree_verify_daily.sh (+1) |
| `mike/bin/worktree_cleanup_daily.sh` | T2 | 0 | exec | cron `0 2,8,14,20 * * *` worktree_cleanup_daily.sh (+1) |
| `mike/bin/worktree_stale_check.py` | T2 | 1 | exec | cron `20 1 * * 1-5` ops_health_check.sh (+1) |
| `mike/hooks/_directives.sh` | T2 | 1 | exec | hook `SessionStart` session_start.sh (+1) |
| `mike/hooks/_resolve_id.sh` | T2 | 1 | exec | hook `SessionStart` session_start.sh (+2) |
| `mike/hooks/session_start.sh` | T2 | 0 | exec | hook `SessionStart` session_start.sh |
| `mike/hooks/stop.sh` | T2 | 0 | exec | hook `Stop` stop.sh |
| `mike/hooks/user_prompt_submit.sh` | T2 | 0 | exec | hook `UserPromptSubmit` user_prompt_submit.sh |
| `t2_settlement_selfcheck.py` | T2 | 2 | exec | cron `0 19 * * *` kb_nightly.sh |
| `account_overrides_broker_resolution_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/config.py |
| `anomaly_clearance_selfcheck.py` | T3 | - | selfcheck | phủ: anomaly_gate.py, mike/bin/anomaly_escalate.py |
| `anomaly_gate_freshness_session_selfcheck.py` | T3 | - | selfcheck | phủ: anomaly_gate.py |
| `anomaly_gate_prod_parity_selfcheck.py` | T3 | - | selfcheck | phủ: anomaly_gate.py |
| `anomaly_gate_selfcheck.py` | T3 | - | selfcheck | phủ: anomaly_gate.py |
| `approval_gate_selfcheck.py` | T3 | - | selfcheck | phủ: bot_execute.py, trading_bot/__init__.py (+2) |
| `atc_postclose_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/brokers.py (+4) |
| `atc_upcom_ordertype_selfcheck.py` | T3 | - | selfcheck | phủ: dnse_api.py, trading_bot/__init__.py (+4) |
| `auto_exit_rules_selfcheck.py` | T3 | - | selfcheck | phủ: auto_exit_rules.py |
| `basket_oshares_step_exdate_selfcheck.py` | T3 | - | selfcheck | phủ: bq_local_cache.py, custom_basket.py |
| `basket_price_basis_selfcheck.py` | T3 | - | selfcheck | phủ: custom_basket.py, edge_health_monitor.py (+6) |
| `basket_return_leg_oshares_selfcheck.py` | T3 | - | selfcheck | phủ: custom_basket.py, simulate_holistic_nav.py |
| `book_tagging_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/compute_park_trim.py, mike/bin/park_holdings.py (+4) |
| `brokers_cash_fields_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/park_holdings.py, trading_bot/__init__.py (+1) |
| `brokers_modify_order_selfcheck.py` | T3 | - | selfcheck | phủ: dnse_api.py, trading_bot/__init__.py (+1) |
| `brokers_nav_shadow_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/brokers.py |
| `brokers_ppse_error_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/brokers.py |
| `brokers_tradequantity_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/park_holdings.py, trading_bot/__init__.py (+1) |
| `bull_div_boost_q_selfcheck.py` | T3 | - | selfcheck | phủ: bull_div_boost.py |
| `bull_div_boost_tz_selfcheck.py` | T3 | - | selfcheck | phủ: bull_div_boost.py |
| `capit_lever_selfcheck.py` | T3 | - | selfcheck | phủ: bot_execute.py, cctg_rate_vn.py (+7) |
| `capit_participation_cap_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/config.py (+3) |
| `capit_select_v2_selfcheck.py` | T3 | - | selfcheck | phủ: capit_select_v2.py |
| `capit_v2_shadow_tracker_selfcheck.py` | T3 | - | selfcheck | phủ: capit_select_v2.py, capit_v2_shadow_tracker.py |
| `cash_only_loan_package_selfcheck.py` | T3 | - | selfcheck | phủ: dnse_api.py, trading_bot/__init__.py (+4) |
| `cctg6m_series_selfcheck.py` | T3 | - | selfcheck | phủ: cctg_rate_vn.py |
| `cctg_deposit_wiring_selfcheck.py` | T3 | - | selfcheck | phủ: cctg_rate_vn.py, custom30_yield_labels.py (+6) |
| `cctg_overlay_selfcheck.py` | T3 | - | selfcheck | phủ: cctg_rate_vn.py, deposit_rate_vn.py |
| `cctg_tier2_series_selfcheck.py` | T3 | - | selfcheck | phủ: cctg_rate_vn.py, custom30_yield_labels.py (+11) |
| `churn_guard_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/config.py (+3) |
| `close_repair_selfcheck.py` | T3 | - | selfcheck | phủ: close_repair.py |
| `concurrent_lock_selfcheck.py` | T3 | - | selfcheck | phủ: bot_execute.py, trading_bot/__init__.py (+1) |
| `cpi_vn_te_selfcheck.py` | T3 | - | selfcheck | phủ: cpi_vn.py, te_macro_crosscheck.py |
| `cpi_vn_tier15_selfcheck.py` | T3 | - | selfcheck | phủ: cpi_vn.py, dcf_valuation.py (+1) |
| `cq_hard_boundary_20261004_selfcheck.py` | T3 | - | selfcheck | phủ: bot_execute.py, capit_episode.py |
| `cq_hardcore_20261108_selfcheck.py` | T3 | - | selfcheck | phủ: bot_execute.py, dcf_valuation.py (+2) |
| `custom30_publish_guard_selfcheck.py` | T3 | - | selfcheck | phủ: custom30_history.py, custom30_publish_guard.py |
| `custom30_publish_weight_selfcheck.py` | T3 | - | selfcheck | phủ: custom_basket.py |
| `custom30_yield_labels_selfcheck.py` | T3 | - | selfcheck | phủ: simulate_holistic_nav.py, trading_bot/__init__.py (+1) |
| `custom_basket_forensic_failclosed_selfcheck.py` | T3 | - | selfcheck | phủ: custom_basket.py |
| `daily_refresh_morning_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/expected_session.py |
| `daily_refresh_prune_gate_selfcheck.py` | T3 | - | selfcheck | phủ: daily_refresh_v34b_linux.sh, mike/bin/prune_depth_gate.py |
| `dc_book_waterfall_selfcheck.py` | T3 | - | selfcheck | phủ: dc_book_waterfall_paper.py, trading_bot/__init__.py (+1) |
| `dcf_check_selfcheck.py` | T3 | - | selfcheck | phủ: dcf_valuation.py, trading_bot/__init__.py (+3) |
| `dcf_rate_display_selfcheck.py` | T3 | - | selfcheck | phủ: dcf_rate_display.py |
| `dcf_rate_frame_selfcheck.py` | T3 | - | selfcheck | phủ: dcf_earning_power.py, dcf_valuation.py (+3) |
| `dcf_rstar_refresh_selfcheck.py` | T3 | - | selfcheck | phủ: dcf_rate_display.py, dcf_rstar_refresh.py |
| `dcf_season_selfcheck.py` | T3 | - | selfcheck | phủ: dcf_refresh_gate.py |
| `dcf_selector_selfcheck.py` | T3 | - | selfcheck | phủ: custom_basket.py, trading_bot/__init__.py (+1) |
| `dd_bqclient_failcache_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/due_diligence.py |
| `dd_flag_order_gate_selfcheck.py` | T3 | - | selfcheck | phủ: bot_execute.py, trading_bot/__init__.py (+2) |
| `deposit_fallback_direction_selfcheck.py` | T3 | - | selfcheck | phủ: cctg_rate_vn.py, deposit_rate_vn.py |
| `discretionary_accumulation_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/discretionary_accumulation_inject.py, trading_bot/__init__.py (+2) |
| `discretionary_participation_cap_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/config.py (+3) |
| `discretionary_rule_a_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/discretionary_accumulation.py (+1) |
| `discretionary_target_pct_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/discretionary_accumulation_inject.py, trading_bot/__init__.py (+2) |
| `dna_report_killswitch_line_selfcheck.py` | T3 | - | selfcheck | phủ: dna_report.py |
| `dna_report_liquidity_line_selfcheck.py` | T3 | - | selfcheck | phủ: deposit_cctg_trend_check.py, dna_report.py |
| `dna_report_macro_stress_line_selfcheck.py` | T3 | - | selfcheck | phủ: dna_report.py |
| `dot2_batch_selfcheck.py` | T3 | - | selfcheck | phủ: deploy_golive_dt5g_v4/golive_recommend_v23.py, pt_8l_daily.sh (+1) |
| `dt5g_chain_freshness_selfcheck.py` | T3 | - | selfcheck | phủ: assert_chain_outputs.sh, build_dt_4gate.py (+6) |
| `due_diligence_selfcheck.py` | T3 | - | selfcheck | phủ: bot_execute.py, trading_bot/__init__.py (+2) |
| `dynamic_no_chase_ceiling_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/discretionary_accumulation_inject.py, trading_bot/__init__.py (+4) |
| `excluded_tickers_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/plan.py |
| `exdate_price_frame_selfcheck.py` | T3 | - | selfcheck | phủ: corp_action_lib.py, mike/bin/lag_entry_anchor.py (+9) |
| `expected_volume_pacing_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/config.py (+3) |
| `extreme_regime_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/config.py (+3) |
| `eyrisk_selector_selfcheck.py` | T3 | - | selfcheck | phủ: custom_basket.py, simulate_holistic_nav.py |
| `failc_residual_selfcheck.py` | T3 | - | selfcheck | phủ: edge_health_monitor.py |
| `failopen_failclosed_selfcheck.py` | T3 | - | selfcheck | phủ: rating_8l.py |
| `failopen_telegram_refresh_selfcheck.py` | T3 | - | selfcheck | phủ: bot_execute.py, rating_8l_history.py |
| `fetch_bdi_daily_selfcheck.py` | T3 | - | selfcheck | phủ: fetch_bdi_daily.py |
| `fill_lagging_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/config.py (+1) |
| `freshness_ops_selfcheck.py` | T3 | - | selfcheck | phủ: lag_liq_ledger.py, mike/bin/bq_freshness_check.sh (+12) |
| `gdkhq_rollout_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/exdate_gate.py (+3) |
| `ghost_order_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/brokers.py (+3) |
| `hard_no_chase_ceiling_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/config.py (+2) |
| `hnx_transfer_selfcheck.py` | T3 | - | selfcheck | phủ: bot_execute.py, mike/bin/hose_membership_refresh.py (+3) |
| `hybrid_fill_timing_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/config.py (+3) |
| `idle_cash_age_selfcheck.py` | T3 | - | selfcheck | phủ: simulate_holistic_nav.py |
| `lag_adv_basis_selfcheck.py` | T3 | - | selfcheck | phủ: lag_adv_basis.py, pt_v22_dt5g.py |
| `lag_adv_cap_selfcheck.py` | T3 | - | selfcheck | phủ: bot_execute.py, trading_bot/__init__.py (+3) |
| `lag_dd_zone_gate_selfcheck.py` | T3 | - | selfcheck | phủ: bot_execute.py, trading_bot/__init__.py (+1) |
| `lag_forensic_filter_selfcheck.py` | T3 | - | selfcheck | phủ: lag_forensic_filter.py, lag_live_schedule.py (+1) |
| `lag_governance_order_gate_selfcheck.py` | T3 | - | selfcheck | phủ: bot_execute.py, lag_forensic_filter.py (+2) |
| `lag_liq_signal_filter_selfcheck.py` | T3 | - | selfcheck | phủ: custom30.py, lag_liq_ledger.py (+3) |
| `lag_live_schedule_selfcheck.py` | T3 | - | selfcheck | phủ: lag_live_schedule.py |
| `lag_rating_filter_selfcheck.py` | T3 | - | selfcheck | phủ: lag_rating_filter.py, simulate_holistic_nav.py |
| `lag_rating_gate_snapshot_selfcheck.py` | T3 | - | selfcheck | phủ: lag_rating_filter.py |
| `lag_rating_order_gate_selfcheck.py` | T3 | - | selfcheck | phủ: lag_rating_filter.py, trading_bot/__init__.py (+1) |
| `lag_rating_stale_selfcheck.py` | T3 | - | selfcheck | phủ: lag_rating_filter.py, simulate_holistic_nav.py (+1) |
| `lagged_cache_adjusted_selfcheck.py` | T3 | - | selfcheck | phủ: lagged_cache_adjusted.py, refresh_lagged_caches.py |
| `loan_package_multi_account_selfcheck.py` | T3 | - | selfcheck | phủ: dnse_api.py, mike/bin/discretionary_accumulation_inject.py (+4) |
| `loan_package_resolution_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/brokers.py (+1) |
| `logto_silent_defaults_selfcheck.py` | T3 | - | selfcheck | phủ: capit_episode.py, sector_lens_monitor.py |
| `macro_gate_health_tz_selfcheck.py` | T3 | - | selfcheck | phủ: macro_healthcheck.py, macro_state_live.py |
| `macro_healthcheck_sbv_reconfirm_selfcheck.py` | T3 | - | selfcheck | phủ: macro_healthcheck.py, sbv_policy_verify.py |
| `macro_killswitch_a_selfcheck.py` | T3 | - | selfcheck | phủ: deposit_rate_vn.py |
| `mike/agents/Mafee/reconcile_parents_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/executor.py (+1) |
| `mike/agents/Taylor/anomaly_escalate_selfcheck.py` | T3 | - | selfcheck | phủ: mike/agents/Taylor/anomaly_scan.py, mike/bin/anomaly_escalate.py |
| `mike/agents/Taylor/capit_dd_gate_selfcheck.py` | T3 | - | selfcheck | phủ: anomaly_gate.py, simulate_holistic_nav.py |
| `mike/agents/Taylor/chase_cap_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/config.py (+1) |
| `mike/agents/Taylor/insider_flags_selfcheck.py` | T3 | - | selfcheck | phủ: anomaly_gate.py, mike/agents/Taylor/insider_flags.py |
| `mike/agents/Taylor/seccap_dyn_selfcheck.py` | T3 | - | selfcheck | phủ: custom_basket.py, simulate_holistic_nav.py |
| `mike/agents/Taylor/universe_freshness_selfcheck.py` | T3 | - | selfcheck | phủ: mike/agents/Taylor/anomaly_scan.py |
| `mike/agents/Winston/freshness_warn_selfcheck.py` | T3 | - | selfcheck | phủ: anomaly_gate.py, dt5g_freshness.py (+6) |
| `mike/bin/adjfactor_drift_detect_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/adjfactor_drift_alert.sh, mike/bin/adjfactor_drift_daily.sh (+4) |
| `mike/bin/ai_momentum_cron_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/ai_momentum_cron.sh, mike/bin/notify.sh |
| `mike/bin/annualization_basis_selfcheck.py` | T3 | - | selfcheck | phủ: wc_env.sh |
| `mike/bin/append_event_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/append_event.sh, mike/bin/finding_measured_by.py (+2) |
| `mike/bin/arch_noise_gate_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/arch_noise_gate.py, mike/bin/notify_thread.sh |
| `mike/bin/auto_exit_disc_selfcheck.py` | T3 | - | selfcheck | phủ: auto_exit_rules.py, mike/bin/auto_exit_inject.py (+7) |
| `mike/bin/auto_exit_inject_selfcheck.py` | T3 | - | selfcheck | phủ: capit_episode.py, mike/bin/auto_exit_inject.py (+6) |
| `mike/bin/backup_freshness_check_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/backup_freshness_check.sh |
| `mike/bin/bctc_q3_chain_wiring_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/bq_freshness_check.sh |
| `mike/bin/book_clearing_g3_selfcheck.py` | T3 | - | selfcheck | phủ: bot_execute.py, mike/bin/apply_book_transfers.py (+12) |
| `mike/bin/bq_freshness_check_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/bq_freshness_check.sh, mike/bin/gate_source_check.py (+5) |
| `mike/bin/bq_freshness_morning_selfcheck.sh` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/vn_market.py |
| `mike/bin/bq_price_freeze_gate_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/bq_freshness_check.sh |
| `mike/bin/broker_fill_confirm_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/broker_fill_confirm.py |
| `mike/bin/build_universe_pit_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/build_universe_pit.py |
| `mike/bin/bus_question_closure_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/append_event.sh, mike/bin/bus_question_audit.py (+1) |
| `mike/bin/bus_question_housekeeping_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/bus_question_housekeeping.py, mike/bin/check_report_cadence.sh (+1) |
| `mike/bin/cash_identity_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/account_cash_flows.py, mike/bin/cash_identity.py (+9) |
| `mike/bin/check_report_cadence_quarterly_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/append_event.sh, mike/bin/check_report_cadence.sh (+1) |
| `mike/bin/check_report_cadence_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/append_event.sh, mike/bin/bus_question_audit.py (+1) |
| `mike/bin/circuit_expiry_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/dispatch.sh, mike/bin/mike_json.py |
| `mike/bin/claim_reply_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/jobs.sh, mike/bin/mike_json.py |
| `mike/bin/classifier_denial_count_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/classifier_denial_count.py |
| `mike/bin/clear_books_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/clear_books.py, mike/bin/dnse_fee_rates.py (+1) |
| `mike/bin/cli_provider_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/append_event.sh, mike/bin/consolidate.sh (+4) |
| `mike/bin/close_plan_approval_questions_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/bus_question_audit.py, mike/bin/close_plan_approval_questions.py |
| `mike/bin/code_quality_autodispatch_selfcheck.sh` | T3 | - | selfcheck | phủ: macro_healthcheck.py, macro_state_live.py (+3) |
| `mike/bin/code_quality_weekly_scope_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/code_quality_scope.py, mike/bin/code_quality_weekly.sh (+2) |
| `mike/bin/collect_order_history_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/collect_order_history.py, mike/bin/verify_account_snapshot.py |
| `mike/bin/commit_collision_gate_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/consolidate.sh, mike/bin/cron_health_check_daily.sh (+11) |
| `mike/bin/commodity_cycle_forward_tracker_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/commodity_cycle_forward_tracker.py |
| `mike/bin/commodity_freshness_monitor_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/commodity_freshness_monitor.py |
| `mike/bin/commodity_nowcast_block_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/commodity_nowcast_block.py |
| `mike/bin/commodity_sue_decomp_forward_tracker_selfcheck.py` | T3 | - | selfcheck | phủ: lag_live_schedule.py, mike/bin/commodity_sue_decomp_forward_tracker.py |
| `mike/bin/compute_active_nav_broker_fills_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/broker_fill_confirm.py, mike/bin/compute_active_nav.py (+3) |
| `mike/bin/compute_active_nav_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/compute_active_nav.py, mike/bin/compute_jit_unpark.py (+3) |
| `mike/bin/compute_jit_unpark_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/compute_jit_unpark.py, mike/bin/park_holdings.py |
| `mike/bin/compute_park_trim_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/compute_jit_unpark.py, mike/bin/compute_park_trim.py (+4) |
| `mike/bin/corp_action_auto_confirm_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/corp_action_auto_confirm.py |
| `mike/bin/corp_action_broker_detect_selfcheck.py` | T3 | - | selfcheck | phủ: corp_action_lib.py, mike/bin/corp_action_auto_confirm.py (+8) |
| `mike/bin/corp_action_feed_canary_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/corp_action_feed_canary.py, wc_env.sh |
| `mike/bin/corp_action_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/corp_actions.py, mike/bin/park_holdings.py (+1) |
| `mike/bin/corp_actions_skip_unsupported_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/corp_actions.py, mike/bin/park_holdings.py (+1) |
| `mike/bin/corp_actions_verify_cashleg_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/corp_actions.py, mike/bin/dividend_adjusted_return.py |
| `mike/bin/cq_20261129_wags_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/append_event.sh, mike/bin/bq_freshness_check.sh (+6) |
| `mike/bin/cron_health_check_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/cron_health_check.py |
| `mike/bin/daily_dashboard_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/daily_dashboard.py, mike/bin/daily_decision_topic.py |
| `mike/bin/daily_decision_plan_status_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/daily_decision_topic.py |
| `mike/bin/daily_decision_topic_wt_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/daily_decision_topic.py |
| `mike/bin/daily_nav_snapshot_broker_fills_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/daily_nav_snapshot.py, mike/bin/exdate_frame.py (+1) |
| `mike/bin/daily_nav_snapshot_corpaction_error_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/daily_nav_snapshot.py, mike/bin/verify_account_snapshot.py |
| `mike/bin/daily_nav_snapshot_from_raw_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/corp_action_daily.py, mike/bin/corp_actions.py (+3) |
| `mike/bin/daily_retro_failcause_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/daily_retro.sh, mike/bin/usage_limit_phrases.sh |
| `mike/bin/daily_retro_measured_by_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/classifier_denial_count.py, mike/bin/daily_retro.sh (+4) |
| `mike/bin/dd_forward_outcome_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/dd_forward_outcome.py |
| `mike/bin/dd_price_zone_watch_selfcheck.py` | T3 | - | selfcheck | phủ: corp_action_lib.py, mike/bin/dd_price_zone_watch.py (+2) |
| `mike/bin/dd_zone_candidates_block_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/dd_price_zone_watch.py, mike/bin/dd_zone_candidates_block.py |
| `mike/bin/dd_zone_candidates_daily_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/dd_price_zone_watch.py, mike/bin/dd_zone_candidates_daily.sh (+1) |
| `mike/bin/dd_zone_candidates_funnel_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/dd_price_zone_watch.py, mike/bin/discretionary_candidate_funnel.py |
| `mike/bin/decision_actions_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/append_event.sh, mike/bin/decision_actions.py |
| `mike/bin/decision_inbox_cog_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/decision_inbox.py |
| `mike/bin/decision_inbox_r2_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/decision_actions.py, mike/bin/decision_inbox.py |
| `mike/bin/decision_inbox_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/append_event.sh, mike/bin/close_bus_question.py (+1) |
| `mike/bin/discretionary_accumulation_inject_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/discretionary_accumulation_inject.py, mike/bin/exdate_frame.py (+4) |
| `mike/bin/discretionary_candidate_funnel_selfcheck.py` | T3 | - | selfcheck | phủ: anomaly_gate.py, mike/bin/daily_decision_topic.py (+2) |
| `mike/bin/discretionary_dd_pick_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/discretionary_dd_pick.py |
| `mike/bin/discretionary_margin_gate_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/corp_actions.py, mike/bin/daily_nav_snapshot.py (+2) |
| `mike/bin/dispatch_bg_export_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/dispatch.sh |
| `mike/bin/dispatch_discord_topic_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/append_event.sh, mike/bin/consolidate.sh (+4) |
| `mike/bin/dispatch_loop_hint_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/dispatch.sh, mike/bin/dispatch_loop_hint.py |
| `mike/bin/dispatch_question_hint_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/dispatch.sh, mike/bin/dispatch_question_hint.py |
| `mike/bin/dispatch_round_cap_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/bq_freshness_check.sh, mike/bin/check_report_cadence.sh (+7) |
| `mike/bin/dispatch_tiny_prompt_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/dispatch.sh, mike/bin/ops_health_check.sh (+1) |
| `mike/bin/dispatch_token_telemetry_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/dispatch.sh, mike/bin/job_telemetry.py (+1) |
| `mike/bin/dispatch_wakeup_gate_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/dispatch.sh, mike/bin/wakeup_audit.py |
| `mike/bin/dispatch_wakeup_hint_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/dispatch.sh, mike/bin/dispatch_wakeup_hint.py |
| `mike/bin/dispatch_wc_root_anchor_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/dispatch.sh, preflight_bq_cache.py (+1) |
| `mike/bin/dividend_adjusted_return_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/dividend_adjusted_return.py |
| `mike/bin/dt5g_publish_runs_selfcheck.py` | T3 | - | selfcheck | phủ: macro_state_live.py, mike/bin/dt5g_writer_watch.py (+2) |
| `mike/bin/dt5g_publisher_gate_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/bq_freshness_check.sh, mike/bin/notify.sh (+1) |
| `mike/bin/dt5g_writer_watch_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/append_event.sh, mike/bin/dt5g_writer_watch.py (+2) |
| `mike/bin/due_diligence_corp_flags_selfcheck.py` | T3 | - | selfcheck | phủ: corp_action_lib.py, mike/bin/wc_paths.py (+2) |
| `mike/bin/egg_transfer_alert_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/egg_transfer_alert.py, mike/bin/wc_paths.py (+6) |
| `mike/bin/ensure_followup_wakeup_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/ensure_followup_wakeup.py, mike/bin/wake_thread.sh |
| `mike/bin/eod_delivery_wiring_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/eod_trading_report.sh |
| `mike/bin/eod_report_v2_failopen_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/report_delivery_gate.py, mike/bin/report_v2/build.py |
| `mike/bin/eod_trading_report_account_filter_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/broker_fill_confirm.py, mike/bin/eod_trading_report.sh (+5) |
| `mike/bin/exdate_frame_cashleg_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/corp_actions.py, mike/bin/exdate_frame.py |
| `mike/bin/exdate_frame_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/compute_active_nav.py, mike/bin/compute_jit_unpark.py (+5) |
| `mike/bin/exrights_price_basis_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/daily_nav_snapshot.py, mike/bin/verify_account_snapshot.py |
| `mike/bin/fa_ratings_8l_future_rows_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/notify_thread.sh |
| `mike/bin/fa_ratings_ticker_gate_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/fa_ratings_earnings_window_daily.sh, mike/bin/notify.sh (+2) |
| `mike/bin/failopen_batch1_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/account_cash_flows.py, mike/bin/bot_heartbeat.sh (+1) |
| `mike/bin/fill_timing_monitor_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/fill_timing_monitor.py |
| `mike/bin/filter_lag_entry_window_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/filter_lag_entry_window.py, trading_bot/__init__.py (+1) |
| `mike/bin/fleet_backup_guard_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/fleet_backup.sh |
| `mike/bin/forensic_flag_review_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/forensic_flag_review_check.py |
| `mike/bin/fund_bench_cron_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/fund_bench_cron.sh |
| `mike/bin/fund_restatement_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/nav_unit_ledger.py, wc_env.sh |
| `mike/bin/gate_block_question_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/append_event.sh, mike/bin/bus_question_audit.py (+10) |
| `mike/bin/github_pat_expiry_check_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/notify_thread.sh |
| `mike/bin/hose_membership_refresh_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/hose_membership_refresh.py |
| `mike/bin/incidents_index_sync_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/incidents_index_sync.py |
| `mike/bin/intraday_price_watch_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/dispatch.sh, mike/bin/intraday_cutloss_engine.py (+1) |
| `mike/bin/job_cancel_guard_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/append_event.sh, mike/bin/consolidate.sh (+5) |
| `mike/bin/job_handoff_digest_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/job_handoff_digest.py |
| `mike/bin/kb_nightly_backup_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/kb_nightly.sh |
| `mike/bin/kb_nightly_ctxbloat_split_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/ctxbloat_fact_check.py, mike/bin/dispatch.sh (+1) |
| `mike/bin/kb_nightly_phase1_atomic_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/kb_nightly.sh |
| `mike/bin/lag_dd_gate_selfcheck.py` | T3 | - | selfcheck | phủ: anomaly_gate.py, mike/bin/lag_dd_ack.py (+3) |
| `mike/bin/lag_plan_calendar_check_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/lag_plan_calendar_check.py, mike/bin/send_plan_report.sh |
| `mike/bin/lag_plan_consistency_check_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/lag_plan_consistency_check.py, mike/bin/notify.sh (+2) |
| `mike/bin/lag_require_confirmed_prompt_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/bq_freshness_check.sh |
| `mike/bin/lag_rights_exit_hold_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/auto_exit_inject.py, mike/bin/lag_rights_exit_hold.py (+2) |
| `mike/bin/ledger_anchor_check_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/ledger_anchor_check.py |
| `mike/bin/ledger_seal_weekly_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/ledger_anchor_check.py, mike/bin/ledger_seal_weekly.py (+2) |
| `mike/bin/livermore_report_block_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/livermore_common.py, mike/bin/livermore_report_block.py (+2) |
| `mike/bin/livermore_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/livermore_common.py, mike/bin/livermore_run.sh (+2) |
| `mike/bin/macro_indicator_freshness_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/bq_freshness_check.sh, mike/bin/macro_indicator_freshness.py |
| `mike/bin/manual_actions_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/broker_fill_confirm.py, mike/bin/daily_nav_snapshot.py (+5) |
| `mike/bin/measured_by_warn_report_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/measured_by_warn_report.py |
| `mike/bin/merge_park_orders_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/dnse_fee_rates.py, mike/bin/merge_park_orders.py |
| `mike/bin/mike_json_archive_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/mike_json.py |
| `mike/bin/mike_json_has_event_prefix_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/mike_json.py |
| `mike/bin/nav_corpaction_gate_e2e_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/cash_identity.py, mike/bin/corp_action_daily.py (+3) |
| `mike/bin/nav_cum_dividend_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/daily_nav_snapshot.py, mike/bin/wc_paths.py |
| `mike/bin/nav_derivative_margin_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/account_cash_flows.py, mike/bin/cash_identity.py (+9) |
| `mike/bin/nav_exdate_forecast_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/nav_exdate_forecast.py |
| `mike/bin/nav_flow_term_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/account_cash_flows.py, mike/bin/nav_period_returns.py (+1) |
| `mike/bin/nav_jump_flow_gate_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/account_cash_flows.py, mike/bin/daily_nav_snapshot.py (+1) |
| `mike/bin/nav_ledger_vault_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/nav_unit_ledger.py, trading_bot/__init__.py (+2) |
| `mike/bin/nav_loss_brake_monitor_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/nav_loss_brake_monitor.py |
| `mike/bin/nav_period_benchmark_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/account_cash_flows.py, mike/bin/nav_period_returns.py (+3) |
| `mike/bin/nav_scripts_2account_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/daily_nav_snapshot.py, mike/bin/verify_account_snapshot.py (+4) |
| `mike/bin/nav_scripts_sandbox_selfcheck.py` | T3 | - | selfcheck | phủ: wc_env.sh |
| `mike/bin/nav_sleeve_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/account_cash_flows.py, mike/bin/nav_sleeve.py (+1) |
| `mike/bin/nav_snapshot_daily_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/cash_identity.py, mike/bin/compute_active_nav.py (+11) |
| `mike/bin/nav_sync_retry_rc_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/append_event.sh, mike/bin/daily_nav_snapshot.py (+2) |
| `mike/bin/nav_unit_ledger_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/account_cash_flows.py, mike/bin/cash_identity.py (+15) |
| `mike/bin/notify_discord_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/discord_channel.sh, mike/bin/notify_discord.sh |
| `mike/bin/notify_thread_argswap_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/discord_channel.sh, mike/bin/notify_thread.sh |
| `mike/bin/now_injection_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/discord_channel.sh |
| `mike/bin/oddlot_full_exit_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/auto_exit_inject.py, mike/bin/compute_jit_unpark.py (+8) |
| `mike/bin/opening_window_l2_poll_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/opening_window_l2_poll.py |
| `mike/bin/ops_health_check_autofix_dryrun_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/ops_health_check.sh |
| `mike/bin/ops_health_check_lossbrake_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/ops_health_check.sh |
| `mike/bin/ops_health_check_rejected_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/ops_health_check.sh |
| `mike/bin/orb_drift_monitor_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/orb_drift_monitor.py |
| `mike/bin/orphan_lot_blocked_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/auto_exit_inject.py, mike/bin/park_holdings.py (+1) |
| `mike/bin/paper_checkpoint_escalation_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/append_event.sh, mike/bin/dispatch.sh (+4) |
| `mike/bin/paper_report_render_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/daily_nav_snapshot.py, mike/bin/paper_programs_daily_report.py (+1) |
| `mike/bin/park_chain_alert_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/append_event.sh, mike/bin/jit_unpark_daily.sh (+2) |
| `mike/bin/park_holdings_manual_lot_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/park_holdings.py, mike/bin/wc_paths.py |
| `mike/bin/park_holdings_statement_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/broker_fill_confirm.py, mike/bin/park_holdings.py |
| `mike/bin/park_holdings_transfer_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/auto_exit_inject.py, mike/bin/park_holdings.py (+3) |
| `mike/bin/park_rail_consistency_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/compute_park_trim.py, mike/bin/wc_paths.py |
| `mike/bin/period_table_32_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/nav_period_returns.py, mike/bin/period_table_32.py (+1) |
| `mike/bin/plan_funding_gate_fee_sync_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/dnse_fee_rates.py |
| `mike/bin/plan_gate_holiday_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/bq_freshness_check.sh, mike/bin/gate_block_question.py (+4) |
| `mike/bin/plan_gate_recovery_selfcheck.py` | T3 | - | selfcheck | phủ: daily_refresh_v34b_linux.sh, mike/bin/plan_gate_recovery.py (+1) |
| `mike/bin/plan_position_drift_check_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/append_event.sh, mike/bin/plan_position_drift_check.py (+4) |
| `mike/bin/pnj_q3_review_watch_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/pnj_q3_review_watch.py |
| `mike/bin/preempt_wakeup_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/dispatch.sh |
| `mike/bin/prefetch_dnse_statement_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/prefetch_dnse_statement.sh |
| `mike/bin/preflight_order_invariants_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/preflight_check.sh |
| `mike/bin/production_manifest_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/jobs.sh, mike/bin/production_manifest.py |
| `mike/bin/prune_depth_gate_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/prune_depth_gate.py |
| `mike/bin/question_commit_hint_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/dispatch.sh, mike/bin/question_commit_hint.py (+2) |
| `mike/bin/rating_8l_forward_tracker_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/rating_8l_forward_tracker.py |
| `mike/bin/reconcile_equity_egg_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/wc_paths.py, trading_bot/__init__.py (+1) |
| `mike/bin/reconcile_equity_realized_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/dividend_adjusted_return.py, mike/bin/verify_account_snapshot.py |
| `mike/bin/report_delivery_gate_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/nav_period_returns.py, mike/bin/report_delivery_gate.py |
| `mike/bin/report_delivery_ledger_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/account_cash_flows.py, mike/bin/nav_period_returns.py (+6) |
| `mike/bin/report_gate_quarterly_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/nav_period_returns.py, mike/bin/report_delivery_gate.py (+1) |
| `mike/bin/report_return_gate_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/dividend_adjusted_return.py, mike/bin/report_return_gate.py (+1) |
| `mike/bin/report_v2_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/nav_period_returns.py, mike/bin/report_delivery_gate.py (+6) |
| `mike/bin/retro_escalate_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/append_event.sh, mike/bin/daily_retro.sh (+3) |
| `mike/bin/retro_precollect_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/retro_precollect.py |
| `mike/bin/retro_relay_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/retro_escalate.py |
| `mike/bin/rights_issue_alert_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/capital_raise_lib.py, mike/bin/notify.sh (+1) |
| `mike/bin/rights_subscription_qty_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/corp_action_daily.py, mike/bin/daily_nav_snapshot.py (+3) |
| `mike/bin/rights_subscription_selfcheck.py` | T3 | - | selfcheck | phủ: capit_episode.py, mike/bin/auto_exit_inject.py (+15) |
| `mike/bin/rights_terp_price_gate_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/corp_action_daily.py, mike/bin/daily_nav_snapshot.py (+4) |
| `mike/bin/runonce_label_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/ops_health_check.sh, trading_bot/__init__.py |
| `mike/bin/savings_hurdle_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/nav_period_returns.py, mike/bin/savings_hurdle.py |
| `mike/bin/second_opinion_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/append_event.sh, mike/bin/dispatch.sh |
| `mike/bin/sector_valuation_lens_selfcheck.py` | T3 | - | selfcheck | phủ: alt_valuation_lens.py, mike/bin/sector_valuation_lens.py |
| `mike/bin/selfcheck_baseline_diff_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/ops_health_check.sh, mike/bin/selfcheck_baseline_diff.py (+2) |
| `mike/bin/selfcheck_macro_snapshot_asof.py` | T3 | - | selfcheck | phủ: wc_env.sh |
| `mike/bin/send_plan_report_aei_notes_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/send_plan_report.sh, mike/bin/wc_paths.py |
| `mike/bin/send_plan_report_capit_v2_selfcheck.py` | T3 | - | selfcheck | phủ: capit_select_v2.py, mike/bin/send_plan_report.sh |
| `mike/bin/send_plan_report_ddzone_wire_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/send_plan_report.sh |
| `mike/bin/send_plan_report_nowcast_wire_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/send_plan_report.sh |
| `mike/bin/send_plan_report_orb_wire_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/send_plan_report.sh |
| `mike/bin/send_plan_report_orders_hash_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/gate_block_question.py, mike/bin/send_plan_report.sh |
| `mike/bin/send_plan_report_park_jit_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/send_plan_report.sh, mike/bin/wc_paths.py |
| `mike/bin/send_plan_report_state_gate_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/gate_source_check.py, mike/bin/send_plan_report.sh |
| `mike/bin/session_limit_resume_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/dispatch.sh, mike/bin/limit_reset.py (+3) |
| `mike/bin/shadow_v22_view_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/discretionary_candidate_funnel.py, mike/bin/discretionary_dd_pick.py (+2) |
| `mike/bin/signal_holds_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/signal_holds.py |
| `mike/bin/snapshot_corp_action_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/snapshot_corp_action_daily.py |
| `mike/bin/snapshot_macro_commodity_vintage_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/snapshot_macro_commodity_vintage.py |
| `mike/bin/staleness_watch_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/staleness_watch.py |
| `mike/bin/stop_circuit_breaker_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/heartbeat.sh, mike/bin/mike_json.py (+2) |
| `mike/bin/stop_wakeup_gate_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/wakeup_audit.py |
| `mike/bin/strategy_fit_dashboard_selfcheck.py` | T3 | - | selfcheck | phủ: deploy_golive_dt5g_v4/golive_recommend_v23.py, deposit_rate_vn.py (+2) |
| `mike/bin/strategy_fit_email_attach_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/check_report_cadence.sh, mike/bin/eod_trading_report.sh (+4) |
| `mike/bin/summary_parse_position_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/cron_health_check_daily.sh, mike/bin/daily_retro.sh |
| `mike/bin/sunday_plan_round_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/auto_exit_inject_daily.sh, mike/bin/bq_freshness_check.sh (+6) |
| `mike/bin/surface_question_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/notify_thread.sh |
| `mike/bin/thesis_card_watch_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/thesis_card_watch.py, mike/bin/thesis_cards.py |
| `mike/bin/thesis_cards_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/thesis_cards.py |
| `mike/bin/thesis_cards_sync_ddref_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/thesis_cards.py |
| `mike/bin/ticker_integrity_precheck_selfcheck.py` | T3 | - | selfcheck | phủ: daily_refresh_v34b_linux.sh, mike/bin/notify.sh |
| `mike/bin/treasury_buyback_window_monitor_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/treasury_buyback_window_monitor.py, mike/bin/wc_paths.py (+1) |
| `mike/bin/tz_anchor_gate_selfcheck.py` | T3 | - | selfcheck | phủ: bot_execute.py, mike/bin/dispatch.sh |
| `mike/bin/universe_gap_fill_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/bq_freshness_check.sh, mike/bin/build_universe_pit.py (+1) |
| `mike/bin/universe_pit_quality_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/build_universe_pit.py, mike/bin/build_universe_pit_quality.py |
| `mike/bin/vendor_mismatch_alert_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/append_event.sh, mike/bin/notify_thread.sh (+2) |
| `mike/bin/verify_account_snapshot_bq_price_date_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/verify_account_snapshot.py |
| `mike/bin/verify_account_snapshot_broker_positions_marketprice_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/verify_account_snapshot.py |
| `mike/bin/verify_account_snapshot_broker_qty_reconcile_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/verify_account_snapshot.py |
| `mike/bin/verify_account_snapshot_corp_action_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/verify_account_snapshot.py |
| `mike/bin/verify_account_snapshot_lot_reset_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/verify_account_snapshot.py |
| `mike/bin/verify_finding_bg_job_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/mike_json.py |
| `mike/bin/wags_arch_review_round2_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/bus_question_audit.py, mike/bin/close_bus_question.py (+4) |
| `mike/bin/wags_autofix_postq_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/wags_autofix.sh |
| `mike/bin/wags_bus_question_pending_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/bus_question_audit.py, mike/bin/wags_bus_question_pending.py |
| `mike/bin/wags_bus_verdict_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/wags_autofix.sh, mike/bin/wags_bus_verdict.py |
| `mike/bin/wags_dispatch_dead_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/dispatch_round_cap.py, mike/bin/wags_autofix.sh |
| `mike/bin/wags_since_filter_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/wags_autofix.sh, mike/bin/wags_risk_tier.py |
| `mike/bin/wags_verdict_parse_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/wags_verdict_parse.py |
| `mike/bin/wait_for_artifact_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/hit_details_daily.sh, mike/bin/wait_for_artifact.sh |
| `mike/bin/wake_debounce_selfcheck.sh` | T3 | - | selfcheck | phủ: mike/bin/wake_thread.sh |
| `mike/bin/wake_thread_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/wake_thread.sh |
| `mike/bin/wakeup_audit_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/wakeup_audit.py |
| `mike/bin/wakeup_profile_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/wakeup_profile.py |
| `mike/bin/watcher_slow_threshold_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/watcher_slow_threshold.py |
| `mike/bin/weekly_orphan_review_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/weekly_orphan_review.py |
| `mike/bin/work_ledger_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/work_ledger.py, mike/bin/work_tree_build.py |
| `mike/bin/work_tree_server_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/work_ledger.py, mike/bin/work_tree_server.py |
| `mike/bin/worktree_stale_check_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/report_return_gate.py, mike/bin/worktree_stale_check.py (+1) |
| `mike/bin/write_scope_conflict_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/dispatch.sh, mike/bin/mike_json.py (+1) |
| `money_path_freshness_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/bq_freshness_check.sh, mike/bin/compute_active_nav.py (+4) |
| `net_offsetting_orders_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/plan.py |
| `netting_recon_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/netting_recon.py (+1) |
| `newdeals_season_selfcheck.py` | T3 | - | selfcheck | phủ: newdeals_season.py |
| `orb_futures_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/notify_telegram.sh, trading_bot/__init__.py (+1) |
| `order_book_shadow_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/brokers.py (+3) |
| `oshares_dcf_selfcheck.py` | T3 | - | selfcheck | phủ: corp_action_lib.py, custom_basket.py (+12) |
| `oshares_wire_selfcheck.py` | T3 | - | selfcheck | phủ: oshares_pit.py, rating_8l.py |
| `pacing_horizon_note_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/plan.py |
| `paper_main_window_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/brokers.py (+3) |
| `paper_probe_netting_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/paper_main_probe_plan.py, trading_bot/__init__.py (+1) |
| `phs_flash_api_selfcheck.py` | T3 | - | selfcheck | phủ: phs_flash_api.py, trading_bot/__init__.py (+1) |
| `plan_cash_commitment_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/plan_cash_commitment.py (+1) |
| `plan_check_field_schema_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/config.py (+3) |
| `plan_funding_gate_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/plan_funding_gate.py |
| `probe_linger_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/config.py (+2) |
| `quote_l2_logging_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/brokers.py |
| `rating8l_eff_guard_selfcheck.py` | T3 | - | selfcheck | phủ: rating_8l_history.py |
| `rating_8l_bank_nodata_selfcheck.py` | T3 | - | selfcheck | phủ: rating_8l.py, rating_8l_history.py |
| `rating_8l_history_bank_aq_selfcheck.py` | T3 | - | selfcheck | phủ: rating_8l_history.py |
| `rating_8l_history_bank_nodata_gate_selfcheck.py` | T3 | - | selfcheck | phủ: rating_8l_history.py |
| `rating_8l_phase0_selfcheck.py` | T3 | - | selfcheck | phủ: capit_select_v2.py, custom_basket.py (+4) |
| `rating_pit_filter_selfcheck.py` | T3 | - | selfcheck | phủ: deploy_golive_dt5g_v4/golive_recommend_v23.py, hit_details.py (+1) |
| `refresh_deposit_cctg_weekly_selfcheck.py` | T3 | - | selfcheck | phủ: append_deposit_rate.py, cctg_rate_vn.py (+2) |
| `refresh_earnings_surprise_pkl_selfcheck.py` | T3 | - | selfcheck | phủ: lag_live_schedule.py, refresh_earnings_surprise_pkl.py (+1) |
| `refresh_skip_participation_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/brokers.py (+4) |
| `restate_guard_selfcheck.sh` | T3 | - | selfcheck | phủ: restate_guard.sh |
| `route_selector_selfcheck.py` | T3 | - | selfcheck | phủ: custom_basket.py |
| `rubber_weekly_selfcheck.py` | T3 | - | selfcheck | phủ: rubber_trend_break.py, rubber_weekly.py |
| `rule_a_ceiling_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/brokers.py (+4) |
| `rule_a_ref_guard_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/brokers.py (+4) |
| `sbv_policy_verify_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/notify_thread.sh, refresh_deposit_cctg_weekly.sh (+1) |
| `sell_adv_cap_selfcheck.py` | T3 | - | selfcheck | phủ: simulate_holistic_nav.py |
| `sell_loan_package_selfcheck.py` | T3 | - | selfcheck | phủ: mike/bin/bot_heartbeat.sh, mike/bin/ops_health_check.sh (+3) |
| `sell_split_by_loan_package_selfcheck.py` | T3 | - | selfcheck | phủ: dnse_api.py, trading_bot/__init__.py (+4) |
| `sync_cache_lock_selfcheck.py` | T3 | - | selfcheck | phủ: sync_bq_cache.py |
| `te_macro_crosscheck_selfcheck.py` | T3 | - | selfcheck | phủ: cpi_vn.py, sbv_macro_overlay.py (+1) |
| `te_weekly_bash_selfcheck.py` | T3 | - | selfcheck | phủ: refresh_deposit_cctg_weekly.sh |
| `tick_retry_selfcheck.py` | T3 | - | selfcheck | phủ: trading_bot/__init__.py, trading_bot/config.py (+2) |
| `universe_pit_p2_selfcheck.py` | T3 | - | selfcheck | phủ: bq_local_cache.py, custom_basket.py (+2) |
| `universe_pit_p3_selfcheck.py` | T3 | - | selfcheck | phủ: simulate_holistic_nav.py |
| `universe_pit_p4_selfcheck.py` | T3 | - | selfcheck | phủ: simulate_holistic_nav.py |
| `v4final_selector_selfcheck.py` | T3 | - | selfcheck | phủ: custom_basket.py, simulate_holistic_nav.py |
| `value_radar_norm5_selfcheck.py` | T3 | - | selfcheck | phủ: value_radar.py |

## Gốc

| loại | lịch/sự kiện/unit | script | tầng | file trong repo |
|---|---|---|---|---|
| cron | `30 8 * * 1-5` | papertrade_daily.sh | T1 | `papertrade_daily.sh` |
| cron | `20 12 * * 1-5` | pt_8l_daily.sh | T1 | `pt_8l_daily.sh` |
| cron | `35 12 * * 1-5` | telegram_run_daily.sh | T1 | `telegram_run_daily.sh` |
| cron | `30 11 * * 1-5` | daily_refresh_v34b_linux.sh | T1 | `daily_refresh_v34b_linux.sh` |
| cron | `0 1 5 * *` | auto_update_commodity_wb.sh | T1 | `auto_update_commodity_wb.sh` |
| cron | `0 1 10 * *` | auto_update_commodity_wb.sh | T1 | `auto_update_commodity_wb.sh` |
| cron | `7 * * * *` | consolidate.sh | T2 | `mike/bin/consolidate.sh` |
| cron | `*/10 * * * *` | watchdog.sh | T2 | `mike/bin/watchdog.sh` |
| cron | `*/10 * * * *` | discover_sessions.py | T2 | `mike/bin/discover_sessions.py` |
| cron | `*/10 * * * *` | resume_pending.py | T2 | `mike/bin/resume_pending.py` |
| cron | `35 11 * * 1-5` | rubber_weekly.sh | T1 | `rubber_weekly.sh` |
| cron | `0 17 * * *` | fleet_backup.sh | T2 | `mike/bin/fleet_backup.sh` |
| cron | `40 11 * * 1-5` | update_shares_live.sh | T1 | `update_shares_live.sh` |
| cron | `45 11 * * 1-5` | insider_flags.py | T1 | `mike/agents/Taylor/insider_flags.py` |
| cron | `45 16 * * 1-5` | sync_bq_cache_daily.sh | T1 | `sync_bq_cache_daily.sh` |
| cron | `@reboot` | start.sh | T2 | (ngoài repo / không file) |
| cron | `*/5 * * * *` | start.sh | T2 | (ngoài repo / không file) |
| cron | `10 11 * * 1-5` | fetch_new_listings_daily.sh | T1 | `fetch_new_listings_daily.sh` |
| cron | `0 12 * * 1-5` | bq_freshness_check.sh | T0 | `mike/bin/bq_freshness_check.sh` |
| cron | `15 13 * * 1-5` | compute_active_nav_all.sh | T0 | `mike/bin/compute_active_nav_all.sh` |
| cron | `30 13 * * 1-5` | inject_discretionary_orders.sh | T0 | `mike/bin/inject_discretionary_orders.sh` |
| cron | `40 13 * * 1-5` | auto_exit_inject_daily.sh | T0 | `mike/bin/auto_exit_inject_daily.sh` |
| cron | `50 13 * * 1-5` | plan_position_drift_check.py | T0 | `mike/bin/for_each_live_account.sh`, `mike/bin/plan_position_drift_check.py` |
| cron | `0 14 * * 1-5` | send_plan_report.sh | T0 | `mike/bin/for_each_live_account.sh`, `mike/bin/send_plan_report.sh` |
| cron | `0 16 * * 1-5` | send_plan_report.sh | T0 | `mike/bin/for_each_live_account.sh`, `mike/bin/send_plan_report.sh` |
| cron | `20 1 * * 1-5` | ops_health_check.sh | T2 | `mike/bin/for_each_live_account.sh`, `mike/bin/ops_health_check.sh` |
| cron | `45 1 * * 1-5` | preflight_check.sh | T0 | `mike/bin/for_each_live_account.sh`, `mike/bin/preflight_check.sh` |
| cron | `0 19 * * *` | kb_nightly.sh | T2 | `mike/bin/kb_nightly.sh` |
| cron | `0 2,8,14,20 * * *` | worktree_cleanup_daily.sh | T2 | `mike/bin/worktree_cleanup_daily.sh` |
| cron | `30 17 * * *` | daily_retro.sh | T2 | `mike/bin/daily_retro.sh` |
| cron | `5 2 * * 1-5` | run_bot.sh | T0 | `mike/bin/run_bot.sh` |
| cron | `5 2 * * 1-5` | run_bot.sh | T0 | `mike/bin/run_bot.sh` |
| cron | `*/5 2-7 * * 1-5` | bot_heartbeat.sh | T0 | `mike/bin/bot_heartbeat.sh` |
| cron | `*/5 2-7 * * 1-5` | bot_heartbeat.sh | T0 | `mike/bin/bot_heartbeat.sh` |
| cron | `30 4 * * 1-5` | pkill | T0 | (ngoài repo / không file) |
| cron | `30 4 * * 1-5` | pkill | T0 | (ngoài repo / không file) |
| cron | `31 4 * * 1-5` | session_announce.sh | T0 | `mike/bin/session_announce.sh` |
| cron | `1 6 * * 1-5` | session_announce.sh | T0 | `mike/bin/session_announce.sh` |
| cron | `50 7 * * 1-5` | session_announce.sh | T0 | `mike/bin/session_announce.sh` |
| cron | `45 5 * * 1-5` | ops_health_check.sh | T2 | `mike/bin/for_each_live_account.sh`, `mike/bin/ops_health_check.sh` |
| cron | `0 6 * * 1-5` | run_bot.sh | T0 | `mike/bin/run_bot.sh` |
| cron | `0 6 * * 1-5` | run_bot.sh | T0 | `mike/bin/run_bot.sh` |
| cron | `0 12 * * 1-5` | hit_details_daily.sh | T1 | `mike/bin/hit_details_daily.sh` |
| cron | `10 12 * * 1-5` | eod_trading_report.sh | T0 | `mike/bin/eod_trading_report.sh`, `mike/bin/for_each_live_account.sh` |
| cron | `30 0 * * 2-6` | paper_programs_daily_report.sh | T1 | `mike/bin/paper_programs_daily_report.sh` |
| cron | `15 17 * * 1-5` | dc_book_waterfall_paper.py | T1 | `dc_book_waterfall_paper.py` |
| cron | `15 1 * * 1-5` | vcb_fx_feed.py | T1 | `vcb_fx_feed.py` |
| cron | `0 2 * * 1` | hog_price_feed.py | T1 | `hog_price_feed.py` |
| cron | `0 23 * * 0-4` | newdeals_daily_report.py | T1 | `newdeals_daily_report.py` |
| cron | `52 1 * * 1-5` | paper_main_probe_plan.py | T1 | `mike/bin/paper_main_probe_plan.py` |
| cron | `10 2 * * 1,3,5` | bot_execute.py | T0 | `bot_execute.py` |
| cron | `46 3 * * 2,4` | bot_execute.py | T0 | `bot_execute.py` |
| cron | `32 4 * * 1-5` | pkill | T0 | (ngoài repo / không file) |
| cron | `5 6 * * 1-5` | bot_execute.py | T0 | `bot_execute.py` |
| cron | `40 2 * * 1,3,5` | paper_main_early_check.sh | T1 | `mike/bin/paper_main_early_check.sh` |
| cron | `16 4 * * 2,4` | paper_main_early_check.sh | T1 | `mike/bin/paper_main_early_check.sh` |
| cron | `35 6 * * 1-5` | paper_main_early_check.sh | T1 | `mike/bin/paper_main_early_check.sh` |
| cron | `30 1 * * 6` | refresh_fa_ratings_8l.sh | T1 | `mike/bin/refresh_fa_ratings_8l.sh` |
| cron | `15 2 * * 6` | refresh_fa_ratings.sh | T1 | `mike/bin/refresh_fa_ratings.sh` |
| cron | `30 10 * * *` | fa_ratings_earnings_window_daily.sh | T1 | `mike/bin/fa_ratings_earnings_window_daily.sh` |
| cron | `10 1 3 * *` | refresh_deposit_rate_vn.sh | T1 | `refresh_deposit_rate_vn.sh` |
| cron | `12 1 * * *` | dcf_refresh_gate.py | T1 | `dcf_refresh_gate.py` |
| cron | `5 13 * * 1-5` | paper_late_feeds.sh | T1 | `mike/bin/paper_late_feeds.sh` |
| cron | `0 15 1 * *` | bq_monthly_pin.sh | T1 | `mike/bin/bq_monthly_pin.sh` |
| cron | `0 15 * * *` | fleet_housekeeping.sh | T2 | `mike/bin/fleet_housekeeping.sh` |
| cron | `30 20 * * 5` | weekly_ops_audit.sh | T2 | `mike/bin/weekly_ops_audit.sh` |
| cron | `25 1 * * 1-5` | cron_health_check_daily.sh | T2 | `mike/bin/cron_health_check_daily.sh` |
| cron | `30 1 * * *` | check_report_cadence.sh | T0 | `mike/bin/check_report_cadence.sh` |
| cron | `40 0 * * 2-6` | paper_checkpoint_escalation.sh | T2 | `mike/bin/paper_checkpoint_escalation.sh` |
| cron | `5 9 * * 1-5` | custom30v_rebalance_watch.sh | T1 | `mike/bin/custom30v_rebalance_watch.sh` |
| cron | `30 21 * * *` | selfcheck_weekly_baseline_check.sh | T2 | `mike/bin/selfcheck_weekly_baseline_check.sh` |
| cron | `30 0 * * 1-5` | corp_action_daily.sh | T1 | `mike/bin/corp_action_daily.sh` |
| cron | `0 2 * * 6` | check_report_cadence.sh | T0 | `mike/bin/check_report_cadence.sh` |
| cron | `0 2 1 * *` | check_report_cadence.sh | T0 | `mike/bin/check_report_cadence.sh` |
| cron | `30 12 * * 1-5` | park_trim_daily.sh | T0 | `mike/bin/park_trim_daily.sh` |
| cron | `40 12 * * 1-5` | jit_unpark_daily.sh | T0 | `mike/bin/jit_unpark_daily.sh` |
| cron | `20 13 * * 1-5` | merge_park_daily.sh | T0 | `mike/bin/merge_park_daily.sh` |
| cron | `0 2 * * 0` | spend_report_weekly.sh | T2 | `mike/bin/spend_report_weekly.sh` |
| cron | `0 3 * * 0` | code_quality_weekly.sh | T2 | `mike/bin/code_quality_weekly.sh` |
| cron | `45 14 * * 1-5` | late_plan_catchup.sh | T0 | `mike/bin/late_plan_catchup.sh` |
| cron | `0 15 * * 1-5` | late_plan_catchup.sh | T0 | `mike/bin/late_plan_catchup.sh` |
| cron | `30 16 * * 1-5` | late_plan_catchup.sh | T0 | `mike/bin/late_plan_catchup.sh` |
| cron | `50 23 * * *` | snapshot_corp_action_daily.py | T1 | `mike/bin/snapshot_corp_action_daily.py`, `wc_env.sh` |
| cron | `15 8 * * 1-5` | capture_upcom_vwap_eod.sh | T1 | `mike/bin/capture_upcom_vwap_eod.sh` |
| cron | `20 17 * * 1-5` | c1_shadow_paper.py | T1 | `c1_shadow_paper.py` |
| cron | `25 12 * * 1-5` | corp_action_auto_confirm.py | T0 | `mike/bin/corp_action_auto_confirm.py` |
| cron | `20 8 * * 1-5` | discretionary_margin_check_exits_daily.sh | T0 | `mike/bin/discretionary_margin_check_exits_daily.sh` |
| cron | `0 20 6 * *` | vn_realestate_monthly_check.sh | T1 | `mike/bin/vn_realestate_monthly_check.sh` |
| cron | `*/15 12-14 * * 1-5` | nav_sync_retry.sh | T0 | `mike/bin/nav_sync_retry.sh` |
| cron | `50 12 * * 1-5` | nav_snapshot_daily.sh | T0 | `mike/bin/nav_snapshot_daily.sh` |
| cron | `35 1 * * *` | backup_freshness_check.sh | T2 | `mike/bin/backup_freshness_check.sh` |
| cron | `0 2 20 * *` | oni_index_feed.py | T1 | `oni_index_feed.py` |
| cron | `5 0 * * 1-5` | corp_action_feed_canary.py | T1 | `mike/bin/corp_action_feed_canary.py`, `wc_env.sh` |
| cron | `10 0 * * 1` | treasury_buyback_window_monitor.py | T1 | `mike/bin/treasury_buyback_window_monitor.py`, `wc_env.sh` |
| cron | `50 1 * * 1-5` | plan_approval_reminder.sh | T0 | `mike/bin/plan_approval_reminder.sh` |
| cron | `40 1 * * 1-5` | paper_corp_action.py | T1 | `mike/bin/paper_corp_action.py` |
| cron | `50 8 * * 1-5` | orb_drift_monitor.py | T1 | `mike/bin/orb_drift_monitor.py` |
| cron | `13 2 * * 1-5` | opening_window_l2_poll.py | T1 | `mike/bin/opening_window_l2_poll.py` |
| cron | `10 0 * * 2-6` | adjfactor_drift_daily.sh | T1 | `mike/bin/adjfactor_drift_daily.sh` |
| cron | `5 1 * * 1` | refresh_deposit_cctg_weekly.sh | T1 | `refresh_deposit_cctg_weekly.sh` |
| cron | `0 1 * * *` | daily_decision_topic.py | T2 | `mike/bin/daily_decision_topic.py` |
| cron | `37 12 * * 1-5` | discretionary_candidate_funnel.py | T1 | `mike/bin/discretionary_candidate_funnel.py` |
| cron | `30 1 * * 1-5` | intraday_price_watch.py | T1 | `mike/bin/intraday_price_watch.py` |
| cron | `* 2-7 * * 1-5` | intraday_price_watch.py | T1 | `mike/bin/intraday_price_watch.py` |
| cron | `30 9 * * 5` | selfcheck_red_owner_sweep.sh | T2 | `mike/bin/selfcheck_red_owner_sweep.sh` |
| cron | `52 11 * * 5` | selfcheck_red_owner_sweep.sh | T2 | `mike/bin/selfcheck_red_owner_sweep.sh` |
| cron | `5 15 * * 1-5` | nav_loss_brake_monitor.py | T0 | `mike/bin/nav_loss_brake_monitor.py` |
| cron | `20 17 * * 1-5` | nav_loss_brake_monitor.py | T0 | `mike/bin/nav_loss_brake_monitor.py` |
| cron | `35 17 * * 1-5` | fund_bench_cron.sh | T0 | `mike/bin/fund_bench_cron.sh`, `mike/bin/vnindex_total_return.py`, `wc_env.sh` |
| cron | `50 17 * * 1-5` | fund_bench_cron.sh | T0 | `mike/bin/fund_bench_cron.sh`, `mike/bin/nav_sleeve.py`, `wc_env.sh` |
| cron | `40 0 * * 6` | fund_bench_cron.sh | T0 | `mike/bin/fund_bench_cron.sh`, `mike/bin/hose_membership_refresh.py`, `wc_env.sh` |
| cron | `55 23 * * *` | fund_bench_cron.sh | T0 | `mike/bin/fund_bench_cron.sh`, `mike/bin/ledger_anchor_check.py`, `wc_env.sh` |
| cron | `30 0 * * 6` | fund_bench_cron.sh | T0 | `mike/bin/fund_bench_cron.sh`, `mike/bin/ledger_seal_weekly.py`, `wc_env.sh` |
| cron | `0 12 * * 0` | sunday_plan_round.sh | T0 | `mike/bin/sunday_plan_round.sh` |
| cron | `0 16 * * 0` | sunday_plan_round.sh | T0 | `mike/bin/sunday_plan_round.sh` |
| cron | `30 1 * * 1` | sunday_plan_round.sh | T0 | `mike/bin/sunday_plan_round.sh` |
| cron | `50 1 * * 1` | sunday_plan_round.sh | T0 | `mike/bin/sunday_plan_round.sh` |
| cron | `*/15 1-15 * * *` | gate_block_question.py | T0 | `mike/bin/gate_block_question.py` |
| cron | `15 11 * * *` | rating_8l_forward_tracker.py | T1 | `mike/bin/rating_8l_forward_tracker.py`, `wc_env.sh` |
| cron | `45 12 * * 1-5` | livermore_trigger_check.py | T1 | `mike/bin/livermore_trigger_check.py`, `wc_env.sh` |
| cron | `40 9,11 * * 1-5` | prefetch_dnse_statement.sh | T0 | `mike/bin/prefetch_dnse_statement.sh` |
| cron | `0 11 * * *` | arch_noise_gate.py | T2 | `mike/bin/arch_noise_gate.py` |
| cron | `30,45 1 * * 1-5` | egg_transfer_alert.py | T0 | `mike/bin/egg_transfer_alert.py`, `mike/bin/for_each_live_account.sh` |
| cron | `*/15 2-6 * * 1-5` | egg_transfer_alert.py | T0 | `mike/bin/egg_transfer_alert.py`, `mike/bin/for_each_live_account.sh` |
| cron | `0,15,30 7 * * 1-5` | egg_transfer_alert.py | T0 | `mike/bin/egg_transfer_alert.py`, `mike/bin/for_each_live_account.sh` |
| cron | `20 11 11-25 * *` | commodity_cycle_forward_tracker.py | T1 | `mike/bin/commodity_cycle_forward_tracker.py`, `wc_env.sh` |
| cron | `30 0 * * *` | commodity_freshness_cron.sh | T1 | `mike/bin/commodity_freshness_cron.sh` |
| cron | `20 14 10-31 1,4,7,10 *` | commodity_sue_decomp_forward_tracker.py | T1 | `mike/bin/commodity_sue_decomp_forward_tracker.py`, `wc_env.sh` |
| cron | `20 14 1-15 2,5,8,11 *` | commodity_sue_decomp_forward_tracker.py | T1 | `mike/bin/commodity_sue_decomp_forward_tracker.py`, `wc_env.sh` |
| cron | `30 13 * * 1-5` | nav_snapshot_daily.sh | T0 | `mike/bin/nav_snapshot_daily.sh` |
| cron | `30 14 * * 1-5` | nav_snapshot_daily.sh | T0 | `mike/bin/nav_snapshot_daily.sh` |
| cron | `50 0 * * *` | work_tree_build.py | T2 | `mike/bin/work_tree_build.py` |
| cron | `23 18 2-7 * *` | fund_bench_cron.sh | T0 | `dcf_rstar_refresh.py`, `mike/bin/fund_bench_cron.sh`, `wc_env.sh` |
| cron | `37 3 * * *` | fund_bench_cron.sh | T0 | `dcf_rstar_refresh.py`, `mike/bin/fund_bench_cron.sh`, `wc_env.sh` |
| cron | `10 2,8,14,20 * * *` | worktree_cleanup_daily.sh | T2 | `mike/bin/worktree_cleanup_daily.sh` |
| cron | `20 20 * * *` | disk_guard_daily.sh | T2 | `mike/bin/disk_guard_daily.sh` |
| cron | `30 14 * * 1-5` | ai_momentum_cron.sh | T1 | `mike/bin/ai_momentum_cron.sh` |
| cron | `0 16 * * 1-5` | ai_momentum_cron.sh | T1 | `mike/bin/ai_momentum_cron.sh` |
| cron | `30 2 * * 1-5` | orb_futures_run.sh | T0 | `mike/bin/orb_futures_run.sh` |
| cron | `32-58/2 2 * * 1-5` | orb_futures_run.sh | T0 | `mike/bin/orb_futures_run.sh` |
| cron | `*/2 3-6 * * 1-5` | orb_futures_run.sh | T0 | `mike/bin/orb_futures_run.sh` |
| cron | `0-50/2 7 * * 1-5` | orb_futures_run.sh | T0 | `mike/bin/orb_futures_run.sh` |
| cron | `30 0 * * *` | work_tree_verify_daily.sh | T2 | `mike/bin/work_tree_verify_daily.sh` |
| cron | `30 6 * * *` | work_tree_verify_daily.sh | T2 | `mike/bin/work_tree_verify_daily.sh` |
| cron | `0 14 28-31 3,6,9,12 *` | check_report_cadence.sh | T0 | `mike/bin/check_report_cadence.sh` |
| cron | `45 12 * * *` | newdeals_season.py | T1 | `newdeals_season.py`, `wc_env.sh` |
| cron | `40 0 * * 1-5` | fill_timing_monitor.py | T1 | `mike/bin/fill_timing_monitor.py` |
| cron | `20 16 * * *` | snapshot_macro_commodity_vintage.py | T1 | `mike/bin/snapshot_macro_commodity_vintage.py`, `wc_env.sh` |
| cron | `15 12 * * 1-5` | mbb_rights_tradeable_watch.py | T1 | `mike/bin/mbb_rights_tradeable_watch.py` |
| cron | `30 3 * * 0` | weekly_orphan_review.py | T2 | `mike/bin/weekly_orphan_review.py` |
| cron | `45 12 * * 1-5` | dd_zone_candidates_daily.sh | T1 | `mike/bin/dd_zone_candidates_daily.sh` |
| cron | `33 1 * * 1-5` | thesis_card_watch.py | T1 | `mike/bin/thesis_card_watch.py`, `wc_env.sh` |
| cron | `10 3 1 * *` | dd_forward_outcome.py | T1 | `mike/bin/dd_forward_outcome.py` |
| cron | `*/30 * * * *` | disk_guard_daily.sh | T2 | `mike/bin/disk_guard_daily.sh` |
| cron | `40 12 * * 1-5` | plan_gate_recovery.py | T0 | `mike/bin/plan_gate_recovery.py`, `wc_env.sh` |
| cron | `0,20,40 13 * * 1-5` | plan_gate_recovery.py | T0 | `mike/bin/plan_gate_recovery.py`, `wc_env.sh` |
| cron | `20,40 14 * * 1-5` | plan_gate_recovery.py | T0 | `mike/bin/plan_gate_recovery.py`, `wc_env.sh` |
| cron | `0,20,40 15 * * 1-5` | plan_gate_recovery.py | T0 | `mike/bin/plan_gate_recovery.py`, `wc_env.sh` |
| cron | `20 16 * * 1-5` | plan_gate_recovery.py | T0 | `mike/bin/plan_gate_recovery.py`, `wc_env.sh` |
| cron | `0,20,40 22-23 * * 0-4` | plan_gate_recovery.py | T0 | `mike/bin/plan_gate_recovery.py`, `wc_env.sh` |
| cron | `0 0 * * 1-5` | plan_gate_recovery.py | T0 | `mike/bin/plan_gate_recovery.py`, `wc_env.sh` |
| cron | `30,40 0 * * 1-5` | plan_gate_recovery.py | T0 | `mike/bin/plan_gate_recovery.py`, `wc_env.sh` |
| cron | `23 1 1-5 * *` | run_monthly_pit2.sh | T1 | `mike/agents/Taylor/research/dcf_lvens2_pit2_20261126/calc/run_monthly_pit2.sh` |
| cron | `0 2 20 12 *` | fund_bench_cron.sh | T0 | `mike/bin/fund_bench_cron.sh`, `mike/bin/hnx_transfer_reminder.py`, `wc_env.sh` |
| cron | `30,45 1 * * 1-5` | orb_futures_run.sh | T0 | `mike/bin/orb_futures_run.sh` |
| cron | `0,15 2 * * 1-5` | orb_futures_run.sh | T0 | `mike/bin/orb_futures_run.sh` |
| cron | `25 17 * * 1-5` | capit_v2_shadow_tracker.py | T1 | `capit_v2_shadow_tracker.py` |
| cron | `20 2 * * 0` | refresh_8l_lenses_weekly.sh | T1 | `mike/bin/refresh_8l_lenses_weekly.sh` |
| cron | `50 11 * * 1-5` | collect_order_history.py | T0 | `mike/bin/collect_order_history.py`, `mike/bin/for_each_live_account.sh` |
| cron | `30 1 15 12 *` | refresh.py | T1 | (ngoài repo / không file) |
| cron | `30 14 15 12 *` | refresh.py | T1 | (ngoài repo / không file) |
| cron | `20 18 * * 1-5` | run_daily.sh | T1 | `mike/bin/pillar2_live/run_daily.sh` |
| unit | `ccdb-mike.service` | unit:ccdb-mike.service | T2 | (ngoài repo / không file) |
| unit | `mike-work-tree-tunnel.service` | unit:mike-work-tree-tunnel.service | T2 | `mike/bin/work_tree_tunnel.sh` |
| unit | `mike-work-tree.service` | unit:mike-work-tree.service | T2 | `mike/bin/work_tree_server.py` |
| unit | `paseo.service` | unit:paseo.service | T2 | (ngoài repo / không file) |
| unit | `mike-jobs.slice` | unit:mike-jobs.slice | T2 | (ngoài repo / không file) |
| unit | `mike.slice` | unit:mike.slice | T2 | (ngoài repo / không file) |
| hook | `SessionStart` | session_start.sh | T2 | `mike/hooks/session_start.sh` |
| hook | `Stop` | stop.sh | T2 | `mike/hooks/stop.sh` |
| hook | `UserPromptSubmit` | user_prompt_submit.sh | T2 | `mike/hooks/user_prompt_submit.sh` |
| hook | `Stop` | session_limit_resume.py | T2 | `mike/bin/session_limit_resume.py` |
| hook | `StopFailure` | session_limit_resume.py | T2 | `mike/bin/session_limit_resume.py` |
| hook | `UserPromptSubmit` | session_limit_resume.py | T2 | `mike/bin/session_limit_resume.py` |
