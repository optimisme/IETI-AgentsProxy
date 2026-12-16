#!/usr/bin/env bash
# usage: up.sh v144q|v143q|v142q — start that build on loopback 8007 with the test profile (production must be stopped)
set -uo pipefail
cd ~/docker
C=qwen4_35b_a3b_tensorfold_144_cuda
TENSORFOLD_NATIVE_VOLUME=ieti-native117-$1-build docker compose -f models/qwen4-35b-a3b-tensorfold-144-nvfp4-128gb.yml up -d --force-recreate 2>&1 | tail -1
for i in $(seq 1 120); do
  curl -sf localhost:8007/health > /dev/null && { echo "ready after $((i*5))s"; docker logs $C 2>&1 | grep -iE "tensorfold-native|streams at once|error" | head; exit 0; }
  docker inspect -f "{{.State.Running}}" $C | grep -q true || { docker logs --tail 40 $C 2>&1; exit 1; }
  sleep 5
done
exit 1
