#!/usr/bin/env bash
# (re)start Qwen4-35B-A3B TFQ5 on stock TensorFold 1.4.2 at loopback 8007; env passes through to the profile.
set -uo pipefail
cd ~/docker
C=qwen4_35b_a3b_tensorfold_142_tfq5_cuda
docker compose -f models/qwen4-35b-a3b-tensorfold-142-tfq5-128gb.yml up -d --force-recreate 2>&1 | tail -1
for i in $(seq 1 120); do
  curl -sf localhost:${TENSORFOLD_BIND_PORT:-8007}/health > /dev/null && { echo "ready after $((i*5))s"; exit 0; }
  docker inspect -f "{{.State.Running}}" $C | grep -q true || { docker logs --tail 40 $C 2>&1 | tee ~/recipes/qwen4-tf142-20261210/fail-$(date +%H%M%S).log; exit 1; }
  sleep 5
done
exit 1
