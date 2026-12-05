---
kind: reference
title: Selfcheck registry — snapshot tự sinh, ĐỪNG sửa tay
generated_by: bin/run_selfchecks.sh
generated_at: 2026-12-04T22:22:25Z
---

# Selfcheck registry (auto-generated, ĐỪNG sửa tay — sửa `bin/run_selfchecks.sh`)

Chạy: `bash mike/bin/run_selfchecks.sh [--live]`. Lần gần nhất: 425 PASS / 34 FAIL / 43 SKIP (live).

| File | Tier | Status | Thời gian |
|---|---|---|---|
| `account_overrides_broker_resolution_selfcheck.py` | offline | PASS | 0s |
| `anomaly_clearance_selfcheck.py` | offline | PASS | 1s |
| `anomaly_gate_freshness_session_selfcheck.py` | offline | PASS | 1s |
| `anomaly_gate_prod_parity_selfcheck.py` | offline | PASS | 2s |
| `anomaly_gate_selfcheck.py` | offline | PASS | 6s |
| `approval_gate_selfcheck.py` | offline | PASS | 0s |
| `atc_cancel_overorder_selfcheck.py` | offline | PASS | 0s |
| `atc_postclose_selfcheck.py` | offline | PASS | 1s |
| `atc_upcom_ordertype_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `auto_exit_rules_selfcheck.py` | offline | PASS | 0s |
| `basket_oshares_step_exdate_selfcheck.py` | offline | PASS | 13s |
| `basket_price_basis_audit_selfcheck.py` | offline | PASS | 7s |
| `basket_price_basis_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `basket_return_leg_oshares_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `book_tagging_selfcheck.py` | offline | PASS | 1s |
| `brokers_cash_fields_selfcheck.py` | offline | PASS | 1s |
| `brokers_modify_order_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `brokers_nav_shadow_selfcheck.py` | offline | PASS | 0s |
| `brokers_ppse_error_selfcheck.py` | offline | PASS | 0s |
| `brokers_tradequantity_selfcheck.py` | offline | PASS | 0s |
| `bull_div_boost_q_selfcheck.py` | offline | PASS | 0s |
| `bull_div_boost_tz_selfcheck.py` | offline | PASS | 0s |
| `capit_lever_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `capit_participation_cap_selfcheck.py` | offline | PASS | 3s |
| `capit_select_v2_selfcheck.py` | offline | PASS | 21s |
| `capit_v2_shadow_tracker_selfcheck.py` | offline | PASS | 28s |
| `cash_only_loan_package_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `cctg6m_series_selfcheck.py` | offline | PASS | 0s |
| `cctg_deposit_asof_ict_selfcheck.py` | offline | PASS | 2s |
| `cctg_deposit_wiring_selfcheck.py` | offline | PASS | 4s |
| `cctg_overlay_selfcheck.py` | offline | PASS | 1s |
| `cctg_tier2_series_selfcheck.py` | offline | PASS | 13s |
| `churn_guard_selfcheck.py` | offline | PASS | 2s |
| `close_repair_selfcheck.py` | offline | PASS | 1s |
| `concurrent_lock_selfcheck.py` | offline | PASS | 0s |
| `cpi_vn_te_selfcheck.py` | offline | PASS | 0s |
| `cpi_vn_tier15_selfcheck.py` | offline | PASS | 80s |
| `cq_hard_boundary_20261004_selfcheck.py` | offline | PASS | 0s |
| `cq_hardcore_20261108_selfcheck.py` | offline | PASS | 1s |
| `custom30_publish_guard_selfcheck.py` | offline | PASS | 0s |
| `custom30_publish_weight_selfcheck.py` | offline | PASS | 0s |
| `custom30_yield_labels_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `custom_basket_forensic_failclosed_selfcheck.py` | offline | PASS | 1s |
| `daily_refresh_morning_selfcheck.sh` | offline | PASS | 0s |
| `daily_refresh_prune_gate_selfcheck.py` | offline | PASS | 1s |
| `dc_book_waterfall_selfcheck.py` | offline | PASS | 1s |
| `dcf_check_selfcheck.py` | offline | PASS | 0s |
| `dcf_rate_display_selfcheck.py` | offline | PASS | 1s |
| `dcf_rate_frame_selfcheck.py` | offline | PASS | 27s |
| `dcf_refresh_gate_selfcheck.py` | offline | PASS | 0s |
| `dcf_rstar_refresh_selfcheck.py` | offline | PASS | 1s |
| `dcf_season_selfcheck.py` | offline | PASS | 6s |
| `dcf_selector_selfcheck.py` | offline | PASS | 1s |
| `dd_bqclient_failcache_selfcheck.py` | offline | PASS | 5s |
| `dd_flag_order_gate_selfcheck.py` | offline | PASS | 0s |
| `deposit_fallback_direction_selfcheck.py` | offline | PASS | 184s |
| `discretionary_accumulation_selfcheck.py` | offline | PASS | 22s |
| `discretionary_participation_cap_selfcheck.py` | offline | PASS | 4s |
| `discretionary_rule_a_selfcheck.py` | offline | PASS | 0s |
| `discretionary_target_pct_selfcheck.py` | offline | PASS | 7s |
| `dna_report_killswitch_line_selfcheck.py` | offline | PASS | 0s |
| `dna_report_liquidity_line_selfcheck.py` | offline | PASS | 1s |
| `dna_report_macro_stress_line_selfcheck.py` | offline | PASS | 1s |
| `dot2_batch_selfcheck.py` | offline | PASS | 0s |
| `dsr_family_manifest_selfcheck.py` | offline | PASS | 27s |
| `dt5g_chain_freshness_selfcheck.py` | offline | PASS | 21s |
| `due_diligence_selfcheck.py` | offline | PASS | 85s |
| `dynamic_no_chase_ceiling_selfcheck.py` | offline | PASS | 2s |
| `edge_wlag_gate_selfcheck.py` | offline | PASS | 24s |
| `excluded_tickers_selfcheck.py` | offline | PASS | 0s |
| `exdate_price_frame_selfcheck.py` | offline | PASS | 0s |
| `expected_volume_pacing_selfcheck.py` | offline | PASS | 26s |
| `expvol_shadow_probe_selfcheck.py` | offline | PASS | 0s |
| `extreme_regime_selfcheck.py` | offline | PASS | 2s |
| `eyrisk_selector_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `failc_residual_selfcheck.py` | offline | PASS | 3s |
| `failc_sweep8_selfcheck.py` | offline | PASS | 0s |
| `failopen_failclosed_selfcheck.py` | offline | PASS | 1s |
| `failopen_telegram_refresh_selfcheck.py` | offline | PASS | 0s |
| `fetch_bdi_daily_selfcheck.py` | offline | PASS | 0s |
| `fill_lagging_selfcheck.py` | offline | PASS | 0s |
| `freshness_ops_selfcheck.py` | offline | PASS | 3s |
| `gdkhq_rollout_selfcheck.py` | offline | PASS | 0s |
| `ghost_order_selfcheck.py` | offline | PASS | 4s |
| `hard_no_chase_ceiling_selfcheck.py` | offline | PASS | 11s |
| `hnx_transfer_selfcheck.py` | offline | PASS | 0s |
| `hybrid_fill_timing_selfcheck.py` | offline | PASS | 8s |
| `idle_cash_age_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `idle_rate_proxy_selfcheck.py` | offline | PASS | 2s |
| `immutable_publish_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `lag_adv_basis_selfcheck.py` | offline | PASS | 1s |
| `lag_adv_cap_selfcheck.py` | offline | PASS | 0s |
| `lag_dd_zone_gate_selfcheck.py` | offline | PASS | 2s |
| `lag_forensic_filter_selfcheck.py` | offline | PASS | 1s |
| `lag_governance_order_gate_selfcheck.py` | offline | PASS | 0s |
| `lag_liq_signal_filter_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `lag_live_schedule_selfcheck.py` | offline | PASS | 24s |
| `lag_rating_filter_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `lag_rating_gate_snapshot_selfcheck.py` | offline | PASS | 56s |
| `lag_rating_order_gate_selfcheck.py` | offline | PASS | 1s |
| `lag_rating_stale_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `lagged_cache_adjusted_selfcheck.py` | offline | PASS | 9s |
| `loan_package_multi_account_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `loan_package_resolution_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `logto_silent_defaults_selfcheck.py` | offline | PASS | 0s |
| `macro_gate_health_tz_selfcheck.py` | offline | PASS | 1s |
| `macro_healthcheck_sbv_reconfirm_selfcheck.py` | offline | PASS | 5s |
| `macro_killswitch_a_selfcheck.py` | offline | PASS | 1s |
| `mike/agents/DollarBill/tools/compute_park_add_selfcheck.py` | offline | PASS | 0s |
| `mike/agents/Mafee/reconcile_parents_selfcheck.py` | offline | PASS | 0s |
| `mike/agents/Mike/proposals_20261129/portfolio_status_cq_selfcheck.py` | offline | FAIL(rc=1) | 0s |
| `mike/agents/Mike/proposals_20261130/orb_deal_new/orb_futures_selfcheck.py` | offline | FAIL(rc=1) | 0s |
| `mike/agents/Taylor/anomaly_escalate_selfcheck.py` | offline | PASS | 1s |
| `mike/agents/Taylor/capit_dd_gate_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `mike/agents/Taylor/chase_cap_selfcheck.py` | offline | PASS | 0s |
| `mike/agents/Taylor/insider_flags_selfcheck.py` | offline | PASS | 1s |
| `mike/agents/Taylor/macro_stress_ledger_selfcheck.py` | offline | PASS | 1s |
| `mike/agents/Taylor/research/ai_momentum_20261115/selfcheck_ai_momentum.py` | live | SKIP(--live để chạy) | - |
| `mike/agents/Taylor/research/bank_lens_2026q3_ab/mutation_selfcheck.py` | offline | PASS | 13s |
| `mike/agents/Taylor/research/bank_lens_2026q3_ab/selfcheck_apply_bank_lens_q3.py` | offline | FAIL(rc=1) | 0s |
| `mike/agents/Taylor/research/bank_lens_2026q3_ab/selfcheck_pull_vs_fromcache.py` | live | SKIP(--live để chạy) | - |
| `mike/agents/Taylor/research/capit_select_v2_20261127/run_selfcheck_3tz.sh` | offline | PASS | 20s |
| `mike/agents/Taylor/research/capit_select_v2_20261127/selfcheck_p0_p1.py` | offline | PASS | 3s |
| `mike/agents/Taylor/research/capit_select_v2_20261127/selfcheck_p2.py` | offline | PASS | 2s |
| `mike/agents/Taylor/research/dcf_earnings_forecast_20261125d/calc/i_selfcheck_j3.py` | offline | FAIL(rc=1) | 1s |
| `mike/agents/Taylor/research/dcf_earnings_forecast_20261125e/calc/d_selfcheck_j4.py` | offline | FAIL(rc=1) | 1s |
| `mike/agents/Taylor/research/dcf_earnings_forecast_20261125f/calc/l_selfcheck_j31.py` | offline | FAIL(rc=1) | 1s |
| `mike/agents/Taylor/research/dcf_level_rerun_20261102/selfcheck_live.py` | offline | PASS | 1s |
| `mike/agents/Taylor/research/dcf_lvens2_incremental_20261125/calc/selfcheck_pit.py` | offline | FAIL(rc=1) | 0s |
| `mike/agents/Taylor/research/dcf_lvens2_pit2_20261126/calc/selfcheck_paper_cell_pit2.sh` | offline | FAIL(rc=124) | 60s |
| `mike/agents/Taylor/research/dcf_lvens2_pit2_20261126/calc/selfcheck_pit2.py` | offline | FAIL(rc=1) | 1s |
| `mike/agents/Taylor/research/dcf_rate_proxy_20261102/selfcheck.py` | offline | PASS | 0s |
| `mike/agents/Taylor/research/dcf_rate_proxy_20261102/selfcheck_tz.sh` | offline | FAIL(rc=124) | 60s |
| `mike/agents/Taylor/research/dcf_vn_behavioral_20261125/calc/p3_selfcheck.py` | offline | FAIL(rc=1) | 1s |
| `mike/agents/Taylor/research/dcf_vn_redesign_20261124/calc/g_selfcheck.py` | offline | FAIL(rc=1) | 0s |
| `mike/agents/Taylor/research/dcf_vn_redesign_20261124b/calc/g_selfcheck2.py` | offline | FAIL(rc=1) | 2s |
| `mike/agents/Taylor/research/dcf_vn_redesign_20261125c/calc/g_selfcheck2.py` | offline | FAIL(rc=1) | 2s |
| `mike/agents/Taylor/research/dcf_vn_redesign_20261125c/calc/g_selfcheck3.py` | offline | FAIL(rc=1) | 2s |
| `mike/agents/Taylor/research/dcf_vn_redesign_20261125c/calc_v2/g_selfcheck2.py` | offline | FAIL(rc=1) | 2s |
| `mike/agents/Taylor/research/dcf_vn_v4_dsrim_20261126/calc/p4_selfcheck_v4.py` | offline | PASS | 4s |
| `mike/agents/Taylor/research/dd_HHS_PAT_followup_20261125/selfcheck/run_selfcheck.sh` | offline | FAIL(rc=1) | 0s |
| `mike/agents/Taylor/research/dd_PAT_rebuttal_20261117/C/calc_r3/selfcheck_r3.py` | offline | FAIL(rc=1) | 0s |
| `mike/agents/Taylor/research/dd_PAT_rebuttal_20261117/C/r4/calc_r4/selfcheck_r3.py` | offline | FAIL(rc=1) | 0s |
| `mike/agents/Taylor/research/dd_PAT_rebuttal_20261117/C/r4/calc_r4/selfcheck_r4.py` | offline | FAIL(rc=1) | 1s |
| `mike/agents/Taylor/research/dd_PAT_rebuttal_20261117/C/r5/calc_r5/selfcheck_r5.py` | offline | FAIL(rc=1) | 0s |
| `mike/agents/Taylor/research/dd_fwd_prelock_20261111/calc/selfcheck_forward.sh` | offline | PASS | 2s |
| `mike/agents/Taylor/research/dd_redo_20261105/_common_g2/selfcheck_g2.sh` | offline | FAIL(rc=1) | 0s |
| `mike/agents/Taylor/research/dd_redo_20261105/_common_g2r2/selfcheck_r2.sh` | offline | FAIL(rc=1) | 0s |
| `mike/agents/Taylor/research/dividend_yield_floor_20260818/selfcheck.py` | offline | PASS | 5s |
| `mike/agents/Taylor/research/dri_tech_behavior_20261127/selfcheck_p0_p1.py` | offline | PASS | 1s |
| `mike/agents/Taylor/research/dri_tech_behavior_20261127/selfcheck_p2.py` | offline | PASS | 1s |
| `mike/agents/Taylor/research/lead_signal_runup_20261118/selfcheck.py` | offline | PASS | 19s |
| `mike/agents/Taylor/research/livermore_divergence_20261114/selfcheck.py` | offline | FAIL(rc=1) | 0s |
| `mike/agents/Taylor/research/oshares_live_r10_20261031/run_dcf_selfchecks.sh` | offline | FAIL(rc=124) | 60s |
| `mike/agents/Taylor/research/pillar2_potential_20261202/p6_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `mike/agents/Taylor/research/pillar2_rating_eval_20261203/r4_selfcheck_rating.py` | offline | PASS | 15s |
| `mike/agents/Taylor/research/pillar2_v21_shadow_20261203/selfcheck_v21.py` | offline | FAIL(rc=124) | 60s |
| `mike/agents/Taylor/research/pillar2_v2_itf_20261202/p7_selfcheck_v2.py` | live | SKIP(--live để chạy) | - |
| `mike/agents/Taylor/research/prereg5_hog_dbc_20261119/prereg5_hog_ledger_selfcheck.py` | offline | PASS | 2s |
| `mike/agents/Taylor/research/rating_8l_forward_correction_20261128/patch/rating_8l_forward_tracker_selfcheck.py` | offline | FAIL(rc=1) | 0s |
| `mike/agents/Taylor/seccap_dyn_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `mike/agents/Taylor/universe_freshness_selfcheck.py` | offline | PASS | 1s |
| `mike/agents/Wags/research/measured_by_20261013/run_related_selfchecks.sh` | offline | PASS | 0s |
| `mike/agents/Winston/freshness_warn_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/adjfactor_drift_detect_selfcheck.py` | offline | PASS | 32s |
| `mike/bin/ai_momentum_cron_selfcheck.sh` | offline | PASS | 155s |
| `mike/bin/annualization_basis_selfcheck.py` | offline | FAIL(rc=1) | 34s |
| `mike/bin/append_event_selfcheck.py` | offline | PASS | 12s |
| `mike/bin/approve_plan_with_jit_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/arch_noise_gate_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/asof_label_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/auto_exit_disc_selfcheck.py` | offline | PASS | 3s |
| `mike/bin/auto_exit_inject_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/backup_freshness_check_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/backup_push_selfcheck.sh` | offline | PASS | 1s |
| `mike/bin/bctc_q3_chain_wiring_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/book_clearing_g3_selfcheck.py` | offline | PASS | 218s |
| `mike/bin/bq_freshness_check_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `mike/bin/bq_freshness_morning_selfcheck.sh` | offline | PASS | 1s |
| `mike/bin/bq_price_freeze_gate_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/broker_fill_confirm_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/build_universe_pit_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/bus_question_closure_selfcheck.py` | offline | PASS | 2s |
| `mike/bin/bus_question_housekeeping_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/cash_identity_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `mike/bin/check_report_cadence_quarterly_selfcheck.py` | offline | PASS | 49s |
| `mike/bin/check_report_cadence_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/circuit_expiry_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/claim_reply_selfcheck.sh` | offline | PASS | 0s |
| `mike/bin/classifier_denial_count_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/clear_books_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/cli_provider_selfcheck.sh` | offline | PASS | 70s |
| `mike/bin/close_plan_approval_questions_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/code_quality_autodispatch_selfcheck.sh` | live | SKIP(--live để chạy) | - |
| `mike/bin/code_quality_gate_selfcheck.sh` | offline | PASS | 1s |
| `mike/bin/code_quality_weekly_scope_selfcheck.sh` | offline | PASS | 2s |
| `mike/bin/collect_order_history_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/commit_collision_gate_selfcheck.py` | offline | PASS | 5s |
| `mike/bin/commodity_cycle_forward_tracker_selfcheck.py` | offline | PASS | 20s |
| `mike/bin/commodity_freshness_monitor_selfcheck.py` | offline | PASS | 2s |
| `mike/bin/commodity_nowcast_block_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/commodity_sue_decomp_forward_tracker_selfcheck.py` | offline | PASS | 4s |
| `mike/bin/compute_active_nav_broker_fills_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/compute_active_nav_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/compute_jit_unpark_selfcheck.py` | offline | PASS | 2s |
| `mike/bin/compute_park_trim_selfcheck.py` | offline | PASS | 12s |
| `mike/bin/consolidate_git_scope_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/corp_action_auto_confirm_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/corp_action_broker_detect_selfcheck.py` | offline | PASS | 3s |
| `mike/bin/corp_action_daily_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/corp_action_feed_canary_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/corp_action_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/corp_actions_skip_unsupported_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/corp_actions_verify_cashleg_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/cq_20261129_wags_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/cron_health_check_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/cursor_advance_selfcheck.py` | offline | PASS | 2s |
| `mike/bin/custom30v_rebalance_watch_selfcheck.sh` | offline | PASS | 0s |
| `mike/bin/daily_dashboard_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/daily_decision_plan_status_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/daily_decision_topic_wt_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/daily_nav_snapshot_broker_fills_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/daily_nav_snapshot_corpaction_error_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/daily_nav_snapshot_from_raw_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/daily_retro_failcause_selfcheck.sh` | offline | PASS | 0s |
| `mike/bin/daily_retro_measured_by_selfcheck.sh` | offline | PASS | 12s |
| `mike/bin/dd_accounting_reconcile_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/dd_assumptions_lint_selfcheck.py` | offline | PASS | 2s |
| `mike/bin/dd_blind_lint_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/dd_blind_valuer_run_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/dd_dcf_audit_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/dd_email_lint_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/dd_forward_outcome_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `mike/bin/dd_history_label_selfcheck.py` | offline | PASS | 5s |
| `mike/bin/dd_ledger_append_center_adj_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/dd_ledger_append_confirmed_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/dd_lock_round_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/dd_price_zone_watch_selfcheck.py` | offline | PASS | 4s |
| `mike/bin/dd_price_zones_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/dd_reconfirm_plan_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/dd_skeptic_run_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/dd_zone_candidates_block_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/dd_zone_candidates_daily_selfcheck.sh` | offline | PASS | 1s |
| `mike/bin/dd_zone_candidates_funnel_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/decision_actions_selfcheck.py` | offline | PASS | 2s |
| `mike/bin/decision_inbox_cog_selfcheck.py` | offline | PASS | 5s |
| `mike/bin/decision_inbox_r2_selfcheck.py` | offline | PASS | 2s |
| `mike/bin/decision_inbox_selfcheck.py` | offline | PASS | 3s |
| `mike/bin/diagnosis_evidence_gate_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/discretionary_accumulation_inject_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/discretionary_candidate_funnel_selfcheck.py` | offline | PASS | 4s |
| `mike/bin/discretionary_dd_pick_selfcheck.py` | offline | PASS | 5s |
| `mike/bin/discretionary_margin_gate_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/dispatch_bg_export_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/dispatch_discord_topic_selfcheck.sh` | offline | PASS | 47s |
| `mike/bin/dispatch_loop_hint_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/dispatch_question_hint_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/dispatch_round_cap_selfcheck.py` | offline | PASS | 11s |
| `mike/bin/dispatch_tiny_prompt_selfcheck.sh` | offline | PASS | 3s |
| `mike/bin/dispatch_token_telemetry_selfcheck.py` | offline | PASS | 75s |
| `mike/bin/dispatch_wakeup_gate_selfcheck.sh` | offline | PASS | 0s |
| `mike/bin/dispatch_wakeup_hint_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/dispatch_wc_root_anchor_selfcheck.sh` | offline | PASS | 0s |
| `mike/bin/dividend_adjusted_return_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/dri_buy_gate_watch_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/dt5g_publish_runs_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `mike/bin/dt5g_publisher_gate_selfcheck.sh` | offline | PASS | 1s |
| `mike/bin/dt5g_writer_watch_selfcheck.sh` | offline | PASS | 15s |
| `mike/bin/due_diligence_corp_flags_selfcheck.py` | offline | PASS | 81s |
| `mike/bin/egg_transfer_alert_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/ensure_followup_wakeup_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/eod_delivery_wiring_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/eod_report_v2_failopen_selfcheck.sh` | offline | PASS | 1s |
| `mike/bin/eod_trading_report_account_filter_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `mike/bin/exdate_frame_cashleg_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/exdate_frame_selfcheck.py` | offline | PASS | 8s |
| `mike/bin/expected_session_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/exrights_price_basis_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/fa_ratings_8l_future_rows_selfcheck.sh` | offline | PASS | 0s |
| `mike/bin/fa_ratings_conditional_rerate_selfcheck.sh` | offline | PASS | 0s |
| `mike/bin/fa_ratings_earnings_window_gate_selfcheck.sh` | offline | PASS | 3s |
| `mike/bin/fa_ratings_ticker_gate_selfcheck.sh` | offline | PASS | 141s |
| `mike/bin/failopen_batch1_selfcheck.py` | offline | PASS | 3s |
| `mike/bin/fill_timing_monitor_selfcheck.py` | offline | PASS | 8s |
| `mike/bin/filter_lag_entry_window_selfcheck.py` | offline | PASS | 19s |
| `mike/bin/fleet_backup_guard_selfcheck.sh` | offline | PASS | 1s |
| `mike/bin/forensic_flag_review_selfcheck.py` | offline | PASS | 7s |
| `mike/bin/fund_bench_cron_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/fund_restatement_selfcheck.py` | offline | PASS | 6s |
| `mike/bin/fz_signal_ledger_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/gate_block_question_selfcheck.py` | offline | PASS | 37s |
| `mike/bin/github_pat_expiry_check_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/hose_membership_refresh_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/incidents_index_sync_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/intraday_oos_monthly_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/intraday_price_watch_selfcheck.py` | offline | PASS | 45s |
| `mike/bin/job_cancel_guard_selfcheck.py` | offline | PASS | 45s |
| `mike/bin/job_handoff_digest_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/kb_hot_size_gate_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/kb_nightly_backup_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/kb_nightly_ctxbloat_split_selfcheck.py` | offline | PASS | 2s |
| `mike/bin/kb_nightly_phase1_atomic_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/lag_dd_gate_selfcheck.py` | offline | FAIL(rc=124) | 60s |
| `mike/bin/lag_plan_calendar_check_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/lag_plan_consistency_check_selfcheck.py` | offline | PASS | 8s |
| `mike/bin/lag_require_confirmed_prompt_selfcheck.sh` | offline | PASS | 0s |
| `mike/bin/lag_rights_exit_hold_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/ledger_anchor_check_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/ledger_seal_weekly_selfcheck.py` | offline | PASS | 5s |
| `mike/bin/livermore_report_block_selfcheck.py` | offline | PASS | 27s |
| `mike/bin/livermore_selfcheck.py` | offline | PASS | 436s |
| `mike/bin/macro_indicator_freshness_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/manual_actions_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `mike/bin/measured_by_warn_report_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/memcap_selfcheck.sh` | offline | PASS | 1s |
| `mike/bin/merge_park_orders_selfcheck.py` | offline | PASS | 87s |
| `mike/bin/mike_json_archive_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/mike_json_has_event_prefix_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/nav_corpaction_gate_e2e_selfcheck.py` | offline | PASS | 11s |
| `mike/bin/nav_cum_dividend_selfcheck.py` | offline | PASS | 13s |
| `mike/bin/nav_derivative_margin_selfcheck.py` | offline | PASS | 31s |
| `mike/bin/nav_exdate_forecast_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/nav_flow_term_selfcheck.py` | offline | PASS | 15s |
| `mike/bin/nav_jump_flow_gate_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/nav_ledger_vault_selfcheck.py` | offline | PASS | 7s |
| `mike/bin/nav_loss_brake_monitor_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `mike/bin/nav_period_benchmark_selfcheck.py` | offline | PASS | 5s |
| `mike/bin/nav_scripts_2account_selfcheck.py` | offline | PASS | 47s |
| `mike/bin/nav_scripts_sandbox_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/nav_sleeve_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/nav_snapshot_daily_selfcheck.sh` | offline | PASS | 15s |
| `mike/bin/nav_sync_retry_rc_selfcheck.sh` | offline | PASS | 0s |
| `mike/bin/nav_unit_ledger_selfcheck.py` | offline | PASS | 10s |
| `mike/bin/new_topic_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/notify_discord_selfcheck.py` | offline | PASS | 3s |
| `mike/bin/notify_thread_argswap_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/now_injection_selfcheck.sh` | offline | FAIL(rc=1) | 1s |
| `mike/bin/oddlot_full_exit_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/okf_lint_gate_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/opening_window_l2_poll_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/ops_health_check_autofix_dryrun_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/ops_health_check_lossbrake_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/ops_health_check_rejected_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/ops_health_check_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/orb_drift_monitor_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/orb_pt_appendonly_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `mike/bin/order_book_shadow_probe_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/orphan_lot_blocked_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/paper_checkpoint_escalation_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/paper_corp_action_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/paper_report_render_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/park_chain_alert_selfcheck.sh` | offline | PASS | 0s |
| `mike/bin/park_holdings_manual_lot_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `mike/bin/park_holdings_statement_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/park_holdings_transfer_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/park_rail_consistency_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/period_table_32_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/pillar2_live/selfcheck_parity.py` | offline | FAIL(rc=2) | 1s |
| `mike/bin/plan_funding_gate_fee_sync_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/plan_gate_holiday_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/plan_gate_recovery_selfcheck.py` | offline | PASS | 5s |
| `mike/bin/plan_position_drift_check_selfcheck.py` | offline | PASS | 5s |
| `mike/bin/pnj_q3_review_watch_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/portfolio_status_selfcheck.py` | offline | PASS | 10s |
| `mike/bin/preempt_wakeup_selfcheck.sh` | offline | PASS | 0s |
| `mike/bin/prefetch_dnse_statement_selfcheck.sh` | offline | PASS | 1s |
| `mike/bin/preflight_order_invariants_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/production_manifest_selfcheck.sh` | offline | FAIL(rc=1) | 52s |
| `mike/bin/projects_index_sync_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/prune_depth_gate_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/question_commit_hint_selfcheck.py` | offline | PASS | 15s |
| `mike/bin/rating_8l_forward_tracker_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/reconcile_equity_egg_selfcheck.py` | offline | PASS | 33s |
| `mike/bin/reconcile_equity_realized_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/repo_hygiene_gate_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/report_delivery_gate_selfcheck.py` | offline | PASS | 7s |
| `mike/bin/report_delivery_ledger_selfcheck.py` | offline | PASS | 5s |
| `mike/bin/report_gate_quarterly_selfcheck.py` | offline | PASS | 146s |
| `mike/bin/report_return_gate_selfcheck.py` | offline | PASS | 5s |
| `mike/bin/report_v2_selfcheck.py` | offline | PASS | 1573s |
| `mike/bin/retro_escalate_selfcheck.py` | offline | PASS | 2s |
| `mike/bin/retro_precollect_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/retro_relay_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/rights_issue_alert_selfcheck.py` | offline | PASS | 6s |
| `mike/bin/rights_subscription_qty_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/rights_subscription_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/rights_terp_price_gate_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/rnd_preflight_power_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/runonce_label_selfcheck.sh` | offline | PASS | 0s |
| `mike/bin/savings_hurdle_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/second_opinion_selfcheck.sh` | offline | PASS | 6s |
| `mike/bin/sector_valuation_lens_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/selfcheck_baseline_diff_selfcheck.py` | offline | PASS | 3s |
| `mike/bin/selfcheck_macro_snapshot_asof.py` | offline | FAIL(rc=124) | 60s |
| `mike/bin/selfcheck_red_owner_sweep.sh` | offline | PASS | 3s |
| `mike/bin/send_plan_report_aei_notes_selfcheck.py` | offline | PASS | 8s |
| `mike/bin/send_plan_report_capit_v2_selfcheck.py` | offline | PASS | 3s |
| `mike/bin/send_plan_report_ddzone_wire_selfcheck.py` | offline | PASS | 6s |
| `mike/bin/send_plan_report_nowcast_wire_selfcheck.py` | offline | PASS | 21s |
| `mike/bin/send_plan_report_orb_wire_selfcheck.py` | offline | PASS | 6s |
| `mike/bin/send_plan_report_orders_hash_selfcheck.sh` | offline | PASS | 2s |
| `mike/bin/send_plan_report_park_jit_selfcheck.py` | offline | PASS | 29s |
| `mike/bin/send_plan_report_state_gate_selfcheck.py` | offline | PASS | 2s |
| `mike/bin/session_limit_resume_selfcheck.py` | offline | PASS | 2s |
| `mike/bin/shadow_v22_view_selfcheck.py` | offline | PASS | 4s |
| `mike/bin/signal_holds_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/snapshot_corp_action_selfcheck.py` | offline | PASS | 5s |
| `mike/bin/snapshot_macro_commodity_vintage_selfcheck.py` | offline | PASS | 71s |
| `mike/bin/staleness_watch_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/stop_circuit_breaker_selfcheck.sh` | offline | PASS | 3s |
| `mike/bin/stop_wakeup_gate_selfcheck.py` | offline | PASS | 4s |
| `mike/bin/strategy_fit_dashboard_selfcheck.py` | offline | PASS | 2s |
| `mike/bin/strategy_fit_email_attach_selfcheck.py` | offline | PASS | 5s |
| `mike/bin/summary_parse_position_selfcheck.sh` | offline | PASS | 0s |
| `mike/bin/sunday_plan_round_selfcheck.sh` | offline | PASS | 694s |
| `mike/bin/surface_question_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/thesis_card_watch_selfcheck.py` | offline | PASS | 2s |
| `mike/bin/thesis_cards_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/thesis_cards_sync_ddref_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/ticker_integrity_precheck_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/treasury_buyback_window_monitor_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/tz_anchor_gate_selfcheck.py` | offline | PASS | 8s |
| `mike/bin/universe_gap_fill_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/universe_pit_quality_selfcheck.py` | offline | PASS | 9s |
| `mike/bin/vendor_mismatch_alert_selfcheck.sh` | offline | PASS | 12s |
| `mike/bin/verify_account_snapshot_bq_price_date_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/verify_account_snapshot_broker_positions_marketprice_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/verify_account_snapshot_broker_qty_reconcile_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/verify_account_snapshot_corp_action_selfcheck.py` | offline | PASS | 2s |
| `mike/bin/verify_account_snapshot_lot_reset_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/verify_finding_bg_job_selfcheck.sh` | offline | PASS | 1s |
| `mike/bin/vnindex_total_return_selfcheck.py` | offline | PASS | 5s |
| `mike/bin/wags_arch_review_round2_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/wags_autofix_postq_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/wags_bus_question_pending_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/wags_bus_verdict_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/wags_dispatch_dead_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/wags_since_filter_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/wags_verdict_parse_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/wait_for_artifact_selfcheck.py` | offline | PASS | 8s |
| `mike/bin/wake_debounce_selfcheck.sh` | offline | PASS | 0s |
| `mike/bin/wake_thread_selfcheck.py` | offline | PASS | 1s |
| `mike/bin/wakeup_audit_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/wakeup_profile_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/watcher_slow_threshold_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/weekly_orphan_review_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/work_ledger_selfcheck.py` | offline | PASS | 2s |
| `mike/bin/work_tree_server_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `mike/bin/worktree_stale_check_selfcheck.py` | offline | PASS | 0s |
| `mike/bin/write_scope_conflict_selfcheck.py` | offline | PASS | 2s |
| `mike/bin/wt_create_selfcheck.sh` | offline | PASS | 0s |
| `money_path_freshness_selfcheck.py` | offline | PASS | 1s |
| `navbasis_loud_selfcheck.py` | offline | PASS | 1s |
| `net_offsetting_orders_selfcheck.py` | offline | PASS | 0s |
| `netting_recon_selfcheck.py` | offline | PASS | 0s |
| `newdeals_season_selfcheck.py` | offline | PASS | 1s |
| `orb_futures_selfcheck.py` | offline | PASS | 0s |
| `order_book_shadow_selfcheck.py` | offline | PASS | 0s |
| `oshares_dcf_selfcheck.py` | offline | PASS | 546s |
| `oshares_selfcheck_fixture.py` | offline | PASS | 0s |
| `oshares_wire_selfcheck.py` | offline | PASS | 19s |
| `pacing_horizon_note_selfcheck.py` | offline | PASS | 0s |
| `paper_main_window_selfcheck.py` | offline | PASS | 3s |
| `paper_probe_netting_selfcheck.py` | offline | PASS | 0s |
| `phs_flash_api_selfcheck.py` | offline | FAIL(rc=1) | 0s |
| `plan_cash_commitment_selfcheck.py` | offline | PASS | 0s |
| `plan_check_field_schema_selfcheck.py` | offline | PASS | 1s |
| `plan_funding_gate_selfcheck.py` | offline | PASS | 12s |
| `planpy_failopen_selfcheck.py` | offline | PASS | 0s |
| `probe_linger_selfcheck.py` | offline | PASS | 7s |
| `quote_l2_logging_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `rating8l_eff_guard_selfcheck.py` | offline | PASS | 1s |
| `rating8l_icb_pit_selfcheck.py` | offline | PASS | 1s |
| `rating_8l_bank_nodata_selfcheck.py` | offline | PASS | 0s |
| `rating_8l_history_bank_aq_selfcheck.py` | offline | PASS | 50s |
| `rating_8l_history_bank_nodata_gate_selfcheck.py` | offline | PASS | 1s |
| `rating_8l_phase0_selfcheck.py` | offline | PASS | 1s |
| `rating_pit_filter_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `refresh_deposit_cctg_weekly_selfcheck.py` | offline | PASS | 0s |
| `refresh_earnings_surprise_pkl_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `refresh_skip_participation_selfcheck.py` | offline | PASS | 7s |
| `restate_guard_selfcheck.sh` | live | SKIP(--live để chạy) | - |
| `route_selector_selfcheck.py` | offline | PASS | 4s |
| `rubber_weekly_selfcheck.py` | offline | PASS | 1s |
| `rule_a_ceiling_selfcheck.py` | offline | PASS | 0s |
| `rule_a_ref_guard_selfcheck.py` | offline | PASS | 1s |
| `sbv_policy_verify_selfcheck.py` | offline | PASS | 17s |
| `screen_sort_direction_selfcheck.py` | offline | PASS | 2s |
| `sell_adv_cap_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `sell_loan_package_selfcheck.py` | offline | PASS | 1s |
| `sell_split_by_loan_package_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `sync_cache_lock_selfcheck.py` | offline | PASS | 5s |
| `t2_settlement_selfcheck.py` | offline | PASS | 1s |
| `te_macro_crosscheck_selfcheck.py` | offline | PASS | 0s |
| `te_weekly_bash_selfcheck.py` | offline | PASS | 0s |
| `tick_retry_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `tz_asof_ict_dd_dcf_selfcheck.py` | offline | PASS | 3s |
| `universe_pit_p2_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `universe_pit_p3_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `universe_pit_p4_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `v4final_selector_selfcheck.py` | live | SKIP(--live để chạy) | - |
| `value_radar_norm5_selfcheck.py` | offline | PASS | 5s |
