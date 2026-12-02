#!/usr/bin/env python3
"""dd_dcf_audit — kiểm toán tự động mô hình DCF theo chuẩn Taylor-Mason (cổng M1–M7).

Chạy ở Bước 5 trước khi gọi fundamental-skeptic (bắt lỗi trước khi ra số):
  python3 bin/dd_dcf_audit.py --model model_v5.py --assumptions assumptions_v2.json --output model_v5_out.json [--strict] [--json]
  python3 bin/dd_dcf_audit.py --scan-legacy --model legacy_model.py [--output out.json] [--json]

Cổng M1–M7:
  M1  Single-source JSON + cấm monkey-patch / import chéo mô hình cũ + mù giá thị trường (L9)
  M2  Khớp hiệu chỉnh YTD/Q gần nhất (sai số doanh thu ≤1,5% và GPM ≤1,0pp)
  M3  Độ co giãn giá vốn & đòn bẩy hoạt động (ΔQ ±10%, ΔP ±10%, tách dòng nếu mix dịch chuyển >10pp)
  M4  Bảng đối chiếu doanh thu 5 cột & chặn UNOBSERVED_PLUG (buộc Tornado 2 chiều)
  M5  Cầu P&L → FCFF tường minh ≥3 năm + nhất quán hợp nhất/mẹ + không trừ NCI cho tài sản 100%
  M6  Vệ sinh thống kê (cấm hồi quy <8 quý) & cấm lưới nhiễu MULTS (>24 kết cục)
  M7  Kinh tế học ngụ ý (GPM trong biên lịch sử 5Y, Implied ROIC, TV/EV, lịch từng tài sản hữu hạn)

rc: 0 = sạch (hoặc không --strict) · 1 = có vi phạm với --strict · 2 = lỗi tham số/JSON/file.
"""
import argparse
import ast
import hashlib
import json
import math
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DD_DCF_AUDIT_ENFORCE_FROM = "2026-12-03"  # user duyệt khoá cứng 02/12/2026 23:08 ICT (từ 03/12/2026 vi phạm M1-M7 tự chặn rc=1)
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
SAFE_STD_MODS = {
    "argparse", "collections", "contextlib", "csv", "dataclasses", "datetime",
    "functools", "hashlib", "itertools", "json", "math", "numpy", "np",
    "os", "pandas", "pd", "pathlib", "re", "scipy", "sys", "typing",
}
MARKET_KEY_RE = re.compile(
    r"^(adv\d*(_.*)?|.*_adv\d*(_.*)?|pe(_.*)?|pb(_.*)?|ps|pcf|.*_pe|.*_pb|price|price_(ref|close|market|open|high|low).*|"
    r"(market|close|stock|share|ref)_price|market_?cap|mcap|close|close_price|volume|volume_.*|khoi_luong.*|"
    r"trading_value.*|gia_thi_truong|thi_gia)$",
    re.I,
)
_UNIT = r"(tỷ|ty|triệu|tr\b|nghìn|cp\b|đ/cp|đồng|vnd)"
MARKET_TEXT_RE = re.compile(
    r"(\bADV\b\s*[=:]\s*\d|\bADV\b[^.;\n]{0,40}?\d[\d.,]*\s*" + _UNIT
    + r"|\bP/?E\s*[=:(]?\s*\d|\bP/?B\s*[=:(]?\s*\d|giá thị trường\s*[=:]?\s*\d|thị giá\s*[=:]?\s*\d)",
    re.I,
)
LEGACY_MOD_RE = re.compile(r"(^|_)(model_r\d|base_r\d|pvp_r\d|mvc_redo|fpt_r3_core|common_r\d)", re.I)


def _is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(float(x))


def _md5_file(path):
    with open(path, "rb") as f:
        return hashlib.md5(f.read()).hexdigest()


