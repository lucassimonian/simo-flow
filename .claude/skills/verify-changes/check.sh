#!/usr/bin/env bash
# Every gate simo-flow's CI runs, in the same order, with the real output kept.
# Exit 0 only if all four pass. Never "looks fine" — the output is the evidence.
#
# Deliberately a flat script rather than a runner class: four gates in one
# file, where a framework would be more code than the thing it runs.
set -uo pipefail
cd "$(dirname "$0")/../../.." || exit 2

# Shells started by hooks do not source the rustup profile.
[ -d "$HOME/.cargo/bin" ] && PATH="$HOME/.cargo/bin:$PATH"

pass=0; fail=0
run_gate () {
  local name="$1"; shift
  local out status
  out=$("$@" 2>&1); status=$?
  if [ $status -eq 0 ]; then
    printf '\n✅ %s\n   %s\n' "$name" "$(echo "$out" | grep -v '^[[:space:]]*$' | tail -1)"
    pass=$((pass+1))
  else
    printf '\n❌ %s (exit %d)\n%s\n' "$name" "$status" "$(echo "$out" | grep -v '^[[:space:]]*$' | tail -25)"
    fail=$((fail+1))
  fi
}

echo "verify-changes — simo-flow"
echo "rust: $(rustc --version 2>&1)   bun: $(bun --version 2>&1)"

# Same order as CI: the fast frontend gates first, the slow Rust compile last.
run_gate "lint (eslint)"        bun run lint
run_gate "frontend build"       bun run build
run_gate "tests (cargo test)"   cargo test --manifest-path src-tauri/Cargo.toml
# Not -D warnings yet: the inherited engine code has 9 clippy warnings
# (model.rs, visualizer.rs, clipboard.rs). Clear them, then tighten this.
run_gate "clippy"               cargo clippy --manifest-path src-tauri/Cargo.toml

printf '\n── %d passed, %d failed ──\n' "$pass" "$fail"
[ "$fail" -eq 0 ] || exit 1
