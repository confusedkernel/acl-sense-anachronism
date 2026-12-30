#!/bin/bash
#SBATCH --job-name=mc-setup-smoke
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
# Downloads Qwen2.5-7B-Instruct and runs 6 items. Submit from this folder: sbatch nchc_setup_smoke.sh
set -e
source /work/tyleryeh47/venvs/t2/bin/activate
export HF_HUB_CACHE=/work/tyleryeh47/hf-models
mkdir -p "$HF_HUB_CACHE"
nvidia-smi --query-gpu=name,memory.total --format=csv
python -c "import torch, transformers; print('cuda', torch.cuda.is_available(), torch.__version__, transformers.__version__); assert torch.cuda.is_available()"
python -c "from huggingface_hub import snapshot_download; print(snapshot_download('Qwen/Qwen2.5-7B-Instruct'))"
export HF_HUB_OFFLINE=1
rm -f /work/tyleryeh47/slurm_logs/smoke_7b.tsv
python mc_test.py --model Qwen/Qwen2.5-7B-Instruct --limit 6 --out /work/tyleryeh47/slurm_logs/smoke_7b.tsv
awk -F"\t" 'NR>1{n++; s+=$6; if($6<m||m=="")m=$6} END{print "rows",n,"mean letter_mass",s/n,"min",m}' /work/tyleryeh47/slurm_logs/smoke_7b.tsv
