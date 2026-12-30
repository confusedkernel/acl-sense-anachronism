# P2.3: cross-word transfer to new domains

**Status 2026-12-30: run on Qwen2.5-7B-Instruct under the [locked rules](RULES.md). Result: shared signal, stronger at the word.** Provisional until the human label check, which does not cover these words yet.

## Main result

A probe trained on 經濟 and 交通 separates old from modern uses of two words it never saw. AUROC, 95% intervals:

| Test word | Word itself | Unrelated word | Preceding text only | Vocabulary (tfidf) | Mean embedding |
|---|---|---|---|---|---|
| 選舉 | 0.90 [0.84, 0.95] | 0.80 [0.72, 0.87] | 0.73 [0.65, 0.80] | 0.83 [0.75, 0.90] | 0.77 [0.68, 0.85] |
| 物理 | 0.93 [0.86, 0.98] | 0.78 [0.67, 0.88] | 0.65 [0.52, 0.77] | 0.44 [0.29, 0.59] | 0.38 [0.24, 0.53] |
| **Mean** | **0.91 [0.87, 0.95]** | 0.79 [0.72, 0.85] | 0.69 [0.62, 0.76] | 0.63 [0.55, 0.72] | 0.58 [0.49, 0.66] |
| Word itself minus | | +0.12 [0.08, 0.17] | +0.22 [0.16, 0.29] | +0.28 [0.20, 0.36] | +0.34 [0.24, 0.42] |

All run checks passed. Reported only: 影響 0.82, 生產 0.92; leave one word out over six words, mean 0.88 against 0.77 at unrelated words. 3 of 602 passages were left out because of tokenization (S1194 to S1196, all 生產).

## What it does and does not show

- The model has an old/modern signal that carries over between words from different domains, and it is stronger at the word than at an unrelated word in the same place.
- Much of the signal is still there at an unrelated word (0.79), so part of it is about the passage, not the word.
- An unrelated word may also fit the sentence badly, which could weaken the signal there for another reason.
- With shuffled training labels the 95th percentile is 0.68, so transfer scores in the 0.60s mean little.
- It does not show that the model uses this signal when it answers.

## Post hoc checks (`posthoc.py`; not in the rules, cannot change the result)

- **Each word alone:** the gain over an unrelated word is above 0 for both, 選舉 +0.10 [0.05, 0.16] and 物理 +0.14 [0.08, 0.22]. For 選舉 the gain over vocabulary is not secure: +0.07 [-0.01, 0.15]. 物理 carries that part.
- **Only pairs from the same text (`work`):** 選舉 0.90, 物理 0.88; gain over an unrelated word +0.11 [0.04, 0.18] and +0.15 [0.06, 0.26]. So it is not just telling texts apart. Most of these texts are collections of essays by different authors, so author and topic can still differ.

## Files

`extract.py` saves hidden states (GPU). `transfer.py` trains, tests and applies the rules (CPU); `transfer.py --test shared|generic|perword|oneword` checks known answers on invented vectors. `make_groups.py` built `groups.tsv`.

`posthoc.py` runs the post hoc checks.

**Run:** the job in [mc_test_v3](../mc_test_v3/README.md) writes `vectors/Qwen2.5-7B-Instruct.npz` here on NCHC (about 1 GB, ignored by git). Copy it to `vectors/` on rainbow, then:

```bash
M=Qwen2.5-7B-Instruct; nice /home/weiling0318/envs/tte-pilot/bin/python transfer.py vectors/$M.npz | tee results/${M}_summary.txt
```
