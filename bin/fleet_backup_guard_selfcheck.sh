#!/usr/bin/env bash
# Selfcheck cho unstage_oversized() trong fleet_backup.sh (extract-and-test; sandbox mktemp -d).
# Chạy được dưới `env -u TZ`. Ca: new / modified-tracked / rename >limit, tên có dấu cách, file nhỏ.
set -uo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="$HERE/fleet_backup.sh"
fn="$(awk '/^unstage_oversized\(\) \{/{p=1} p{print} p&&/^\}/{exit}' "$SRC")"
[ -n "$fn" ] || { echo "FAIL không extract được unstage_oversized từ $SRC"; exit 1; }
eval "$fn"
export FLEET_BACKUP_MAX_BYTES=1000   # nhỏ để test nhanh; logic y hệt 95MB
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
git -C "$T" init -q && git -C "$T" config user.email t@t && git -C "$T" config user.name t
head -c 100 /dev/zero >"$T/tracked_small.bin"; head -c 100 /dev/zero >"$T/orig_big.bin"
git -C "$T" add -A && git -C "$T" commit -q -m init
# tracked-modified GREW past limit, new big, renamed big, name with spaces, small new
head -c 5000 /dev/zero >"$T/tracked_small.bin"
head -c 5000 /dev/zero >"$T/new_big.bin"
head -c 5000 /dev/zero >"$T/has space big.bin"
head -c 50 /dev/zero >"$T/small_new.txt"
git -C "$T" mv orig_big.bin renamed_big.bin && head -c 5000 /dev/zero >"$T/renamed_big.bin"
git -C "$T" add -A
out="$(unstage_oversized "$T")"
pass=0; fail=0
ck(){ if eval "$2"; then pass=$((pass+1)); echo "  ok   $1"; else fail=$((fail+1)); echo "  FAIL $1"; fi; }
staged="$(git -C "$T" diff --cached --name-status --no-renames)"
ck "new >limit unstaged"           '! grep -q "new_big.bin" <<<"$staged"'
ck "name with spaces unstaged"     '! grep -q "has space big.bin" <<<"$staged"'
ck "renamed big unstaged (A seen via --no-renames)" '! grep -q "renamed_big.bin" <<<"$staged"'
ck "tracked-modified NOT staged as deletion" '! grep -qE "^D\s+tracked_small.bin" <<<"$staged"'
ck "tracked-modified stays at HEAD version in index" 'git -C "$T" diff --cached --quiet -- tracked_small.bin'
ck "tracked-modified file still on disk"  '[ "$(stat -c %s "$T/tracked_small.bin")" = 5000 ]'
ck "big files still on disk"       '[ -f "$T/new_big.bin" ] && [ -f "$T/has space big.bin" ] && [ -f "$T/renamed_big.bin" ]'
ck "small file kept staged"        'grep -q "small_new.txt" <<<"$staged"'
ck "WARN lines emitted (>=3)"      '[ "$(grep -c "WARN: unstaged" <<<"$out")" -ge 3 ]'
# classifier của push stderr: tồn tại trong fleet_backup.sh
ck "GH001 classifier present"      'grep -q "GH001|large file" "$SRC"'
ck "auth classifier present"       'grep -q "authentication|401|403" "$SRC"'

