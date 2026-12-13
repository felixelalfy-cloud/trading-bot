#!/bin/bash
# 13 Dec 2026: run every test listed in .github/workflows/tests.yml locally, 6 at a time; prints FAIL lines and a summary.
# Usage: bash tools/run_tests.sh   (needs: pip install alpaca-py pandas yfinance tabulate)
cd "$(dirname "$0")/.."
export BF_NOLOG=1
tests=$(grep -oE "tests/test_[a-z_0-9]+\.py" .github/workflows/tests.yml)
n=$(echo "$tests" | wc -l)
fails=$(echo "$tests" | xargs -P 6 -I{} sh -c 'timeout 300 python {} > /dev/null 2>&1 || echo "FAIL {}"')
echo "$fails" | grep FAIL || true
echo "tests: $n run, $(echo "$fails" | grep -c FAIL) failed"
