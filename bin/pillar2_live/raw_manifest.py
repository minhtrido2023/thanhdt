# -*- coding: utf-8 -*-
"""raw_manifest.py — manifest + guard toàn vẹn/độ tươi cho raw-dir của pillar2_live (không phụ thuộc BQ).

Dùng chung bởi pull_raw.py (GHI manifest sau khi thay cả bộ) và run_shadow_v22.py (ĐỌC + kiểm sha trước khi tính).
Thứ tự ghi trong pull_raw: xoá manifest cũ → thay từng parquet → ghi manifest mới (atomic). Bị giết giữa chừng ⇒
không có manifest hoặc sha lệch ⇒ run_shadow từ chối (fail-closed), không bao giờ tính trên nửa bộ.
"""
from __future__ import annotations

import fcntl
import hashlib
import json
import os
import time
from contextlib import contextmanager
from pathlib import Path

import pandas as pd

MANIFEST_NAME = "raw_manifest.json"
RAW_FILES = ("ca_snapshot_v2", "foreign_flow_v2", "prop_flow_v2", "insider_v2", "panel_p2_v2")
# cột ngày đại diện độ tươi từng nguồn (ghi vào manifest; guard đọc ở run_shadow)
_FRESH_COLS = {
    "ca_snapshot_v2": ("ingested_at", "public_date"),
    "foreign_flow_v2": ("time",),
    "prop_flow_v2": ("time",),
    "insider_v2": ("snapshot_date", "public_date"),
    "panel_p2_v2": ("time",),
}


def sha256_file(p) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def file_entry(path: Path, key: str) -> dict:
    cols = _FRESH_COLS.get(key, ())
    d = pd.read_parquet(path, columns=list(cols)) if cols else pd.DataFrame()
    ent = {"sha256": sha256_file(path), "n_rows": int(len(d)) if cols else None}
    for c in cols:
        s = pd.to_datetime(d[c], errors="coerce")
        ent[f"max_{c}"] = str(s.max().date()) if s.notna().any() else None
    return ent


def build_manifest(raw_dir: Path, pulled_at_ict: str, extra: dict | None = None) -> dict:
    """Manifest đầy đủ cho mọi RAW_FILES có mặt trong raw_dir. pulled_at_ict: ISO8601 có offset +0700."""
    man = {"pulled_at_ict": pulled_at_ict, "files": {}}
    for k in RAW_FILES:
        p = raw_dir / f"{k}.parquet"
        if p.exists():
            man["files"][k] = file_entry(p, k)
    if extra:
        man["pull_detail"] = extra
    return man


def write_manifest(raw_dir: Path, man: dict) -> None:
    tmp = raw_dir / f".{MANIFEST_NAME}.{os.getpid()}.tmp"
    with open(tmp, "w") as f:
        f.write(json.dumps(man, indent=1, ensure_ascii=False, default=str))
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, raw_dir / MANIFEST_NAME)


def verify_raw_dir(raw_dir: Path) -> tuple[dict | None, list[str]]:
    """Trả (manifest, lỗi). Lỗi ≠ rỗng ⇒ raw-dir KHÔNG dùng được (thiếu manifest / thiếu file / sha lệch)."""
    mp = raw_dir / MANIFEST_NAME
    if not mp.exists():
        return None, [f"thiếu {MANIFEST_NAME} trong {raw_dir}"]
    try:
        man = json.loads(mp.read_text())
        files = man["files"]
    except Exception as e:  # noqa: BLE001 — manifest hỏng = lỗi cụ thể, trả về cho caller in ra
        return None, [f"{MANIFEST_NAME} hỏng: {type(e).__name__}: {e}"]
    errs = []
    for k in RAW_FILES:
        p = raw_dir / f"{k}.parquet"
        if k not in files:
            errs.append(f"manifest thiếu mục {k}")
        elif not p.exists():
            errs.append(f"thiếu file {p.name}")
        elif sha256_file(p) != files[k].get("sha256"):
            errs.append(f"sha256 lệch manifest: {p.name}")
    return man, errs


@contextmanager
def pipeline_lock(lock_path: Path, wait_s: int = 1800):
    """flock độc quyền dùng CHUNG cho pull_raw / run_shadow --daily / --lock-cohort. Chờ tối đa wait_s rồi bỏ."""
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(str(lock_path), os.O_CREAT | os.O_RDWR, 0o644)
    t0 = time.monotonic()
    try:
        while True:
            try:
                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
                break
            except BlockingIOError:
                if time.monotonic() - t0 > wait_s:
                    raise SystemExit(f"không lấy được khoá {lock_path} sau {wait_s}s (tiến trình khác đang chạy)")
                time.sleep(2)
        yield
    finally:
        os.close(fd)
