---
name: dispatch-routing
description: Use EVERY time before calling bin/dispatch.sh, Agent(subagent_type=...), verify_finding.sh or arch-reviewer — and again when re-dispatching after an arch-review/verifier NEEDS_CHANGES verdict. Picks model and effort by task difficulty (read-only checkable lookups = Haiku; everyday work = Sonnet medium; hard work = Opus medium; adversarial review / money path / new design = Opus high, review the WHOLE thing then fix once) and applies the round-3 circuit-breaker that stops multi-round polish chains. Born from the 2026-10-02 token-cost audit (lag-exit 6 rounds, ATC UPCOM 4 rounds, ~2.6k Taylor turns in one day).
---

# Dispatch routing — chọn model/effort theo ĐỘ KHÓ, cắt vòng polish

Luật đầy đủ + lịch sử: `kb/mike_model_routing.md` (đọc khi cần chi tiết provider/drift/effort).
Skill này là checklist 1 phút TRƯỚC mỗi dispatch. `dispatch.sh` cũng tự in nhắc stderr
(`bin/dispatch_loop_hint.py`) khi thấy vòng ≥3 — thấy nhắc đó thì đọc lại mục 3.

## 1. Provider: mặc định `claude`. Mafee/DollarBill/Mike CHỈ `claude`.
- **`--provider antigravity`** (Gemini 4, bật 2026-11-27; mặc định `gemini-4-hydrogen-medium`): ưu tiên offload cho đọc BCTC/tài liệu DD lớn, research read-only, phản biện chéo họ model (`second_opinion.sh --provider antigravity`), scan đọc nhiều file. Chặn cứng `DollarBill`/`Mafee`/`Mike`. Hết quota tự fallback `claude`.
- `opencode`: `second_opinion.sh` hoặc khi user chỉ định. Chính sách `codex` 2026-08-16 giữ nguyên (xem `kb/mike_model_routing.md`).

## 1b. Bốn tầng đời 5.5 (CHỐT CHÍNH THỨC 2026-11-27 — `opus` mặc định `medium`)
| Tầng | Cờ | Việc |
|---|---|---|
| **0 Haiku** | `bin/run_subagent.sh --model haiku` hoặc `Agent(subagent_type="fleet-scout")` | CHỈ ĐỌC + ngắn (<30 lượt) + kiểm được: trạng thái job/session, phân loại log/bus, smoke test, tra KB. KHÔNG: ghi code/KB, query BQ, phản biện |
| **1 Sonnet** | omit (= sonnet 5.5, `medium`) | Báo cáo ngày/tuần/tháng, plan T+1, data-ops, query BQ, sửa đã biết đúng chỗ, vòng 2 áp `required_change`, **DD Phase 1 / đóng gói** (thu BCTC, rebuild REV theo khuôn, đóng gói investor report/HTML/PDF), cron `wags_autofix` (phần điều phối) / `selfcheck_red_owner_sweep` / `paper_checkpoint_escalation` |
| **2 Opus medium** | `--model opus` (mặc định `medium`, trần 80) | Việc khó: DD Phase 2 (giả định mô hình mới chưa có template), lỗi chưa rõ nguyên nhân, thiết kế MỚI, `ops_autofix.sh`, `kb_nightly` ctxbloat |
| **2+ Opus high** | `--model opus --effort high` | Phản biện độc lập (`verify_finding.sh`, `dd_skeptic_run.py`, `dd_blind_valuer_run.py`, `arch-reviewer`), chạm tiền/cổng an toàn, review toàn nhánh (Chế độ B) |
Không chắc → tầng 1. **CẤM dùng `fable` cho subagent review/audit thường.**
**Cô lập subagent (bắt buộc):** `arch-reviewer`, `quant-skeptic`, `fundamental-skeptic`, search/audit KHÔNG gọi `Agent()` thô từ phiên Mike chính (sẽ kế thừa 54–83K context/MCP/skills) — phải gọi qua `bin/verify_finding.sh`, `bin/dd_skeptic_run.py`, `bin/dd_blind_valuer_run.py`, `bin/run_subagent.sh` (external isolated CWD + `--strict-mcp-config --disable-slash-commands`).
Native agent frontmatter: `fleet-scout`=haiku; `bq-analyst`/`corp-scanner`/`data-ops`/`memo-optimizer`/`livermore`/`risk-auditor`/`legal-vn`=sonnet; `quant-skeptic`/`fundamental-skeptic`/`macro-strategist`/`arch-reviewer`/`code-reviewer`=opus. `ops_autofix.sh` GIỮ Opus/medium.

