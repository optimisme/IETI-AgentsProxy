#!/usr/bin/env bash
# usage: sweep.sh URL TAG — decode at 1,2,4,8,16 streams (twice each, temp 0), 1 and 4 streams at temp 0.1, then agent 16x8
set -uo pipefail
URL=$1; TAG=$2; B=$HOME/docker/benchmarks
OUT=$HOME/recipes/drafter-20261210/$TAG; mkdir -p "$OUT"; cd "$B"
{
echo "== $TAG $(date -Is)"; free -g | sed -n 2p
python3 tensorfold-zig-117-20261027/decode_load.py "$URL" 16 200 > /dev/null
for n in 1 1 2 2 4 4 8 8 16 16; do python3 tensorfold-zig-117-20261027/decode_load.py "$URL" $n 800; done
echo "-- temp 0.1"
for n in 1 1 4 4; do TEMP=0.1 python3 tensorfold-zig-117-20261027/decode_load.py "$URL" $n 800; done
echo "== agent $(date -Is)"
( cd tensorfold-zig-114-parity-20261024 && python3 agent.py --url "$URL" --users 16 --turns 8 --tag py16-u16 --temperature 0.1 --top-p 0.95 --out "$OUT/agent" ) 2>&1 | tail -3
echo "== agent4 $(date -Is)"
( cd tensorfold-zig-114-parity-20261024 && python3 agent.py --url "$URL" --users 4 --turns 8 --tag py16-u4 --temperature 0.1 --top-p 0.95 --out "$OUT/agent4" ) 2>&1 | tail -3
echo "== done $(date -Is)"; free -g | sed -n 2p
} > "$OUT/log.txt" 2>&1
