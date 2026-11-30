#!/bin/sh
# Model-check lanes.tla (T-8207): the real model must pass; each seeded mutant must fail on the invariant it targets.
# Exits non-zero if any check differs from its expectation. TLC is read from $TLA_JAR (default: the cached tla2tools.jar).
set -u
cd "$(dirname "$0")" || exit 2
JAR=${TLA_JAR:-/home/chase/.cache/tlc/tla2tools.jar}
if [ ! -s "$JAR" ]; then echo "✗ TLC jar not found: $JAR (set TLA_JAR)"; exit 2; fi
meta=$(mktemp -d) || exit 2
fail=0

# check NAME CFG EXPECT: EXPECT is "ok" for a clean run, else the TLC error line that must appear
check() {
  out=$(java -XX:+UseParallelGC -cp "$JAR" tlc2.TLC -workers auto -deadlock -metadir "$meta" -config "$2" lanes.tla 2>&1)
  rc=$?
  rm -f lanes_TTrace_*.tla lanes_TTrace_*.bin   # TLC writes a counterexample next to the spec
  if [ "$3" = ok ]; then
    # a clean run must have explored the model (TLC's state summary) and reported no error
    if [ $rc -eq 0 ] && printf '%s\n' "$out" | grep -q "states generated" \
         && printf '%s\n' "$out" | grep -q "No error has been found"; then
      echo "✓ $1: no error"
    else
      echo "✗ $1: $(printf '%s\n' "$out" | grep -m1 'Error')"; fail=1
    fi
  else
    if [ $rc -ne 0 ] && printf '%s\n' "$out" | grep -q "$3"; then
      echo "✓ $1: caught ($3)"
    else
      echo "✗ $1: expected '$3'"; fail=1
    fi
  fi
}

check lanes lanes.cfg ok
check lanes-nocrashrecovery lanes-nocrashrecovery.cfg "Temporal property NoLandedLost was violated"
check lanes-mut-unlocked lanes-mut-unlocked.cfg "Invariant CommitUnderTrainLock is violated"
check lanes-mut-cleanstopped lanes-mut-cleanstopped.cfg "Invariant NoLaneLost is violated"

rm -rf "$meta"
exit $fail
