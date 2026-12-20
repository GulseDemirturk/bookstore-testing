#!/usr/bin/env bash
# Runs the flaky and the repaired demo 10 times each with different test orders.
# Usage (from the repository root): bash flaky_demo/run_flaky_demo.sh
PY=${PYTHON:-python}
for file in test_flaky_before.py test_flaky_after.py; do
  echo "=== $file"
  for seed in 1 2 3 4 5 6 7 8 9 10; do
    out=$(FLAKY_SEED=$seed $PY -m pytest -q -p no:cacheprovider "flaky_demo/$file" 2>&1)
    order=$(FLAKY_SEED=$seed $PY -m pytest -q -p no:cacheprovider --collect-only "flaky_demo/$file" 2>/dev/null | grep '::' | sed 's/.*:://' | tr '\n' ' ')
    echo "run $seed | order: $order| $(echo "$out" | tail -1)"
  done
done
