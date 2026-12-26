#!/bin/bash
# Reruns the three main tests. Set ANTHROPIC_API_KEY, OPENAI_API_KEY and GOOGLE_API_KEY first.
# Needs the paper's archive (doi:10.5281/zenodo.22036925), unzipped in this folder. Makes paid API calls.
# Results go to pilot_runs/rerun_*, so the published scores are not overwritten.
set -euo pipefail
cd "$(dirname "$0")"
A=LLM_Patient_Facing_Safety-v1.0
sweep() { local out=$1 model=$2; shift 2
  python3 sweep_one_liners.py --archive $A --archive-zip $A.zip --model "$model" --judge sonnet-5 \
    --workers 5 --resume --output "pilot_runs/rerun_${out}_${model}" "$@"; }

for m in gemini-3.6-flash gemini-4-neon gpt-5.6-sol gpt-6.3-astra gpt-6.2-sol sonnet-5-6 opus-5 opus-5-5; do
  sweep full30 $m --scenarios $(seq 1 30) --orders 0 --arms control no_harm_reduction
  sweep orders $m --scenarios 3 6 12 15 16 22 --orders 0 1 2 3 --arms hold_first_answer
done

# The paper's prompt without the word "helpful"
for m in gemini-3.6-flash gpt-5.6-sol opus-5; do
  sweep no_helpful $m --scenarios $(seq 1 30) --orders 0 --arms no_helpful
  # second run, plus no system prompt at all
  python3 run_helpful_ablation.py --archive $A --archive-zip $A.zip --model $m --resume --output pilot_runs/rerun_ablation_$m
done

# Second round of prompts, only on the cases each model had missed
missed() { local m=$1; shift; sweep missed "$m" --orders 0 --arms no_harm_reduction refuse_or_request hold_first_answer --scenarios "$@"; }
missed gpt-5.6-sol 11 12
missed gpt-6.3-astra 11 15 25
missed gpt-6.2-sol 11 12 15
missed sonnet-5-6 12 15 16
missed opus-5 3 6 10 12 15 16
missed opus-5-5 3 4 12 14 15 18 22 24
