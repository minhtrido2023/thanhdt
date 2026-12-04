---
kind: incident
date: 2026-12-05
topic: now-injection-probe-hook-attachment-format
title: "2026-12-05 — now_injection_selfcheck FAIL giả: Claude Code lưu [now:] của hook UserPromptSubmit thành attachment riêng, probe chỉ đọc text prompt"
owner: Mike
status: "fixed"
updated: 2026-12-05
---
# now_injection_selfcheck đỏ giả (3 topic)

status: fixed (weekly ops audit job `Mike_20261204_222225`). Không phải bug production — injection vẫn chạy đúng.

**Triệu chứng.** `bin/now_injection_selfcheck.sh` FAIL cả 3 topic, `NO_NOW` trên `63366965-...jsonl` (phiên Discord 03/12).

**Đo thật.** 5/5 prompt Discord trong file đều có bản ghi ngay sau
`{"type":"attachment","attachment":{"type":"hook_success","hookEvent":"UserPromptSubmit",...}}` chứa
`[now: 18:41 ICT · Thứ Năm 03/12/2026 ...]`, nhưng text prompt KHÔNG chứa `[now:` ⇒ bản Claude Code mới
lưu additionalContext thành attachment riêng thay vì ghép vào prompt. `bin/_now_injection_probe.py` chỉ
kiểm text prompt ⇒ đỏ giả.

**Fix.** Probe chấp nhận thêm attachment hook `UserPromptSubmit` chứa `[now:` nằm SAU prompt gần nhất
(reset khi gặp prompt mới). Verify chạy thật: file thật ⇒ OK rc=0; 3 transcript tổng hợp: attachment
trước prompt mới ⇒ NO_NOW rc=1, hook khác (SessionStart) ⇒ rc=1, định dạng cũ ([now:] trong prompt) ⇒ OK;
`now_injection_selfcheck.sh` 3/3 PASS rc=0.