## 2. Phân loại ĐỘ KHÓ (user chỉ đạo 2026-10-02)
| Chế độ | Dấu hiệu | Dispatch |
|---|---|---|
| **A — NHẸ** | sửa text/docstring/message, fix code nhẹ đã biết đúng chỗ, bổ sung test cho mutation ĐÃ nêu tên, áp `required_change` reviewer đã liệt kê, revert phần thừa, đồng bộ config/registry, dọn worktree | `--model sonnet --effort medium` (hoặc omit) |
| **B — MỚI/KHÓ** | thiết kế chưa có template, bug chưa rõ nguyên nhân, chạm production/tiền/cổng an toàn, review lộ lỗi MỚI khác loại vòng trước | `--model opus`, làm MỘT LẦN: (1) review TOÀN BỘ diff/nhánh + liệt kê đủ lỗi & mutation sống (`--effort high`), (2) sửa hết trong 1 dispatch (medium; `high` nếu chạm tiền/cổng an toàn), (3) arch-review xác nhận 1 lần |
| Fable | chỉ LÊN KẾ HOẠCH việc cực khó, không implement; tối đa `high` | hiếm; không chắc → Opus |
Không chắc A hay B → tự hỏi: "lỗi lần này CÙNG loại với vòng trước và reviewer chỉ rõ file:dòng?" Có ⇒ A. Không/ngày càng nhiều ⇒ B.

## 3. Cầu chì vòng (áp khi dispatch lại sau NEEDS_CHANGES)
- **TRƯỚC VÒNG 2: review TOÀN BỘ nhánh MỘT lần** (user chốt 2026-10-07, retro Pattern A phương án a) — reviewer liệt kê trọn bộ lỗi + mutation còn sống; vòng 2 sửa hết trong 1 dispatch. Áp cho cả `dispatch.sh` LẪN `Agent()` (cầu chì code không đếm `Agent()` — luật này là chốt chặn duy nhất ở đường đó).
- Vòng 1-2 cùng nhánh: chế độ A nếu `required_change` đã cụ thể.
- **Vòng 3 mà arch-review VẪN trả phát hiện MỚI ⇒ DỪNG polish, chuyển chế độ B** (Opus high review toàn bộ, sửa một lượt). KHÔNG dispatch vòng 4 kiểu cũ.
- Vòng ≥4 cùng nhánh/agent trong 24h: `dispatch.sh` tự CHẶN (exit 7). User duyệt ⇒ `DISPATCH_ROUND_CAP_OVERRIDE=1 DISPATCH_ROUND_CAP_REASON="user duyệt <giờ>: <vì sao>" bin/dispatch.sh ...` (lý do BẮT BUỘC — thiếu ⇒ vẫn exit 7) (chỉ phiên tương tác; honour system). Bị chặn ngoài phiên tương tác ⇒ bus event `round-cap-blocked`.
- Vòng **test-only** quá 2 ⇒ HỎI USER trước khi tiếp, nêu rõ mutation còn sống.
- Dặn arch-reviewer ngay vòng đầu: "liệt kê TRỌN BỘ lỗi và mutation còn sống, không dừng ở lỗi đầu tiên".

## 4. Ghi nhớ khác
- Prompt dispatch qua heredoc (skill `dispatch-prompt-heredoc`).
- Redispatch sau timeout/hết turn: giữ model gốc, effort `medium` trừ khi việc THẬT SỰ khó.
- Đo lại hằng tuần: `python3 bin/spend_report.py --days 7`.
