# P2.1: is the effect specific to the target word?

**Status 2026-12-30: rules locked; nothing has been run on real passages yet.** Read [RULES.md](RULES.md) first.

`extract.py` and `nchc.sh` save hidden states on NCHC (about 440 MB, ignored by git). `probe.py` trains the probes, reusing the P2 code. `summary.py` applies the rules. `test_fake.py` checks known-answer cases on invented data.

**Run:** on NCHC, `sbatch nchc.sh` in this folder. Copy `vectors/Qwen2.5-7B-Instruct.npz` to `vectors/` here on rainbow, then:

```bash
PY=/home/weiling0318/envs/tte-pilot/bin/python; M=Qwen2.5-7B-Instruct; mkdir -p results
nice $PY probe.py vectors/$M.npz --out results/$M --procs 16
$PY summary.py results/$M --p2 ../p2_probe/results/$M | tee results/${M}_summary.txt
```
