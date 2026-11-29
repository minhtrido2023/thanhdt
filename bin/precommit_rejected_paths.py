#!/usr/bin/env python3
"""precommit_rejected_paths.py — staged paths that a FAILED pre-commit hook names.

Dùng bởi bin/fleet_backup.sh (user duyệt 2026-11-29, phương án A của bus question
Mike/retro-pattern-recurring-fleet-backup-blocked-by-shared-index-gate): commit backup
toàn index bị 1 cổng chặn vì VÀI file ⇒ cả đêm không vào backup (3 đêm liền 27-29/11).
fleet_backup loại RIÊNG file bị cổng từ chối rồi commit phần còn lại; script này chỉ trả
lời "file staged nào bị hook Failed gọi tên".

  python3 precommit_rejected_paths.py <staged_list_nul_file> < commit_output

Quy tắc (cố ý hẹp — loại nhầm file = file đó mất backup mỗi đêm; arch-review vòng 1 29/11
bắt được: tên file trong DÒNG HƯỚNG DẪN và dòng ℹ️ advisory của shellcheck bị loại oan):
  * Chỉ đọc phần output của hook có dòng tiêu đề kết thúc bằng `Failed`. Hook `Passed`
    có verbose:true (tz-anchor/okf/hygiene) in cảnh báo nêu tên file KHÔNG bị chặn.
  * Chỉ DÒNG VI PHẠM: path phải đứng ĐẦU dòng (sau khoảng trắng + tối đa 1 dấu 🔴 ⛔ ❌ - ·)
    và theo ngay sau là ':' — đúng khuôn mọi gate in vi phạm (`🔴 f:ln:`, `- f: lý do`,
    `· f: …`, `f:ln: expr`). Dòng hướng dẫn nhắc tên file giữa câu KHÔNG khớp.
  * Bỏ dòng có ⚠ ⏭ ℹ (cảnh báo / bỏ qua / advisory không chặn).
  * Path khớp nếu bằng đúng path staged, hoặc `mike/<path>` (code_quality_gate/tz_anchor_gate
    in đường dẫn tương đối repo NGOÀI), hoặc `<MIKE_ROOT>/<path>`. Không khớp hậu tố chung.
  * `paths: a,b` của commit-collision gate KHÔNG khớp ⇒ không bao giờ gỡ file đang thuộc
    job LIVE khác ⇒ caller FAIL như cũ (đúng ý gate: chờ job kia xong).
  * Tên file chứa dấu cách không tách được ⇒ không trả ⇒ caller báo FAIL như cũ (fail loud).
In ra stdout mỗi dòng 1 path (đã dedupe, theo thứ tự staged). Không có ⇒ stdout rỗng, rc=0.
"""
import re
import sys

HEADER = re.compile(r"\.{3,}.*(Passed|Failed|Skipped)\s*$")
VIOLATION = re.compile(r"^\s*(?:(?:🔴|⛔|❌|-|·)\s+)?([^\s:,'\"()\[\]]+):")
SKIP_MARKERS = ("⚠", "⏭", "ℹ")
MIKE_ROOT = "/home/trido/thanhdt/WorkingClaude/mike"


def failed_sections(text):
    cur = None
    for line in text.splitlines():
        m = HEADER.search(line)
        if m:
            cur = m.group(1) == "Failed"
            continue
        if cur and not any(s in line for s in SKIP_MARKERS):
            yield line


def rejected(staged, text, root=MIKE_ROOT):
    named = set()
    for line in failed_sections(text):
        m = VIOLATION.match(line)
        if m:
            named.add(m.group(1))
    return [p for p in staged
            if p in named or ("mike/" + p) in named or (root.rstrip("/") + "/" + p) in named]


def main():
    with open(sys.argv[1], "rb") as fh:
        staged = [s.decode("utf-8", "surrogateescape") for s in fh.read().split(b"\0") if s]
    text = sys.stdin.read()
    for p in rejected(staged, text):
        print(p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
