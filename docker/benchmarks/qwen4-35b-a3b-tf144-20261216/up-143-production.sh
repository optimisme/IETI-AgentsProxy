#!/usr/bin/env bash
# (re)start Qwen4-35B-A3B on stock TensorFold 1.4.3. Production: TENSORFOLD_BIND_ADDRESS=0.0.0.0 TENSORFOLD_BIND_PORT=8000
# TENSORFOLD_RESTART=unless-stopped bash up.sh ; without them, loopback 8007. Stop the other model container first.
set -uo pipefail
cd ~/docker
C=qwen4_35b_a3b_tensorfold_143_cuda
docker compose -f models/qwen4-35b-a3b-tensorfold-143-nvfp4-128gb.yml up -d --force-recreate 2>&1 | tail -1
for i in $(seq 1 120); do
  curl -sf localhost:${TENSORFOLD_BIND_PORT:-8007}/health > /dev/null && { echo "ready after $((i*5))s"; exit 0; }
  docker inspect -f "{{.State.Running}}" $C | grep -q true || { docker logs --tail 40 $C 2>&1; exit 1; }
  sleep 5
done
exit 1
