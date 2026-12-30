#!/bin/bash
#SBATCH --job-name=p21-vectors
#SBATCH --account=MST114552
#SBATCH --partition=8gpus
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --gpus-per-node=1
#SBATCH --mem=48G
#SBATCH --time=00:40:00
#SBATCH --output=/work/tyleryeh47/slurm_logs/%x-%j.out
# Submit from this folder: sbatch nchc.sh     Only extracts vectors (about 440 MB, not for git). Probes run on CPU afterwards.
set -e
source /work/tyleryeh47/venvs/t2/bin/activate
set -a; source "${SLURM_SUBMIT_DIR:-.}/../.env"; set +a  # HF_TOKEN for logged-in downloads; never printed
export HF_HUB_CACHE=${HF_HUB_CACHE:-/tmp/tyleryeh47/hf-models}  # node-local, so about 15 GB downloads in each job
python -c "import torch; assert torch.cuda.is_available(), 'no GPU'"
m=Qwen/Qwen2.5-7B-Instruct
python -c "import sys; from huggingface_hub import snapshot_download; snapshot_download(sys.argv[1], allow_patterns=['*.json','*.safetensors','*.model','*.txt'])" $m
HF_HUB_OFFLINE=1 python extract.py --model $m --out vectors/$(basename $m).npz
sha256sum vectors/*.npz
