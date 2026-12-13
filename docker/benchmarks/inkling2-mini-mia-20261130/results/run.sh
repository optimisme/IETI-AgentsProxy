#!/usr/bin/env bash
# usage: run.sh URL TAG [BENCHDIR]  — short decode x3, one cold 74k prompt x2, agent 16x8, capacity 74k cold+2 returns
set -uo pipefail
URL=$1; TAG=$2; B=${3:-$HOME/docker/benchmarks}
OUT=$HOME/recipes/inkling-test-20261130/$TAG; mkdir -p "$OUT"; cd "$B"
{
echo "== $TAG $(date -Is) kernel $(uname -r)"; free -g | sed -n 2p
for i in 1 2 3; do python3 tensorfold-zig-117-20261027/decode_load.py "$URL" 16 800; done
python3 tensorfold-zig-117-20261027/cold_one.py "$URL" 9101 ${COLD_TOKENS:-74000}
python3 tensorfold-zig-117-20261027/cold_one.py "$URL" 9102 ${COLD_TOKENS:-74000}
echo "== agent $(date -Is)"
( cd tensorfold-zig-114-parity-20261024 && python3 agent.py --url "$URL" --users 16 --turns 8 --tag py16-u16 --temperature 0.1 --top-p 0.95 --out "$OUT/agent" ) 2>&1 | tail -30
echo "== capacity $(date -Is)"
PROBE_CAPACITY_TOKENS=${CAP_TOKENS:-74000} PROBE_MIN_FREE_GIB=3 python3 -u tensorfold-zig-117-20261027/zig_probe.py capacity --base "$URL" --out "$OUT/capacity" --tag "$TAG" 2>&1 | tail -40
echo "== done $(date -Is)"; free -g | sed -n 2p
} > "$OUT/log.txt" 2>&1
