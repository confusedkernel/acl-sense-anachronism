#!/bin/bash
#SBATCH --job-name=v3-words
#SBATCH --account=MST114552
#SBATCH --partition=8gpus
#SBATCH --qos=normal
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=4
#SBATCH --gpus-per-node=1
#SBATCH --mem=48G
#SBATCH --time=02:00:00
#SBATCH --output=/work/tyleryeh47/slurm_logs/%x-%j.out
# Submit from this folder: sbatch nchc.sh     Multiple choice for four models, then the P2.3 vectors for Qwen 7B. Finished parts are skipped.
set -e
source /work/tyleryeh47/venvs/t2/bin/activate
set -a; source "${SLURM_SUBMIT_DIR:-.}/../.env"; set +a  # HF_TOKEN for logged-in downloads (Gemma is gated); never printed
export HF_HUB_CACHE=${HF_HUB_CACHE:-/tmp/tyleryeh47/hf-models}  # node-local /tmp: models download again in each job
python -c "import torch; assert torch.cuda.is_available(), 'no GPU'"
mkdir -p results
for m in Qwen/Qwen2.5-1.5B-Instruct Qwen/Qwen2.5-7B-Instruct 01-ai/Yi-1.5-9B-Chat google/gemma-3-12b-it; do
  python -c "import sys; from huggingface_hub import snapshot_download; snapshot_download(sys.argv[1], allow_patterns=['*.json','*.safetensors','*.model','*.txt'])" "$m"
  out=results/$(basename "$m").tsv
  [ -e "$out" ] || HF_HUB_OFFLINE=1 python run.py --model "$m" --out "$out"
  python summary.py "$out" > "${out%.tsv}_summary.txt"
  echo "$m"; grep RESULT "${out%.tsv}_summary.txt"
  if [ "$m" = Qwen/Qwen2.5-7B-Instruct ]; then      # P2.3 vectors, before Gemma so an access problem there cannot block them
    v=../p2_3_cross_word/vectors/Qwen2.5-7B-Instruct.npz
    [ -e "$v" ] || HF_HUB_OFFLINE=1 python ../p2_3_cross_word/extract.py --model "$m" --out "$v"
    sha256sum "$v"
  fi
done
