# P2 pilot: is the sense in the hidden states?

**Status 2026-12-30: rules locked, nothing has been run on real passages yet.** Read [RULES.md](RULES.md) first.

| File | What |
|---|---|
| `RULES.md` | Metric, thresholds, baselines |
| `extract.py`, `nchc.sh` | Save hidden states (GPU, NCHC). Never sees the labels |
| `probe.py` | Train probes and baselines (CPU) |
| `summary.py` | Apply the rules |
| `groups.tsv`, `make_groups.py` | Which passages must stay in the same fold |
| `test_fake.py`, `test_extract.py` | Checks on invented data |

**Run:**

1. NCHC, in this folder: `sbatch nchc.sh`. It writes `vectors/Qwen2.5-7B-Instruct.npz` (about 360 MB, ignored by git).
2. Copy that file to `p2_probe/vectors/` on rainbow.
3. rainbow, in this folder:

```bash
PY=/home/weiling0318/envs/tte-pilot/bin/python; M=Qwen2.5-7B-Instruct; mkdir -p results
nice $PY probe.py vectors/$M.npz --out results/$M --procs 16
$PY summary.py results/$M ../mc_test_v2/results/$M.tsv | tee results/${M}_summary.txt
```

`probe.py` takes about 5 minutes with 16 processes.

After the human check, rebuild `../mc_test_v2/labels.tsv` and repeat step 3. The vectors stay the same.
