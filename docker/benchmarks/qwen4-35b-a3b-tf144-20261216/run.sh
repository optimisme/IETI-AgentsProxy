#!/usr/bin/env bash
# usage: run.sh URL TAG CONTAINER — the 13 December sweep unchanged, then cold prompts, capacity and memory growth
set -uo pipefail
URL=$1; TAG=$2; C=$3; B=$HOME/docker/benchmarks; H=$HOME/recipes/qwen4-tf144-20261216
OUT=$H/$TAG; mkdir -p "$OUT"; cd "$B"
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
echo "== cold $(date -Is)"
for s in 9101 9102; do python3 tensorfold-zig-117-20261027/cold_one.py "$URL" $s 74000; done
echo "== growth $(date -Is)"
python3 "$H/growth.py" "$URL" "$C" "$OUT/growth.json"
echo "== capacity $(date -Is)"
PROBE_CAPACITY_TOKENS=74000 PROBE_MIN_FREE_GIB=3 python3 -u tensorfold-zig-117-20261027/zig_probe.py capacity --base "$URL" --out "$OUT/capacity" --tag "$TAG" 2>&1 | tail -40
echo "== done $(date -Is)"; free -g | sed -n 2p
} > "$OUT/log.txt" 2>&1
docker logs "$C" > "$OUT/server.log" 2>&1
