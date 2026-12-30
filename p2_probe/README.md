# P2 pilot: is the sense in the hidden states?

**Status 2026-12-30: run once under the locked [rules](RULES.md). Provisional until the human label check.**

## Results: Qwen2.5-7B-Instruct

| Place | Probe AUROC | Strongest baseline | Gain | Verdict |
|---|---:|---:|---:|---|
| **target** (left context only) | 0.96 [0.92, 0.98] | 0.87 (tfidf) | +0.09 [0.02, 0.15] | **Sense decodable beyond surface clues** |
| end | 0.74 [0.68, 0.81] | 0.88 (tfidf) | −0.14 [−0.21, −0.07] | Undecided |

Mean of 經濟 and 交通, layers 10 to 18. Target per word: 經濟 0.99 (gain +0.11), 交通 0.92 (+0.05); 發明, reported separately, 1.00. Both checks passed (layer 0 exactly 0.50; shuffled labels 0.49 and 0.51).

- **High decodability is robust; the gain over the baselines is less secure.** Vocabulary alone reaches 0.87. The gain is clear for 經濟 (+0.11 [0.03, 0.16]) but not for 交通 alone (+0.05 [−0.04, 0.16]).
- **On the 142 rows not used in version 1** the probe still gives 0.96, but the gain is +0.06 [−0.004, 0.135], so it would not have passed. Leaving out rows where the word already appears in the left context changes little (+0.10 [0.02, 0.16]). Both checks are post hoc, from the saved held-out scores (`posthoc_subsets.py`).
- **Mostly not specific to the word:** [P2.1](../p2_1_target_control/README.md) gets 0.93 with an unrelated word in its place and 0.92 with nothing there. Read this result as decoding the kind of passage, not the word's sense.
- **End is weaker than the baselines.** The reason was not tested. The passages are cut mid-sentence, so the last token may mostly describe its own neighbourhood.
- **P3: no sign that the model knows more than it answers.** Its own multiple-choice score ranks the main rows about as well (0.93) as the probe on the same prompt (0.94; difference 0.01 [−0.03, 0.04]). On its 27 wrong rows the `mc_target` probe gets 20 right, tfidf also 20, emb 18, and its own score with a new cutoff 12. The rules needed the probe to beat all three.

**Post hoc, after seeing the result** (`posthoc_neighbours.py`, changes no verdict): the sense is already decodable after layer 1 (0.91), so we checked whether the characters just before the word explain it. They do not: the last 2 to 16 characters give 0.62 to 0.72, and adding them to the 64-character tfidf gives 0.85.

| File | What |
|---|---|
| `RULES.md` | Metric, thresholds, baselines |
| `extract.py`, `nchc.sh` | Save hidden states (GPU, NCHC). Never sees the labels |
| `probe.py` | Train probes and baselines (CPU) |
| `summary.py` | Apply the rules |
| `results/` | Summary, held-out scores, label shuffles, post hoc check |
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
