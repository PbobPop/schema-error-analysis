#!/usr/bin/env bash
# Runs every model through every dataset and condition. Safe to rerun: finished
# rows are skipped. Extra arguments are passed through (e.g. --max-rows 3).
set -euo pipefail
cd "$(dirname "$0")/../.."
mkdir -p logs
for model in google/gemma-3-4b-it meta-llama/Llama-3.1-8B-Instruct Qwen/Qwen3-8B mistralai/Mistral-7B-Instruct-v0.3; do
  name=$(basename "$model")
  echo "=== $model ==="
  python pipeline/scripts/run_review_experiments.py --model "$model" "$@" 2>&1 | tee -a "logs/review_${name}.log"
done
python pipeline/scripts/check_review_outputs.py "$@"
echo "ALL MODELS DONE"
