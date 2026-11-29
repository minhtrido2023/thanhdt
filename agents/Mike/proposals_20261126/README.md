# Đề xuất nâng cấp DD Skill & Fundamental Skeptic (26/11/2026)

> Trạng thái: **ĐÃ DUYỆT & ÁP DỤNG (26/11/2026)** sau khi Phase 1 (`dcf_vn_v4_dsrim_20261126`) đạt `quant-skeptic` Round 3 **`CONFIRMED`** (kết luận nghiên cứu `NO-GO`, không thay `r_i`/`V*` vào DD) và `phase1-diff-auditor` trả `APPROVE`. Bản gốc trước khi ghi đè được sao lưu tại [`backups_20261126/`](backups_20261126/).

## Danh sách file trong gói đề xuất

1. [fundamental-skeptic.md.proposed](fundamental-skeptic.md.proposed) & [fundamental-skeptic.md.diff](fundamental-skeptic.md.diff) (so với `agents_native/fundamental-skeptic.md` — hiện đang khớp 100% `~/.claude/agents/fundamental-skeptic.md`):
   - Tách `DD_GENERAL` thành 2 trục độc lập: `model_integrity` (`CONFIRMED` | `REFUTED`) và `disclosure_gap_tier` (`LOW` | `MEDIUM` | `HIGH` + `disclosure_gap_items[]`).
   - Giữ tương thích ngược trường `"verdict"`, `"checks.missing_items"`, `"checks.symmetry"`.
2. [due-diligence.SKILL.md.proposed](due-diligence.SKILL.md.proposed) & [due-diligence.SKILL.md.diff](due-diligence.SKILL.md.diff) (so với `~/.claude/skills/due-diligence/SKILL.md`):
   - Bước 5: điều phối định giá mù qua `bin/dd_blind_valuer_run.py` (`MIKE_SKIP=1` + `dd_blind_lint.py --mode valuation`) + kiểm đồng nhất kế toán `bin/dd_accounting_reconcile.py --strict` + hỗ trợ `holding_sotp` trong `kb/schemas/dd_assumptions_v1.json`.
   - Bước 7–8: phản biện 2 trục + gộp điều chỉnh Tier A/B trực tiếp vào `model.py` (cờ `center_adj_tier_a_up: true` cho mục Tier A đã xác minh).
   - Bước 10: tóm tắt đầu 3 Trụ cột + Catalyst (`V*`, Sàn cổ tức/tài sản, `V_mkt`+Reverse-DCF, Catalyst `accS/hi52`), đẩy `C4`/`D2`/`V_dài` FCFE/`E16 KHÔNG CHẮC` xuống log nội bộ.
   - Bổ sung Phễu DD 2 làn (Lane A/B) và cảnh báo tập trung ngành 8–10% NAV / nhóm ICB4.
   - Giữ nguyên `V1 = 13,5%` hiện hành (do nghiên cứu Phase 1 `dcf_vn_v4_dsrim_20261126` cho `DS-RIM + 4F r_i` kết luận `NO-GO`, đã được `quant-skeptic` Round 3 `CONFIRMED`); tách riêng bước duyệt Phase 3 cho `DD_ASSUMPTIONS_LINT_ENFORCE_FROM` và `LAG_DD_REQUIRE_CONFIRMED`.

## Đích áp dụng & Sao lưu (đã thực thi sau Round 3 `CONFIRMED`)

- Backup gốc tại `backups_20261126/`:
  - `claude_fundamental-skeptic.md.bak`
  - `agents_native_fundamental-skeptic.md.bak`
  - `claude_due-diligence_SKILL.md.bak`

```bash
cp /home/trido/thanhdt/WorkingClaude/mike/agents/Mike/proposals_20261126/fundamental-skeptic.md.proposed /home/trido/.claude/agents/fundamental-skeptic.md
cp /home/trido/thanhdt/WorkingClaude/mike/agents/Mike/proposals_20261126/fundamental-skeptic.md.proposed /home/trido/thanhdt/WorkingClaude/mike/agents_native/fundamental-skeptic.md
cp /home/trido/thanhdt/WorkingClaude/mike/agents/Mike/proposals_20261126/due-diligence.SKILL.md.proposed /home/trido/.claude/skills/due-diligence/SKILL.md
```
