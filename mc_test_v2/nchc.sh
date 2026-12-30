#!/bin/bash
#SBATCH --job-name=mc-sense-v2
#SBATCH --account=MST114552
#SBATCH --partition=8gpus
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --gpus-per-node=1
#SBATCH --mem=48G
#SBATCH --time=01:00:00
#SBATCH --output=/work/tyleryeh47/slurm_logs/%x-%j.out
# Submit from this folder: sbatch nchc.sh     Downloads Yi-1.5-9B-Chat (about 18 GB) the first time.
set -e
source /work/tyleryeh47/venvs/t2/bin/activate
export HF_HUB_CACHE=${HF_HUB_CACHE:-/work/tyleryeh47/hf-models}
python -c "import torch; assert torch.cuda.is_available(), 'no GPU'"
mkdir -p results
for m in Qwen/Qwen2.5-1.5B-Instruct Qwen/Qwen2.5-7B-Instruct 01-ai/Yi-1.5-9B-Chat; do
  python -c "import sys; from huggingface_hub import snapshot_download; snapshot_download(sys.argv[1], allow_patterns=['*.json','*.safetensors','*.model','*.txt'])" "$m"
  out=results/$(basename "$m").tsv
  [ -e "$out" ] || HF_HUB_OFFLINE=1 python run.py --model "$m" --out "$out"
  python summary.py "$out" > "${out%.tsv}_summary.txt"
  echo "$m"; grep RESULT "${out%.tsv}_summary.txt"
done
