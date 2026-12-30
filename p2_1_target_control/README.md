# P2.1: is the effect specific to the target word?

**Status 2026-12-30: run once under the locked [rules](RULES.md). Verdict: undecided.** Provisional until the human label check.

## Results: Qwen2.5-7B-Instruct

Mean of 經濟 and 交通, layers 10 to 18. All checks passed.

| Condition | AUROC | Target minus this | 經濟 | 交通 | Reading |
|---|---:|---:|---:|---:|---|
| target | 0.96 [0.92, 0.98] | | | | |
| unrelated (父母, 森林, 房屋) | 0.93 [0.89, 0.96] | +0.03 [−0.00, 0.06] | +0.00 | +0.05 | Unclear |
| pre (nothing added) | 0.92 [0.88, 0.95] | +0.04 [0.01, 0.07] | +0.03 | +0.05 | Unclear |
| neutral (某某, □) | 0.87 [0.82, 0.92] | +0.08 [0.04, 0.13] | +0.03 | +0.14 | Higher |

- **Most of what P2 found is about the preceding text, not the word.** The model separates the two kinds of passage before the word appears (0.92), and about as well when the word is swapped for 父母, 森林 or 房屋 (0.93).
- **經濟: no sign of a word-specific effect** (0.99 with the word and 0.99 with an unrelated word; difference 0.00 [−0.01, 0.01]). At this ceiling the test could not have shown a gain.
- **交通: a hint only** (+0.05 [−0.00, 0.11] over unrelated words). 發明, reported separately, +0.04 [0.01, 0.07], but its two tokens are not matched by the replacements.
- Placeholders do worse than real words, so they are not a neutral control: beating them alone does not show that the word matters.
- The 142 rows not used in version 1, and the rows without an earlier occurrence of the word, give the same picture.

**Consequence:** P2 shows that the model represents which kind of passage it is reading. It does not show that the old and modern senses of the word are kept apart.

`extract.py` and `nchc.sh` save hidden states on NCHC (about 440 MB, ignored by git). `probe.py` trains the probes, reusing the P2 code. `summary.py` applies the rules. `test_fake.py` checks known-answer cases on invented data.

**Run:** on NCHC, `sbatch nchc.sh` in this folder. Copy `vectors/Qwen2.5-7B-Instruct.npz` to `vectors/` here on rainbow, then:

```bash
PY=/home/weiling0318/envs/tte-pilot/bin/python; M=Qwen2.5-7B-Instruct; mkdir -p results
nice $PY probe.py vectors/$M.npz --out results/$M --procs 16
$PY summary.py results/$M --p2 ../p2_probe/results/$M | tee results/${M}_summary.txt
```
