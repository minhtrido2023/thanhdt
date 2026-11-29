#!/usr/bin/env python3
"""dd_accounting_reconcile — kiểm định đồng nhất kế toán & tính liên tục cổ phiếu trước khi khoá DD.

Kiểm tự động (chạy offline, 0 mạng, không phụ thuộc TZ):
  A1  Cầu vốn chủ sạch (Clean-Surplus Equity Bridge): phát hiện rò rỉ KTPL / chia tách vốn chủ ngoài LNST-cổ tức.
  A2  Cầu EV → Equity & đếm hai lần NCI: đối chiếu tiền ròng (+HTM 123 - vay - KTPL 353 - tiền ứng hạn chế)
      và chặn cộng/trừ NCI sai với cơ sở dòng tiền (consolidated_total vs parent_only).
  A3  Capex tăng trưởng vs tuân thủ: growth có spent_bn > 0 phải ghi nhận CIP/NPV0 (tránh bẫy MVC);
      compliance phải CASH_OUTFLOW (tránh bẫy QTP); growth lệch NPV0_BOOK cần independent_basis (V4).
  A4  Tính liên tục số cổ phiếu sau ngày GDKHQ (ex_date): đối chiếu shares_used_m vs ISS PIT (inline hoặc --ca-csv).

Dùng:
  python3 bin/dd_accounting_reconcile.py <reconcile.json> [--ca-csv PATH] [--strict] [--json]
rc: 0 = sạch (hoặc không --strict) · 1 = có vi phạm với --strict · 2 = lỗi tham số/JSON/file.
"""
import argparse
import csv
import datetime as dt
import json
import math
import re
import sys

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _is_num(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(float(x))


def _req_num(d, key, label):
    if key not in d or not _is_num(d[key]):
        raise ValueError(f"{label}.{key} phải là số hữu hạn")
    return float(d[key])


def _opt_num(d, key, label, default=0.0):
    if key not in d or d[key] is None:
        return float(default)
    if not _is_num(d[key]):
        raise ValueError(f"{label}.{key} phải là số hữu hạn")
    return float(d[key])


def _req_date(d, key, label):
    v = d.get(key)
    if not isinstance(v, str) or not DATE_RE.match(v):
        raise ValueError(f"{label}.{key} phải có dạng YYYY-MM-DD")
    dt.date.fromisoformat(v)
    return v


def _parse_bool_flag(v, default=True):
    if v is None or v == "":
        return default
    if isinstance(v, bool):
        return v
    s = str(v).strip().lower()
    if s in ("false", "0", "no", "n"):
        return False
    if s in ("true", "1", "yes", "y"):
        return True
    raise ValueError(f"giá trị boolean không hợp lệ: {v!r}")


def load_ca_csv(path, ticker):
    events = []
    with open(path, encoding="utf-8") as f:
        for idx, row in enumerate(csv.DictReader(f), 2):
            tk = str(row.get("ticker") or "").strip().upper()
            if tk != ticker:
                continue
            code = str(row.get("event_code") or "").strip().upper()
            ex_d = str(row.get("ex_date") or "").strip()[:10]
            pub_d = str(row.get("public_date") or "").strip()[:10]
            ratio_raw = row.get("ratio")
            if not DATE_RE.match(ex_d):
                raise ValueError(f"ca-csv dòng {idx}: ex_date không hợp lệ {ex_d!r}")
            dt.date.fromisoformat(ex_d)
            if pub_d:
                if not DATE_RE.match(pub_d):
                    raise ValueError(f"ca-csv dòng {idx}: public_date không hợp lệ {pub_d!r}")
                dt.date.fromisoformat(pub_d)
            if ratio_raw in (None, ""):
                ratio = 0.0
            else:
                ratio = float(ratio_raw)
                if not math.isfinite(ratio):
                    raise ValueError(f"ca-csv dòng {idx}: ratio không hữu hạn")
            events.append({
                "ticker": tk,
                "event_code": code,
                "ex_date": ex_d,
                "public_date": pub_d or None,
                "ratio": ratio,
                "price_adjusting": _parse_bool_flag(row.get("price_adjusting"), default=True),
            })
    return events


def check_equity_bridge(eb):
    e0 = _req_num(eb, "equity_start_bn", "equity_bridge")
    e1 = _req_num(eb, "equity_end_bn", "equity_bridge")
    npat = _req_num(eb, "npat_parent_bn", "equity_bridge")
    div_cash = _opt_num(eb, "cash_dividends_bn", "equity_bridge", 0.0)
    paid_in = _opt_num(eb, "net_paid_in_bn", "equity_bridge", 0.0)
    ktpl = _opt_num(eb, "ktpl_appropriation_bn", "equity_bridge", 0.0)
    other = _opt_num(eb, "other_equity_outflows_bn", "equity_bridge", 0.0)
    tol_pct = _opt_num(eb, "tol_pct", "equity_bridge", 0.02)
    if tol_pct < 0:
        raise ValueError("equity_bridge.tol_pct phải ≥ 0")

    delta_e = e1 - e0
    expected_delta = npat - div_cash + paid_in - ktpl - other
    residual = delta_e - expected_delta
    denom = max(abs(npat), 1.0)
    abs_err_pct = abs(residual) / denom
    leak_pct = -residual / denom

    viol = []
    if abs_err_pct > tol_pct + 1e-12:
        viol.append({
            "code": "A1",
            "message": (
                f"A1: lệch cầu vốn chủ clean-surplus {residual:+.2f} tỷ ({abs_err_pct * 100:.2f}% |LNST| > ngưỡng "
                f"{tol_pct * 100:.1f}%; rò rỉ ròng={leak_pct * 100:+.2f}%)"
            ),
        })
    metrics = {
        "delta_equity_bn": round(delta_e, 4),
        "expected_delta_equity_bn": round(expected_delta, 4),
        "residual_bn": round(residual, 4),
        "unexplained_leak_pct": round(leak_pct, 6),
        "abs_error_pct": round(abs_err_pct, 6),
    }
    return viol, metrics


def check_ev_bridge(ev):
    cash = _req_num(ev, "cash_bn", "ev_bridge")
    htm = _opt_num(ev, "htm_123_bn", "ev_bridge", 0.0)
    st_d = _opt_num(ev, "st_debt_bn", "ev_bridge", 0.0)
    lt_d = _opt_num(ev, "lt_debt_bn", "ev_bridge", 0.0)
    ktpl_bal = _opt_num(ev, "ktpl_balance_353_bn", "ev_bridge", 0.0)
    restr = _opt_num(ev, "restricted_advances_bn", "ev_bridge", 0.0)
    used = _req_num(ev, "net_cash_used_bn", "ev_bridge")

    basis = ev.get("income_basis")
    if basis not in ("consolidated_total", "parent_only"):
        raise ValueError("ev_bridge.income_basis phải thuộc {'consolidated_total', 'parent_only'}")
    if not isinstance(ev.get("nci_deducted_in_bridge"), bool):
        raise ValueError("ev_bridge.nci_deducted_in_bridge phải là boolean")
    nci_ded = ev["nci_deducted_in_bridge"]
    nci_bn = _opt_num(ev, "nci_bn", "ev_bridge", 0.0)

    computed = cash + htm - st_d - lt_d - ktpl_bal - restr
    tol_bn = _opt_num(ev, "tol_bn", "ev_bridge", max(1.0, 0.01 * abs(computed)))
    if tol_bn < 0:
        raise ValueError("ev_bridge.tol_bn phải ≥ 0")

    viol = []
    if abs(used - computed) > tol_bn + 1e-9:
        viol.append({
            "code": "A2a",
            "message": (
                f"A2a: net_cash_used={used:.2f} tỷ lệch công thức chuẩn {computed:.2f} tỷ "
                f"(chênh {used - computed:+.2f} tỷ > ±{tol_bn:.2f} tỷ; kiểm HTM 123 / KTPL 353 / tiền ứng hạn chế)"
            ),
        })
    if nci_bn > 0:
        if basis == "consolidated_total" and not nci_ded:
            viol.append({
                "code": "A2b",
                "message": (
                    f"A2b: dòng tiền consolidated_total (NCI={nci_bn:.2f} tỷ) nhưng nci_deducted_in_bridge=false (bỏ sót NCI)"
                ),
            })
        elif basis == "parent_only" and nci_ded and not str(ev.get("nci_override_reason") or "").strip():
            viol.append({
                "code": "A2b",
                "message": (
                    f"A2b: dòng tiền parent_only (NCI={nci_bn:.2f} tỷ) mà vẫn trừ NCI ở cầu EV→Equity (đếm hai lần)"
                ),
            })
    return viol, {
        "computed_net_cash_bn": round(computed, 4),
        "net_cash_diff_bn": round(used - computed, 4),
        "nci_bn": round(nci_bn, 4),
    }


def check_projects(projects):
    if not isinstance(projects, list):
        raise ValueError("projects phải là list")
    viol = []
    for i, p in enumerate(projects):
        if not isinstance(p, dict):
            raise ValueError(f"projects[{i}] phải là object")
        name = str(p.get("name") or f"#{i}")
        cls = p.get("classification")
        if cls not in ("growth", "compliance", "maintenance"):
            raise ValueError(f"projects[{i}].classification không hợp lệ: {cls!r}")
        trt = p.get("treatment")
        if trt not in ("NPV0_BOOK", "CASH_OUTFLOW", "SCENARIO_ONLY"):
            raise ValueError(f"projects[{i}].treatment không hợp lệ: {trt!r}")
        spent = _req_num(p, "spent_bn", f"projects[{i}]")
        rem = _req_num(p, "remaining_bn", f"projects[{i}]")
        if spent < 0 or rem < 0:
            raise ValueError(f"projects[{i}]: spent_bn và remaining_bn phải ≥ 0")

        if cls == "growth" and spent > 0 and p.get("cip_or_npv0_accounted") is not True:
            viol.append({
                "code": "A3a",
                "message": (
                    f"A3a: dự án tăng trưởng '{name}' đã chi XDCB spent_bn={spent:.1f} tỷ nhưng "
                    f"cip_or_npv0_accounted≠true (bẫy MVC: tính nợ vào EV mà quên tài sản XDCB)"
                ),
            })
        if cls == "compliance" and trt != "CASH_OUTFLOW":
            viol.append({
                "code": "A3b",
                "message": (
                    f"A3b: dự án tuân thủ '{name}' bắt buộc phải có treatment='CASH_OUTFLOW' (bẫy QTP), đang '{trt}'"
                ),
            })
        if cls == "growth" and trt != "NPV0_BOOK" and not str(p.get("independent_basis") or "").strip():
            viol.append({
                "code": "A3c",
                "message": f"A3c: dự án growth '{name}' lệch NPV0_BOOK ({trt}) nhưng thiếu independent_basis",
            })
    return viol, {"projects_checked": len(projects)}


def check_share_continuity(sc, ticker, default_asof, extra_events=None):
    bctc_date = _req_date(sc, "bctc_date", "share_continuity")
    asof_date = _req_date({"asof_date": sc.get("asof_date") or default_asof}, "asof_date", "share_continuity")
    sh_bctc = _req_num(sc, "shares_bctc_m", "share_continuity")
    sh_used = _req_num(sc, "shares_used_m", "share_continuity")
    if sh_bctc <= 0 or sh_used <= 0:
        raise ValueError("share_continuity: shares_bctc_m và shares_used_m phải > 0")
    tol_pct = _opt_num(sc, "tol_pct", "share_continuity", 0.01)
    if tol_pct < 0:
        raise ValueError("share_continuity.tol_pct phải ≥ 0")

    inline = sc.get("ca_events") or []
    if not isinstance(inline, list):
        raise ValueError("share_continuity.ca_events phải là list")
    all_ev = list(inline) + list(extra_events or [])

    applied = []
    expected_factor = 1.0
    for idx, ev in enumerate(all_ev):
        if not isinstance(ev, dict):
            raise ValueError(f"ca_events[{idx}] phải là object")
        ev_tk = str(ev.get("ticker") or ticker).strip().upper()
        if ev_tk != ticker:
            continue
        code = str(ev.get("event_code") or "").strip().upper()
        if code != "ISS":
            continue
        if ev.get("price_adjusting") is False:
            continue
        ex_d = _req_date(ev, "ex_date", f"ca_events[{idx}]")
        pub_d = ev.get("public_date")
        if pub_d is not None and str(pub_d).strip():
            pub_s = _req_date({"public_date": str(pub_d)[:10]}, "public_date", f"ca_events[{idx}]")
            if pub_s > asof_date:
                continue  # PIT: chưa công bố tại asof_date
        if bctc_date < ex_d <= asof_date:
            ratio = _req_num(ev, "ratio", f"ca_events[{idx}]")
            if ratio <= -1.0:
                raise ValueError(f"ca_events[{idx}].ratio phải > -1")
            expected_factor *= (1.0 + ratio)
            applied.append({"ex_date": ex_d, "ratio": ratio})

    actual_factor = sh_used / sh_bctc
    rel_diff = abs(actual_factor - expected_factor) / expected_factor
    viol = []
    if rel_diff > tol_pct + 1e-12:
        viol.append({
            "code": "A4",
            "message": (
                f"A4: lệch hệ số cổ phiếu sau ex_date ({bctc_date}..{asof_date}): "
                f"shares_used/shares_bctc={actual_factor:.4f} vs kỳ vọng PIT={expected_factor:.4f} "
                f"(lệch {rel_diff * 100:.2f}% > {tol_pct * 100:.1f}%; bẫy PVT)"
            ),
        })
    return viol, {
        "bctc_date": bctc_date,
        "asof_date": asof_date,
        "expected_factor": round(expected_factor, 6),
        "actual_factor": round(actual_factor, 6),
        "rel_diff": round(rel_diff, 6),
        "iss_events_applied": applied,
    }


def reconcile(doc, ca_events_csv=None):
    if not isinstance(doc, dict):
        raise ValueError("file đầu vào phải là JSON object")
    ticker = str(doc.get("ticker") or "").strip().upper()
    if not re.fullmatch(r"[A-Z0-9]{3,4}", ticker):
        raise ValueError(f"ticker không hợp lệ: {doc.get('ticker')!r}")
    asof_date = _req_date(doc, "asof_date", "root")

    violations = []
    metrics = {"ticker": ticker, "asof_date": asof_date}

    if doc.get("equity_bridge") is not None:
        v, m = check_equity_bridge(doc["equity_bridge"])
        violations.extend(v)
        metrics["equity_bridge"] = m

    if doc.get("ev_bridge") is not None:
        v, m = check_ev_bridge(doc["ev_bridge"])
        violations.extend(v)
        metrics["ev_bridge"] = m

    if doc.get("projects") is not None:
        v, m = check_projects(doc["projects"])
        violations.extend(v)
        metrics["projects"] = m

    if doc.get("share_continuity") is not None:
        v, m = check_share_continuity(doc["share_continuity"], ticker, asof_date, extra_events=ca_events_csv)
        violations.extend(v)
        metrics["share_continuity"] = m

    return {
        "ticker": ticker,
        "asof_date": asof_date,
        "ok": len(violations) == 0,
        "violation_count": len(violations),
        "violations": violations,
        "metrics": metrics,
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file", help="đường dẫn file JSON đối chiếu kế toán")
    ap.add_argument("--ca-csv", default=None, help="tuỳ chọn CSV sự kiện quyền (ticker,event_code,ex_date,public_date,ratio[,price_adjusting])")
    ap.add_argument("--strict", action="store_true", help="trả rc=1 nếu có vi phạm")
    ap.add_argument("--json", action="store_true", help="in kết quả JSON")
    try:
        a = ap.parse_args(argv)
    except SystemExit as e:
        return 2 if e.code else 0

    try:
        with open(a.file, encoding="utf-8") as f:
            doc = json.load(f)
    except (OSError, UnicodeDecodeError, ValueError) as e:
        print(f"LỖI: không đọc được JSON {a.file}: {e}", file=sys.stderr)
        return 2

    if not isinstance(doc, dict):
        print("LỖI: gốc JSON phải là object", file=sys.stderr)
        return 2

    ticker = str(doc.get("ticker") or "").strip().upper()
    extra_events = None
    if a.ca_csv:
        try:
            extra_events = load_ca_csv(a.ca_csv, ticker)
        except (OSError, ValueError) as e:
            print(f"LỖI: không đọc được --ca-csv {a.ca_csv}: {e}", file=sys.stderr)
            return 2

    try:
        res = reconcile(doc, ca_events_csv=extra_events)
    except ValueError as e:
        print(f"LỖI đầu vào đối chiếu: {e}", file=sys.stderr)
        return 2

    if a.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        tag = "LỖI" if a.strict else "CẢNH BÁO"
        for v in res["violations"]:
            print(f"[{tag}] {v['message']}")
        print(
            f"dd_accounting_reconcile: {res['ticker']} ({res['asof_date']}) · "
            f"{res['violation_count']} vi phạm · {'strict' if a.strict else 'warn'}"
        )
    return 1 if (a.strict and not res["ok"]) else 0


if __name__ == "__main__":
    sys.exit(main())
