"""Sinh module port VERBATIM từ nguồn nghiên cứu (đọc-only) theo closure AST."""
import ast, hashlib, sys
D="/home/trido/thanhdt/WorkingClaude/mike/agents/Taylor/research/pillar2_v2_itf_20261202/"
SPEC={
 "p1_itf_features":["NS","DAY_NS","DEFAULT_ARCHETYPE_CUTOFFS","RAW_ITF_COLS","to_ns","to_i64","pct_rank_series","cross_section_norm","_mean_present_cols","_split_ticker_slices","_fast_wfri_returns","_safe_corr","_sample_skew","_weekly_ols_metrics","_build_vni_weekly","compute_raw_itf_at_eval_dates","score_itf_cross_sections","classify_itf_archetype"],
 "p2_build_panel_v2":["WC","NS","DAY_NS","KD_Q","KD_Y","SEASON_MONTH","to_ns","to_i64","fmt_icb","quarter_end_ns","pick_n","rolling_ols_resid_std","build_msplit_lookup","m_split_between","roll_stats_p2","compute_3y_osh_dilution","compute_8q_cv","_build_oshares_live_cache_for_ticker","compute_ca_dilution_3y","compute_insider_features"],
 "p4_scorecards_v2":["V2_CONFIGS","CYCLICAL_EXPOSED_13","HYDRO_31","KCN_SET","POWER_TIER_BASE","pct_rank_series","cross_section_norm","_col_num","compute_engine_labels","compute_re_liq_gate_fail","classify_power_lifecycle","_mean_present_cols","_weighted_coverage_combine","_score_compounder_slice","_score_bank_slice","_score_realestate_slice","_score_power_slice","_score_sec_ins_slice","_score_cyclical_slice","score_all_routes"],
 "p6_export_shadow_v2":["compute_current_risk_and_px","compute_pending_raises"],
}
mod=sys.argv[1]; src=open(D+mod+".py").read(); lines=src.splitlines(); t=ast.parse(src)
want=set(SPEC[mod]); got=[]
for n in t.body:
    names=[]
    if isinstance(n,(ast.FunctionDef,ast.ClassDef)): names=[n.name]
    elif isinstance(n,ast.Assign): names=[x.id for x in n.targets if isinstance(x,ast.Name)]
    elif isinstance(n,ast.AnnAssign) and isinstance(n.target,ast.Name): names=[n.target.id]
    if want & set(names):
        s=(n.decorator_list[0].lineno if getattr(n,"decorator_list",None) else n.lineno)
        got.append((s,n.end_lineno,names))
missing=want-{x for g in got for x in g[2]}; assert not missing,missing
print(f"# ---- PORT VERBATIM từ {mod}.py sha256={hashlib.sha256(src.encode()).hexdigest()}")
print("# ---- khối nguồn (dòng): "+", ".join(f"{a}-{b}" for a,b,_ in got))
for a,b,names in got:
    print(f"\n# [src {mod}.py:{a}-{b}]")
    print("\n".join(lines[a-1:b]))
