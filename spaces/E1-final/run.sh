#!/usr/bin/env bash
# Entry point for the C-GRPO reproduction (arXiv 2611.05591, GSM8K, Qwen2.5-7B-Instruct, LoRA).
#
#   bash run.sh            free dry-run: validates every pre-registered pin, prints the plan and the projected
#                          cost; no Modal call, $0 (same as `bash run.sh plan`)
#   bash run.sh commands   print the Modal commands that reproduce each run (these spend money)
#   bash run.sh full       print the projected cost (from the runner's dry-run) and the exact Modal commands of the
#                          whole pipeline (prefetch, both training arms, both evaluations, the base-model evaluation
#                          and the verdict inside `--stage all`); runs nothing and costs $0
#   bash run.sh full --yes
#                          the same, then RUN those commands. This spends Modal GPU money (the runner's caps are the
#                          hard limit) and needs a Modal account (`modal setup`). RUN_ID=name picks the run id
#                          (default full1). One attached command on one workspace; if the client dies, run the same
#                          command again: --resume-enabled continues from the last checkpoint.
#   bash run.sh verdict RUN_DIR
#                          apply the pre-registered verdict rule (code/cgrpo-repro/verdict.py) to the result JSONs
#                          in RUN_DIR; see `python code/cgrpo-repro/verdict.py --help`
#
# Setup for the local part: python -m pip install -r code/requirements-local.txt
# The GPU image installs the exact pins of requirements.lock (Python 3.10, Linux x86_64).
set -euo pipefail
cd "$(dirname "$0")"
RUNNER=code/cgrpo-repro/repro_cgrpo.py

case "${1:-plan}" in
  plan)
    python "$RUNNER" --stage none
    ;;
  commands)
    cat <<'MODAL'
# Run id R names one reproduction seed; --workspace is only a label recorded in the result JSON.
# Hardware: 1x H100 (Modal). The training arms run detached, each on its own Modal workspace.
modal run code/cgrpo-repro/repro_cgrpo.py --stage prefetch    --confirm-gpu-cost --run-id R --workspace W1
modal run --detach code/cgrpo-repro/repro_cgrpo.py --stage train-cgrpo --confirm-gpu-cost --run-id R
modal run --detach code/cgrpo-repro/repro_cgrpo.py --stage train-g32   --confirm-gpu-cost --run-id R
modal run code/cgrpo-repro/repro_cgrpo.py --stage eval-cgrpo  --confirm-gpu-cost --run-id R --eval-rung a
modal run code/cgrpo-repro/repro_cgrpo.py --stage eval-g32    --confirm-gpu-cost --run-id R --eval-rung a
modal run code/cgrpo-repro/repro_cgrpo.py --stage eval-base   --confirm-gpu-cost --run-id R --eval-rung a
# Pull the result JSONs of an arm from its workspace's Volume (CPU only), then the verdict:
modal run code/cgrpo-repro/repro_cgrpo.py --stage fetch-cgrpo --confirm-gpu-cost --run-id R
modal run code/cgrpo-repro/repro_cgrpo.py --stage fetch-g32   --confirm-gpu-cost --run-id R
python code/cgrpo-repro/repro_cgrpo.py --stage verdict --run-id R
# Whole pipeline as a cheap smoke test (about two training steps per arm):
modal run code/cgrpo-repro/repro_cgrpo.py --stage all --smoke --confirm-gpu-cost --run-id smoke1
MODAL
    ;;
  full)
    shift
    YES=0
    case "${1:-}" in
      "") ;;
      --yes) YES=1 ;;
      *) echo "usage: bash run.sh full [--yes]" >&2; exit 2 ;;
    esac
    RUN_ID="${RUN_ID:-full1}"
    case "$RUN_ID" in
      *[!A-Za-z0-9_-]*|"") echo "RUN_ID must be letters, digits, - and _ only" >&2; exit 2 ;;
    esac
    echo "== Cost estimate (runner dry-run, no Modal call) =="
    python "$RUNNER" --stage none
    echo
    echo "The 'projected GPU spend' line scales the paper's GPU hours by the ledger rate; the summed caps are the"
    echo "hard limits. The run ledger of our own runs is on the results page (cost per verdict)."
    echo
    FULL_CMDS=(
      "modal run $RUNNER --stage all --confirm-gpu-cost --run-id $RUN_ID --workspace W1 --seed 0 --resume-enabled --eval-rung a"
      "modal run $RUNNER --stage eval-base --confirm-gpu-cost --run-id $RUN_ID --workspace W1 --seed 0 --eval-rung a"
    )
    echo "== Full pipeline commands (run id $RUN_ID) =="
    for c in "${FULL_CMDS[@]}"; do echo "  $c"; done
    if [ "$YES" = 1 ]; then
      echo
      echo "== Running (--yes) =="
      for c in "${FULL_CMDS[@]}"; do
        echo "+ $c"
        $c
      done
    else
      echo
      echo "Nothing was run. Add --yes to run the commands above: bash run.sh full --yes"
    fi
    ;;
  verdict)
    shift
    python code/cgrpo-repro/verdict.py "$@"
    ;;
  *)
    echo "usage: bash run.sh [plan|commands|full [--yes]|verdict RUN_DIR]" >&2
    exit 2
    ;;
esac
