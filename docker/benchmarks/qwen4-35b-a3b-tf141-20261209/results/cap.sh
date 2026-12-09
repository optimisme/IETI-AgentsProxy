#!/usr/bin/env bash
URL=$1; TAG=$2; OUT=$HOME/recipes/qwen4-tf141-20261209/$TAG; mkdir -p "$OUT"; cd ~/docker/benchmarks
{ echo "== capacity $TAG $(date -Is)"; PROBE_CAPACITY_TOKENS=74000 PROBE_MIN_FREE_GIB=3 python3 -u tensorfold-zig-117-20261027/zig_probe.py capacity --base "$URL" --out "$OUT/capacity" --tag "$TAG" 2>&1 | tail -40; echo "== done $(date -Is)"; free -g | sed -n 2p; } > "$OUT/log.txt" 2>&1
