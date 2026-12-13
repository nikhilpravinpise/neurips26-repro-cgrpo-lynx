#!/usr/bin/env bash
# Entry point for the LYNX reproduction (arXiv 2512.05325: LYNX token savings vs CoT and DEER on GSM8K).
#
#   bash run.sh            free dry-run: validates the pre-registered pins, prints the plan and the projected cost;
#                          no Modal call, $0 (same as `bash run.sh plan`)
#   bash run.sh verdict    recomputes the pre-registered verdict from the saved per-item results in data/ ($0)
#   bash run.sh commands   print the Modal commands that reproduce the run (these spend money)
#
# Setup for the local part: python -m pip install -r code/requirements-dev.txt
# The GPU images install the exact pins of code/lynx-repro/requirements/lynx.lock.txt (every LYNX stage) and
# deer.lock.txt (the DEER baseline); uv.lock and deer-env/uv.lock are the same pins with sha256 hashes.
set -euo pipefail
cd "$(dirname "$0")"
RUNNER=code/lynx-repro/repro_lynx.py

case "${1:-plan}" in
  plan)
    python "$RUNNER" --stage none
    ;;
  verdict)
    python code/lynx-repro/verdict.py data/per_item.json
    ;;
  commands)
    cat <<'MODAL'
# Hardware: 1x A100-80GB (Modal). --workspace is only a label recorded in the run's results.
# Smoke run of the whole pipeline (spends GPU money, capped, never a verdict input):
python code/lynx-repro/repro_lynx.py --stage all --smoke --confirm-gpu-cost --run-id smoke1 --workspace W1
# The minimal run (what produced the verdict on the results page):
python code/lynx-repro/repro_lynx.py --stage all --subset minimal --confirm-gpu-cost --run-id lynx-minimal-seed0 --workspace W2 --seed 0
MODAL
    ;;
  *)
    echo "usage: bash run.sh [plan|verdict|commands]" >&2
    exit 2
    ;;
esac