# ---- commit_excluding_rejected() (2026-11-29, phương án A fleet-backup-blocked-by-shared-index-gate)
fn2="$(awk '/^commit_excluding_rejected\(\) \{/{p=1} p{print} p&&/^\}/{exit}' "$SRC")"
if [ -z "$fn2" ]; then fail=$((fail+1)); echo "  FAIL không extract được commit_excluding_rejected"; else
eval "$fn2"
export FLEET_BACKUP_REJECTED_PY="$HERE/precommit_rejected_paths.py"
R="$T/r2"; mkdir -p "$R"
git -C "$R" init -q && git -C "$R" config user.email t@t && git -C "$R" config user.name t
echo base >"$R/keep.txt"; git -C "$R" add -A && git -C "$R" commit -q -m init
# Hook giả, định dạng y output pre-commit thật (logs/backup.log 29/11): hook Failed liệt kê tối đa
# 2 vi phạm/lần (giả lập cắt 20 của hygiene gate), path ruff có tiền tố repo ngoài "mike/",
# hook Passed verbose nêu tên file KHÔNG bị chặn, dòng ⏭️ trong phần Failed phải bị bỏ qua.
cat >"$R/.git/hooks/pre-commit" <<'HOOK'
#!/usr/bin/env bash
staged="$(git diff --cached --name-only)"
bad="$(grep -E '\.csv$|^bad\.py$' <<<"$staged")"
[ -f "$PWD/.git/no_name_mode" ] && { echo "kb-hot-size....Failed"; echo "tong 40000 byte > 30000"; exit 1; }
echo "tz-anchor (verbose)........Passed"; echo "- hook id: tz"; echo "  ⚠️ warn.py: canh bao nhung khong chan"
[ -z "$bad" ] && exit 0
echo "ruff ratchet...........Failed"; echo "- hook id: code-quality-gate"; echo
grep -E '^bad\.py$' <<<"$bad" | sed 's#^#  🔴 mike/#; s#$#: ruff lỗi 1 (baseline 0)#'
echo "  ⏭️  skipme.py — loại trừ (R&D)"
echo "Chặn file rác (bin/repo_hygiene_gate.py)...........Failed"
grep '\.csv$' <<<"$bad" | head -2 | sed 's#^#  - #; s#$#: file .csv moi bi cam trong agents/#'
n=$(grep -c '\.csv$' <<<"$bad"); [ "$n" -gt 2 ] && echo "  ... va $((n-2)) muc khac"
echo "okf.........Passed"
exit 1
HOOK
chmod +x "$R/.git/hooks/pre-commit"
for i in 1 2 3 4 5; do echo x >"$R/r$i.csv"; done
echo x >"$R/bad.py"; echo ok >"$R/good.py"; echo w >"$R/warn.py"; echo s >"$R/skipme.py"
git -C "$R" add -A
out2="$(commit_excluding_rejected "$R" "t1")"; rc2=$?
ck "A: rc=0 (phần còn lại đã commit)"           '[ "$rc2" = 0 ]'
ck "A: good/warn/skipme vào commit"              'for f in good.py warn.py skipme.py; do git -C "$R" cat-file -e HEAD:$f || exit 1; done'
ck "A: 5 csv + bad.py KHÔNG vào commit"          '! git -C "$R" ls-tree -r --name-only HEAD | grep -qE "\.csv$|^bad\.py$"'
ck "A: báo EXCLUDED đủ 6 file, có tên"           '[ "$(grep -c "^   EXCLUDED: " <<<"$out2")" = 6 ] && grep -q "EXCLUDED: bad.py" <<<"$out2" && grep -q "EXCLUDED: r5.csv" <<<"$out2"'
ck "A: warn.py/skipme.py không bị loại nhầm"     '! grep -qE "EXCLUDED: (warn|skipme)\.py" <<<"$out2"'
ck "A: file bị loại vẫn trên đĩa, không staged"  '[ -f "$R/r1.csv" ] && [ -f "$R/bad.py" ] && git -C "$R" diff --cached --quiet'
ck "A: cổng không bị bỏ qua (commit thật có chạy hook)" '[ -x "$R/.git/hooks/pre-commit" ]'
# B: mọi file đều bị từ chối ⇒ rc=2, HEAD không đổi
h0="$(git -C "$R" rev-parse HEAD)"; git -C "$R" add -A
out3="$(commit_excluding_rejected "$R" "t2")"; rc3=$?
ck "B: tất cả bị từ chối ⇒ rc=2, HEAD không đổi" '[ "$rc3" = 2 ] && [ "$(git -C "$R" rev-parse HEAD)" = "$h0" ]'
# C: hook Failed không gọi tên file staged ⇒ rc=1, không loại gì, output cổng được in
touch "$R/.git/no_name_mode"; echo y >"$R/c.txt"; git -C "$R" add c.txt
out4="$(commit_excluding_rejected "$R" "t3")"; rc4=$?
ck "C: không gọi tên ⇒ rc=1 + in output cổng"    '[ "$rc4" = 1 ] && grep -q "tong 40000 byte" <<<"$out4" && ! grep -q EXCLUDED <<<"$out4"'
ck "C: file vẫn staged (không loại khi không có bằng chứng)" '! git -C "$R" diff --cached --quiet -- c.txt'
rm -f "$R/.git/no_name_mode"
# D: cổng cho qua ⇒ rc=0, không EXCLUDED
git -C "$R" reset -q; rm -f "$R"/*.csv "$R/bad.py"; git -C "$R" add c.txt
out5="$(commit_excluding_rejected "$R" "t4")"; rc5=$?
ck "D: sạch ⇒ rc=0, không EXCLUDED"              '[ "$rc5" = 0 ] && ! grep -q EXCLUDED <<<"$out5"'
fi

# ---- parser trên output THẬT (arch-review vòng 1 29/11: dòng hướng dẫn + ℹ️ advisory loại oan)
PR="$HERE/precommit_rejected_paths.py"; FX="$HERE/fixtures"
printf '%s\0' bin/innocent.sh bin/bad.sh bin/shellcheck_gate.sh agents/Taylor/live.py bin/jobs.sh \
  bin/leak.py kb/discord_channels.json kb/incidents/2026-08/2026-08-02-discord-channel-registry.md \
  bin/utc.sh kb/coding_guidelines.md bin/tz.py bin/warnonly.py bin/skipped_rnd.py bin/ruffbad.py \
  bin/ruff kb/passed_verbose.md bin/repo_commit_gate.sh >"$T/st1"
got="$(python3 "$PR" "$T/st1" <"$FX/fleet_backup_precommit_gates_formats.txt" | sort | tr '\n' ' ')"
ck "P1 khuôn thật mọi gate ⇒ CHỈ 5 thủ phạm (bad.sh leak.py utc.sh tz.py ruffbad.py)" \
   '[ "$got" = "bin/bad.sh bin/leak.py bin/ruffbad.py bin/tz.py bin/utc.sh " ]'
ck "P2 collision paths: KHÔNG gỡ file của job live (live.py, jobs.sh)" '! grep -qE "live.py|jobs.sh" <<<"$got"'
printf '%s\0' bin/dd_accounting_reconcile.py bin/dri_buy_gate_watch_selfcheck.py bin/ruff bin/tz_anchor_gate.py \
  bin/code_quality_gate.sh kb/code_quality_baseline.json bin/repo_hygiene_gate.py \
  agents/Taylor/research/dcf_vn_v4_dsrim_20261126/out/bt_v4_holdings_EW_f0.csv \
  agents/Taylor/research/dcf_vn_v4_dsrim_20261126/out/bt_v4_holdings_S1_R4F_only_L1_f1_seccap10.csv >"$T/st2"
got2="$(python3 "$PR" "$T/st2" <"$FX/fleet_backup_precommit_fail_20261129.txt" | sort | tr '\n' ' ')"
ck "P3 log thật 29/11 ⇒ 2 file ruff + 2 CSV, không bin/ruff/baseline/gate script" \
   '[ "$got2" = "agents/Taylor/research/dcf_vn_v4_dsrim_20261126/out/bt_v4_holdings_EW_f0.csv agents/Taylor/research/dcf_vn_v4_dsrim_20261126/out/bt_v4_holdings_S1_R4F_only_L1_f1_seccap10.csv bin/dd_accounting_reconcile.py bin/dri_buy_gate_watch_selfcheck.py " ]'
ck "P4 tin đỏ nói rõ ĐÃ GỠ khỏi index chung + phải git add lại" 'grep -q "ĐÃ GỠ khỏi index chung" "$SRC" && grep -q "git add lại" "$SRC"'
ck "P5 cảnh báo baseline ruff lệch khi loại bin/*.py" 'grep -q "code_quality_baseline.json trong khi có file bin/\*.py bị loại" "$SRC"'
echo; echo "$pass/$((pass+fail)) PASS"; [ "$fail" = 0 ]
