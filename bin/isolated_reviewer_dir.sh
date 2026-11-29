#!/usr/bin/env bash
# isolated_reviewer_dir.sh — ensure & print an isolated CWD OUTSIDE WorkingClaude/
# so stateless reviewers/subagents do not auto-load WorkingClaude/CLAUDE.md (14.2KB).
# Atomically mirrors mike/agents/_reviewers/CLAUDE.md into the external dir.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SRC="$ROOT/agents/_reviewers/CLAUDE.md"
ISO_DIR="${MIKE_ISOLATED_REV_DIR:-${XDG_CACHE_HOME:-$HOME/.cache}/mike_isolated_rev}"
mkdir -p "$ISO_DIR"
if [ -f "$SRC" ]; then
  DST="$ISO_DIR/CLAUDE.md"
  if [ ! -f "$DST" ] || ! cmp -s "$SRC" "$DST"; then
    _tmp="$(mktemp "$ISO_DIR/.CLAUDE.md.XXXXXX")"
    cp "$SRC" "$_tmp" && mv -f "$_tmp" "$DST"
  fi
fi
printf '%s\n' "$ISO_DIR"