def _walk(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            p = f"{path}/{k}"
            yield p, k, v
            yield from _walk(v, p)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from _walk(v, f"{path}[{i}]")


def _attr_root(node):
    cur = node
    parts = []
    while isinstance(cur, ast.Attribute):
        parts.append(cur.attr)
        cur = cur.value
    if isinstance(cur, ast.Name):
        parts.append(cur.id)
        return cur.id, ".".join(reversed(parts))
    return None, None


def inspect_model_ast(model_src, assumptions_path=None):
    """Inspect model.py AST for monkey-patching, legacy imports, globals() writes, and JSON reading."""
    v = []
    w = []
    info = {
        "imported_modules": [],
        "monkey_patches": [],
        "globals_mutations": [],
        "legacy_imports": [],
        "reads_json": False,
        "reads_assumptions_name": False,
        "has_mults_5_tuple": False,
    }
    try:
        tree = ast.parse(model_src)
    except SyntaxError as e:
        return [f"M1: lỗi cú pháp trong model.py dòng {e.lineno}: {e.msg}"], [], info

    imported_roots = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for al in node.names:
                root = (al.asname or al.name.split(".")[0])
                info["imported_modules"].append(al.name)
                if root not in SAFE_STD_MODS:
                    imported_roots.add(root)
                if LEGACY_MOD_RE.search(al.name):
                    info["legacy_imports"].append(al.name)
        elif isinstance(node, ast.ImportFrom):
            mod = node.module or ""
            info["imported_modules"].append(mod)
            if LEGACY_MOD_RE.search(mod):
                info["legacy_imports"].append(mod)
            for al in node.names:
                name = al.asname or al.name
                if mod.split(".")[0] not in SAFE_STD_MODS:
                    imported_roots.add(name)
        elif isinstance(node, ast.Call):
            fn = node.func
            if isinstance(fn, ast.Attribute) and isinstance(fn.value, ast.Name):
                if fn.value.id == "json" and fn.attr in ("load", "loads"):
                    info["reads_json"] = True
            if isinstance(fn, ast.Name) and fn.id == "polyfit":
                if len(node.args) >= 3 and isinstance(node.args[2], ast.Constant) and node.args[2].value == 1:
                    w.append("Phát hiện polyfit bậc 1 trong code — cần regression_n_obs ≥ 8")
            elif isinstance(fn, ast.Attribute) and fn.attr == "polyfit":
                w.append("Phát hiện np.polyfit trong code — cần regression_n_obs ≥ 8")
        elif isinstance(node, ast.Constant) and isinstance(node.value, str):
            if ("base_r" in node.value or "/tree/" in node.value or "dd_redo_" in node.value) and "sys" in model_src:
                w.append(f"M1: đường dẫn trỏ thư mục vòng cũ trong model.py: {node.value!r}")
            if assumptions_path and os.path.basename(assumptions_path) in node.value:
                info["reads_assumptions_name"] = True
            elif node.value.endswith(".json"):
                info["reads_assumptions_name"] = True

    if "MULTS" in model_src and ("0.8, 0.9, 1.0, 1.1, 1.2" in model_src or "0.8,0.9,1.0,1.1,1.2" in model_src):
        info["has_mults_5_tuple"] = True

    # Detect attribute reassignment onto imported symbols / modules & globals()[...] = ...
    for node in ast.walk(tree):
        targets = []
        if isinstance(node, ast.Assign):
            targets = node.targets
        elif isinstance(node, (ast.AugAssign, ast.AnnAssign)):
            targets = [node.target]
        for t in targets:
            if isinstance(t, ast.Attribute):
                root, dotted = _attr_root(t)
                if root and root in imported_roots and root not in ("os", "sys", "np", "pd"):
                    info["monkey_patches"].append(f"{dotted} (line {getattr(node, 'lineno', '?')})")
            elif isinstance(t, ast.Subscript) and isinstance(t.value, ast.Call):
                if isinstance(t.value.func, ast.Name) and t.value.func.id == "globals":
                    info["globals_mutations"].append(f"line {getattr(node, 'lineno', '?')}")

    if info["legacy_imports"]:
        v.append(f"M1: import kế thừa chéo từ mô hình vòng cũ {sorted(set(info['legacy_imports']))} (cấm kiến trúc búp bê Nga)")
    if info["monkey_patches"]:
        v.append(f"M1: monkey-patch trên thuộc tính/hàm đã import: {info['monkey_patches']}")
    if info["globals_mutations"]:
        v.append(f"M1: đột biến globals() lúc chạy tại dòng {info['globals_mutations']}")
    if not info["reads_json"]:
        v.append("M1: model.py không đọc giả định từ file JSON (json.load/loads)")
    elif assumptions_path and not info["reads_assumptions_name"] and "argparse" not in model_src and "sys.argv" not in model_src:
        w.append(f"M1: model.py không tham chiếu trực tiếp '{os.path.basename(assumptions_path)}' hoặc tham số CLI")
    return v, w, info


def audit_strict(model_path, assumptions_path, output_path):
    """Run M1–M7 checks on a v5 standalone DCF package."""
    v = []
    w = []

    with open(model_path, encoding="utf-8") as f:
        model_src = f.read()
    with open(assumptions_path, encoding="utf-8") as f:
        assump = json.load(f)
    with open(output_path, encoding="utf-8") as f:
        out = json.load(f)

    arch = assump.get("operating_archetype", "")
    # ---- M1 ----
    v1, w1, ast_info = inspect_model_ast(model_src, assumptions_path)
    v.extend(v1)
    w.extend(w1)
    if ast_info["has_mults_5_tuple"]:
        v.append("M6: phát hiện lưới nhiễu MULTS=(0.8..1.2) trong model.py (đã cấm)")

    actual_md5 = _md5_file(assumptions_path)
    out_md5 = out.get("assumptions_md5")
    if out_md5 != actual_md5:
        v.append(f"M1: output.assumptions_md5 ({out_md5}) không khớp md5 thực của {os.path.basename(assumptions_path)} ({actual_md5})")

    for path, k, val in _walk(assump):
        if MARKET_KEY_RE.match(str(k)):
            v.append(f"M1b: khoá dữ liệu thị trường trong assumptions mù giá tại {path}")
        elif isinstance(val, str) and MARKET_TEXT_RE.search(val):
            m = MARKET_TEXT_RE.search(val)
            v.append(f"M1b: chuỗi chứa dữ liệu thị trường '{m.group(0)}' tại {path}")

    going_concern = arch not in ("bank_financial", "nav_real_estate")

    # ---- M2 ----
    if going_concern:
        cal = out.get("calibration_ytd")
        if not isinstance(cal, dict):
            v.append("M2: thiếu output['calibration_ytd'] để chứng minh mô hình tái lập khớp số YTD/kỳ gần nhất")
        else:
            req_k = ("actual_rev_bn", "model_rev_bn", "actual_gpm_ex_oneoff", "model_gpm_ex_oneoff")
            if any(not _is_num(cal.get(k)) for k in req_k):
                v.append(f"M2: calibration_ytd thiếu trường số hợp lệ trong {req_k}")
            else:
                ar, mr = float(cal["actual_rev_bn"]), float(cal["model_rev_bn"])
                ag, mg = float(cal["actual_gpm_ex_oneoff"]), float(cal["model_gpm_ex_oneoff"])
                rev_err = abs(mr - ar) / max(abs(ar), 1e-9)
                gpm_err = abs(mg - ag)
                ov_r = (cal.get("override_reason") or "").strip()
                if rev_err > 0.015 and len(ov_r) < 10:
                    v.append(f"M2: sai số doanh thu hiệu chỉnh {rev_err*100:.2f}% > 1,5% (model={mr:.1f} vs actual={ar:.1f}) mà thiếu override_reason")
                if gpm_err > 0.010 and len(ov_r) < 10:
                    v.append(f"M2: sai số GPM hiệu chỉnh {gpm_err*100:.2f}pp > 1,0pp (model={mg*100:.2f}% vs actual={ag*100:.2f}%) mà thiếu override_reason")

    # ---- M5 helper upfront to get Base Y1 ----
    tables = out.get("forecast_tables")
    base_y1 = None
    if going_concern:
        if not isinstance(tables, dict) or any(s not in tables for s in ("bear", "base", "bull")):
            v.append("M5: thiếu output['forecast_tables'] đầy đủ 3 kịch bản bear/base/bull")
        else:
            min_yrs = 1 if arch == "finite_asset_unit" else 3
            maint_ovr = bool(((assump.get("fcf_bridge_rules") or {}).get("maint_capex_override_reason") or "").strip())
            for scn in ("bear", "base", "bull"):
                rows = tables.get(scn)
                if not isinstance(rows, list) or len(rows) < min_yrs:
                    v.append(f"M5: forecast_tables['{scn}'] có {len(rows) if isinstance(rows, list) else 0} năm (< {min_yrs} năm tường minh)")
                    continue
                if scn == "base":
                    base_y1 = rows[0]
                for idx, row in enumerate(rows):
                    req = ("year", "rev", "var_cogs", "fix_cash_cogs", "da_cogs", "gp", "gpm",
                           "sga_var", "sga_fix", "da_sga", "ebit", "tax", "nopat", "da_total",
                           "maint_capex", "delta_nwc", "comp_capex", "ktpl_flow", "fcff",
                           "invested_capital", "implied_roic")
                    miss = [k for k in req if not _is_num(row.get(k))]
                    if miss:
                        v.append(f"M5: forecast_tables['{scn}'][{idx}] thiếu hoặc sai kiểu {miss}")
                        continue
                    rev = float(row["rev"])
                    vc = float(row["var_cogs"])
                    fcc = float(row["fix_cash_cogs"])
                    dac = float(row["da_cogs"])
                    gp = float(row["gp"])
                    sgav = float(row["sga_var"])
                    sgaf = float(row["sga_fix"])
                    das = float(row["da_sga"])
                    ebit = float(row["ebit"])
                    tax = float(row["tax"])
                    nopat = float(row["nopat"])
                    dat = float(row["da_total"])
                    mcap = float(row["maint_capex"])
                    dnwc = float(row["delta_nwc"])
                    ccap = float(row["comp_capex"])
                    ktpl = float(row["ktpl_flow"])
                    fcff = float(row["fcff"])
                    yr = row["year"]
                    if abs(gp - (rev - vc - fcc - dac)) > 0.5:
                        v.append(f"M5: {scn} {yr} lệch đồng nhất GP = Rev - VarCOGS - FixCOGS - DACOGS ({gp:.2f} vs {rev-vc-fcc-dac:.2f})")
                    if abs(ebit - (gp - sgav - sgaf - das)) > 0.5:
                        v.append(f"M5: {scn} {yr} lệch đồng nhất EBIT ({ebit:.2f} vs {gp-sgav-sgaf-das:.2f})")
                    if abs(nopat - (ebit - tax)) > 0.5:
                        v.append(f"M5: {scn} {yr} lệch đồng nhất NOPAT = EBIT - Tax ({nopat:.2f} vs {ebit-tax:.2f})")
                    if abs(dat - (dac + das)) > 0.5:
                        v.append(f"M5: {scn} {yr} lệch đồng nhất DA_total = DA_COGS + DA_SGA ({dat:.2f} vs {dac+das:.2f})")
                    exp_fcff = nopat + dat - mcap - dnwc - ccap - ktpl
                    if abs(fcff - exp_fcff) > 0.5:
                        v.append(f"M5: {scn} {yr} lệch cầu FCFF = NOPAT + DA - MaintCapex - ΔNWC - CompCapex - KTPL ({fcff:.2f} vs {exp_fcff:.2f})")
                    if dat > 0.5 and not maint_ovr:
                        ratio = mcap / dat
                        if ratio < 0.4 or ratio > 2.5:
                            v.append(f"M5: {scn} {yr} tỷ lệ MaintCapex/DA = {ratio:.2f}× ngoài dải [0,4; 2,5] mà thiếu maint_capex_override_reason")

        bpc = out.get("base_period_consistency")
        exp_basis = (assump.get("fcf_bridge_rules") or {}).get("income_basis")
        if not isinstance(bpc, dict) or not bpc.get("ytd_basis") or not bpc.get("q4_basis"):
            v.append("M5: thiếu output['base_period_consistency'] (ytd_basis & q4_basis)")
        elif bpc["ytd_basis"] != bpc["q4_basis"]:
            v.append(f"M5: trộn cơ sở lợi nhuận kỳ gốc YTD='{bpc['ytd_basis']}' ≠ Q4='{bpc['q4_basis']}' (lỗi FPT r7)")
        elif exp_basis and bpc["ytd_basis"] != exp_basis:
            v.append(f"M5: base_period_consistency '{bpc['ytd_basis']}' ≠ fcf_bridge_rules.income_basis '{exp_basis}'")

        owns = out.get("ownership_checks")
        if not isinstance(owns, list):
            v.append("M5: thiếu output['ownership_checks'] để xác minh không áp tỷ lệ CĐKKS lên tài sản sở hữu 100%")
        else:
            for item in owns:
                if _is_num(item.get("ownership_pct")) and _is_num(item.get("nci_haircut_applied")):
                    if float(item["ownership_pct"]) >= 0.999 and abs(float(item["nci_haircut_applied"])) > 1e-6:
                        v.append(f"M5: tài sản '{item.get('name')}' sở hữu 100% nhưng bị áp tỷ lệ CĐKKS {item['nci_haircut_applied']} (lỗi DGC Nghi Sơn)")

    # ---- M3 ----
    if going_concern and isinstance(base_y1, dict) and all(_is_num(base_y1.get(k)) for k in ("rev", "var_cogs", "fix_cash_cogs", "da_cogs", "gpm", "sga_var", "sga_fix", "da_sga")):
        st = out.get("stress_tests")
        rev0 = float(base_y1["rev"])
        cogs0 = float(base_y1["var_cogs"]) + float(base_y1["fix_cash_cogs"]) + float(base_y1["da_cogs"])
        gpm0 = float(base_y1["gpm"])
        opcost0 = cogs0 + float(base_y1["sga_var"]) + float(base_y1["sga_fix"]) + float(base_y1["da_sga"])
        cbn = assump.get("cost_by_nature_tt200") or {}
        da_cogs_tt200 = float(cbn.get("da_in_cogs_bn") or base_y1["da_cogs"] or 0.0)

        if not isinstance(st, dict):
            v.append("M3: thiếu output['stress_tests'] để kiểm co giãn chi phí ΔQ/ΔP")
        else:
            if arch in ("commodity_integrated", "trading_spread_processing", "finite_asset_unit"):
                req_keys = ("dq_plus10", "dq_minus10", "dp_plus10", "dp_minus10") if arch != "trading_spread_processing" else ("dq_plus10", "dq_minus10")
                for sk in req_keys:
                    if sk not in st or not isinstance(st[sk], dict):
                        v.append(f"M3: thiếu stress_tests['{sk}']")
                for sk in ("dq_plus10", "dq_minus10"):
                    d = st.get(sk)
                    if isinstance(d, dict) and _is_num(d.get("rev_y1")) and _is_num(d.get("cogs_y1")) and _is_num(d.get("gpm_y1")):
                        drev = float(d["rev_y1"]) - rev0
                        dcogs = float(d["cogs_y1"]) - cogs0
                        if abs(drev) < 1e-6 or abs(dcogs / drev) < 0.05:
                            v.append(f"M3: '{sk}' có giá vốn bất biến (|ΔCOGS/ΔRev|={abs(dcogs/drev) if abs(drev)>1e-6 else 0:.3f} < 0,05 — lỗi COGS cứng DGC r4b)")
                        if arch == "trading_spread_processing" and abs(drev) > 1e-6 and abs(dcogs / drev) < 0.25:
                            v.append(f"M3: trading_spread_processing '{sk}' có |ΔCOGS/ΔRev|={abs(dcogs/drev):.3f} < 0,25")
                        if arch == "commodity_integrated" and rev0 > 0 and (da_cogs_tt200 / rev0) > 0.03:
                            if abs(float(d["gpm_y1"]) - gpm0) < 0.0005:
                                v.append(f"M3: commodity_integrated '{sk}' có D&A cố định >3% DT nhưng ΔGPM={abs(float(d['gpm_y1'])-gpm0)*100:.3f}pp (<0,05pp — lỗi ép 100% biến phí)")
                dp10 = st.get("dp_plus10")
                if arch == "commodity_integrated" and isinstance(dp10, dict) and _is_num(dp10.get("gpm_y1")):
                    pt_ovr = bool((cbn.get("input_pass_through_100pct_reason") or "").strip())
                    if not pt_ovr and (float(dp10["gpm_y1"]) - gpm0) <= 0.002:
                        v.append(f"M3: commodity_integrated 'dp_plus10' (tăng giá bán +10%, Q giữ) không mở rộng biên gộp (ΔGPM={(float(dp10['gpm_y1'])-gpm0)*100:+.2f}pp ≤ +0,20pp)")
                if arch == "trading_spread_processing":
                    mix_shift = float(cbn.get("segment_mix_shift_pp") or 0.0)
                    base_lines = ((assump.get("explicit_forecast_spec") or {}).get("scenarios") or {}).get("base", {}).get("lines")
                    if mix_shift > 10.0 and not (out.get("model_uses_segment_lines") is True or (isinstance(base_lines, dict) and len(base_lines) >= 2)):
                        v.append(f"M3: cơ cấu dòng sản phẩm dịch chuyển {mix_shift:.1f}pp (>10pp) nhưng mô hình vẫn dùng 1 biên gộp trộn phẳng")
            elif arch == "service_tech_growth":
                for sk in ("drev_plus10", "drev_minus10"):
                    d = st.get(sk)
                    if not isinstance(d, dict) or not _is_num(d.get("rev_y1")):
                        v.append(f"M3: thiếu stress_tests['{sk}']")
                    else:
                        drev = float(d["rev_y1"]) - rev0
                        op_st = d.get("total_op_cost_y1")
                        if not _is_num(op_st):
                            op_st = float(d.get("cogs_y1", 0.0)) + float(d.get("sga_y1", 0.0))
                        dop = float(op_st) - opcost0
                        if abs(drev) < 1e-6 or abs(dop / drev) < 0.25:
                            v.append(f"M3: service_tech_growth '{sk}' giữ chi phí cứng khi đổi doanh thu (|ΔOpCost/ΔRev|={abs(dop/drev) if abs(drev)>1e-6 else 0:.3f} < 0,25)")

    # ---- M4 ----
    rc = assump.get("revenue_reconciliation_5col")
    if not isinstance(rc, dict):
        v.append("M4: thiếu revenue_reconciliation_5col")
    else:
        for k in ("fy_minus_1_actual", "fy0_estimate", "latest_q_annualized", "forecast_base_y1"):
            if not _is_num(rc.get(k)):
                v.append(f"M4: revenue_reconciliation_5col.{k} thiếu hoặc không phải số")
        benches = [float(rc[k]) for k in ("company_plan", "latest_q_annualized") if _is_num(rc.get(k)) and float(rc[k]) > 0]
        if benches and _is_num(rc.get("forecast_base_y1")):
            f1 = float(rc["forecast_base_y1"])
            mb = min(benches)
            if f1 < 0.97 * mb:
                rs = (rc.get("below_benchmark_reason") or "").strip()
                if len(rs) < 20 or not re.search(r"\d", rs):
                    v.append(f"M4: forecast_base_y1 ({f1:.1f}) thấp hơn >3% so với mốc ({mb:.1f}) nhưng thiếu below_benchmark_reason định lượng")

    pd_map = assump.get("provenance_drivers") or {}
    torn = out.get("tornado") or {}
    torn_map = {t.get("driver") or t.get("name"): t for t in torn if isinstance(t, dict)} if isinstance(torn, list) else (torn if isinstance(torn, dict) else {})
    for dname, card in pd_map.items():
        if not isinstance(card, dict):
            continue
        if card.get("tier") == "UNOBSERVED_PLUG":
            sh = float(card.get("revenue_share_pct") or 0.0)
            bs = bool(card.get("back_solves_core_margin"))
            if sh > 0.20 or bs:
                tb = card.get("two_sided_bounds")
                td = torn_map.get(dname)
                if not isinstance(tb, dict) or not _is_num(tb.get("low")) or not _is_num(tb.get("high")):
                    v.append(f"M4: UNOBSERVED_PLUG '{dname}' ({sh*100:.1f}% DT, back_solve={bs}) thiếu two_sided_bounds")
                if not isinstance(td, dict) or not _is_num(td.get("low_center")) or not _is_num(td.get("high_center")) or abs(float(td["high_center"]) - float(td["low_center"])) < 1e-6:
                    v.append(f"M4: UNOBSERVED_PLUG '{dname}' thiếu cặp độ nhạy Tornado 2 chiều (low_center/high_center) trong output['tornado']")

    # ---- M6 ----
    cbn = assump.get("cost_by_nature_tt200") or {}
    reg_n = cbn.get("regression_n_obs")
    if reg_n is not None and (not _is_num(reg_n) or int(reg_n) < 8):
        v.append(f"M6: cấm hồi quy chi phí trên {reg_n} quan sát (< 8 quý — lỗi polyfit 3 điểm PVP r6)")
    efs = assump.get("explicit_forecast_spec") or {}
    if efs.get("no_mults_noise_grid") is not True:
        v.append("M6: explicit_forecast_spec.no_mults_noise_grid phải bằng true")
    eb = efs.get("event_branches") or []
    if len(eb) > 2:
        v.append(f"M6: có {len(eb)} nhánh sự kiện rời (> 2)")
    n_out = out.get("n_outcomes")
    if not _is_num(n_out) or int(n_out) > 24 or int(n_out) < 3:
        v.append(f"M6: output.n_outcomes = {n_out} phải nằm trong [3, 24] (3 kịch bản × tối đa 2 nhánh độc lập; cấm lưới nhiễu >24 ô)")

    # ---- M7 ----
    if going_concern:
        ts = out.get("terminal_sanity")
        if not isinstance(ts, dict) or not _is_num(ts.get("tv_share_of_ev")):
            v.append("M7: thiếu output['terminal_sanity']['tv_share_of_ev']")
        elif float(ts["tv_share_of_ev"]) > 0.80:
            w.append(f"M7: tỷ trọng Terminal Value = {float(ts['tv_share_of_ev'])*100:.1f}% EV (>80%)")
        band = cbn.get("historical_5y_gpm_band")
        if not isinstance(band, dict) or not _is_num(band.get("min")) or not _is_num(band.get("max")):
            v.append("M7: thiếu cost_by_nature_tt200.historical_5y_gpm_band {min, max, source}")
        elif isinstance(tables, dict) and isinstance(tables.get("base"), list):
            bmin, bmax = float(band["min"]), float(band["max"])
            mbb = (assump.get("margin_breakout_basis") or efs.get("margin_breakout_basis") or "").strip()
            for r in tables["base"]:
                if _is_num(r.get("gpm")):
                    gm = float(r["gpm"])
                    if (gm < bmin - 1e-6 or gm > bmax + 1e-6) and len(mbb) < 10:
                        v.append(f"M7: base {r.get('year')} implied GPM {gm*100:.2f}% nằm ngoài biên 5Y [{bmin*100:.1f}%; {bmax*100:.1f}%] mà thiếu margin_breakout_basis")
                if _is_num(r.get("implied_roic")) and float(r["implied_roic"]) > 0.60:
                    w.append(f"M7: base {r.get('year')} implied ROIC = {float(r['implied_roic'])*100:.1f}% (>60%)")
        if arch == "finite_asset_unit":
            us = out.get("unit_schedule")
            if not isinstance(us, list) or not us:
                v.append("M7: finite_asset_unit thiếu output['unit_schedule'] (bảng tuổi, đời còn lại, giá thanh lý từng tài sản)")
            else:
                for u in us:
                    if not isinstance(u, dict) or any(k not in u for k in ("name", "age_yr", "remaining_life_yr", "salvage_bn", "source")):
                        v.append(f"M7: unit_schedule thiếu trường bắt buộc (age_yr, remaining_life_yr, salvage_bn, source): {u}")

    return v, w


def scan_legacy(model_path, assumptions_path=None, output_path=None):
    """Quick M1–M7 diagnostic scan on legacy v1-v4 / V10 scripts."""
    with open(model_path, encoding="utf-8") as f:
        src = f.read()
    v1, w1, ast_info = inspect_model_ast(src, assumptions_path)
    out = {}
    if output_path and os.path.exists(output_path):
        try:
            out = json.load(open(output_path, encoding="utf-8"))
        except Exception:
            out = {}
    flags = list(v1)
    notes = list(w1)
    n_out = out.get("n_outcomes") or out.get("n") or (len(out["outcomes_vals"]) if isinstance(out.get("outcomes_vals"), list) else None)
    if n_out is not None and int(n_out) > 24:
        flags.append(f"M6: lưới {n_out} kết cục (> 24, nhân nhiễu giả độc lập)")
    if ast_info["has_mults_5_tuple"]:
        flags.append("M6: dùng trục MULTS (0.8..1.2) nhân đôi bất định")
    if "polyfit" in src and ("Q =" in src or "range(3)" in src or "Q1" in src):
        flags.append("M6: tách định/biến phí bằng polyfit trên 3 điểm quý (<8 quan sát)")
    if "forecast_tables" not in src and "delta_nwc" not in src.lower():
        flags.append("M5: không dựng bảng 3-5 năm P&L → FCFF tường minh (dùng lối tắt reinv=1-g/RONIC hoặc conv/EPV phẳng)")
    if "dq_plus10" not in src and "sens" not in src.lower():
        flags.append("M3: thiếu stress test co giãn ΔQ vs ΔP")
    elif ("(gm * rev)" in src or "gm_pt" in src or "m['gp'] / m['rev']" in src or "gpm -" in src) and "da_cogs" not in src.lower():
        notes.append("M3: giả định biến phí 100% tỷ lệ doanh thu — chưa tách khấu hao/định phí khi ΔP hay ΔQ")
    if "1 - M1.S_EQ" in src and "ns_term" in src and "ns_full_own" in src and "ns_full_own=True" not in src:
        notes.append("M5: kiểm tra lỗi nhân (1 - S_EQ) lên Nghi Sơn 100% ở bản chưa vá")
    if "Q4_25_PAT" in src and "pat9" in src:
        flags.append("M5: nghi trộn cơ sở LNST hợp nhất 9T (pat9) với LNST công ty mẹ Q4/25 (Q4_25_PAT)")
    if "cost_by_nature" not in src and "tt200" not in src.lower():
        notes.append("M2: chưa neo trực tiếp thuyết minh Chi phí SXKD theo yếu tố TT200")
    return flags, notes, {"ast": ast_info, "n_outcomes": n_out}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--model", required=True)
    ap.add_argument("--assumptions", default=None)
    ap.add_argument("--output", default=None)
    ap.add_argument("--scan-legacy", action="store_true")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    try:
        if a.scan_legacy:
            viol, warns, extra = scan_legacy(a.model, a.assumptions, a.output)
            ok = len(viol) == 0
            enforce = False
        else:
            if not a.assumptions or not a.output:
                print("dd_dcf_audit: chế độ chuẩn cần đủ --model, --assumptions, --output", file=sys.stderr)
                return 2
            viol, warns = audit_strict(a.model, a.assumptions, a.output)
            extra = {}
            ok = len(viol) == 0
            assump_doc = json.load(open(a.assumptions, encoding="utf-8"))
            dd = assump_doc.get("dd_date") if isinstance(assump_doc, dict) else None
            enforce = a.strict or (isinstance(dd, str) and bool(DATE_RE.match(dd)) and dd >= DD_DCF_AUDIT_ENFORCE_FROM)
    except (OSError, json.JSONDecodeError, ValueError) as e:
        print(f"dd_dcf_audit: lỗi đọc đầu vào: {e}", file=sys.stderr)
        return 2

    if a.json:
        print(json.dumps({"ok": ok, "mode": "scan-legacy" if a.scan_legacy else ("strict" if enforce else "warn"),
                          "violations": viol, "warnings": warns, **extra}, ensure_ascii=False, indent=1))
    else:
        tag = "LỖI" if enforce else "CẢNH BÁO"
        for x in viol:
            print(f"[{tag}] {x}")
        for x in warns:
            print(f"[GHI CHÚ] {x}")
        print(f"dd_dcf_audit: {a.model}: {len(viol)} vi phạm · {len(warns)} ghi chú · chế độ {'strict' if enforce else ('scan-legacy' if a.scan_legacy else 'cảnh báo (rc=0)')}")
    return 1 if (enforce and viol) else 0


if __name__ == "__main__":
    sys.exit(main())
