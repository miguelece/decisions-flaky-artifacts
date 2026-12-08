#!/bin/bash
# GPU guard's outer line (2026-10-27; scripts/kev_run_4bit.py docstring "GPU guard"): kill a GPU job before the card's
# memory runs out. Past it, WSL's GPU path spills into shared system memory, and three such episodes crashed Windows.
# kev_run_4bit.py's in-process ceiling should keep usage well below the limit; this catches what the ceiling cannot
# see (memory outside PyTorch's allocator, another process on the card). It polls nvidia-smi every second and, when the
# card's used memory passes LIMIT_MIB, kills PID and its children and exits 1. It exits 0 when PID ends.
#
#     bash scripts/gpu_watchdog.sh <pid> [limit_mib] [log]      # limit: the card's total less 400 MiB by default
PID=$1
TOTAL=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits | head -1)
LIMIT=${2:-$(( TOTAL - 400 ))}
LOG=${3:-/dev/stderr}
while kill -0 "$PID" 2>/dev/null; do
  USED=$(nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits | head -1)
  if [ -n "$USED" ] && [ "$USED" -gt "$LIMIT" ]; then
    echo "$(date -Is) gpu_watchdog: ${USED} MiB used > ${LIMIT} MiB limit (of ${TOTAL}); killing ${PID}" >> "$LOG"
    pkill -9 -P "$PID"; kill -9 "$PID"
    exit 1
  fi
  sleep 1
done
exit 0
