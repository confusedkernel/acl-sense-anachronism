#!/bin/bash
#SBATCH --job-name=mc-sense
#SBATCH --account=CHANGE_ME
#SBATCH --partition=CHANGE_ME
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --gres=gpu:1
#SBATCH --time=01:00:00
#SBATCH --output=%x-%j.out
# Submit from this folder: sbatch nchc_mc.sh
# Load your Python environment here (torch, transformers). Download the models first, on a node with internet.
set -e
export HF_HUB_CACHE=${HF_HUB_CACHE:?set HF_HUB_CACHE to your model folder} HF_HUB_OFFLINE=1
mkdir -p results
for m in Qwen/Qwen2.5-1.5B-Instruct Qwen/Qwen2.5-7B-Instruct; do
  out=results/mc_$(basename "$m").tsv
  [ -e "$out" ] || python mc_test.py --model "$m" --out "$out"
  python mc_summary.py "$out" > "${out%.tsv}_summary.tsv"
  tail -1 "${out%.tsv}_summary.tsv"
done
