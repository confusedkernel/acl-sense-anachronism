# P2 probe pilot: rules

**Locked 2026-12-30 by Tyler, before any probe or baseline was run on the real passages.** Do not change the metric, thresholds, layers, baselines or rows after seeing results. A changed test is a new version. Labels may change, but only through the human check.

**Question:** can the intended sense be recovered from the model's hidden states when period and broad style are held roughly constant?

## Setup

| Part | Choice |
|---|---|
| Model | Qwen2.5-7B-Instruct |
| Main words | 經濟 (22 modern / 83 old), 交通 (32 / 40), late-Qing sources |
| Reported separately | 發明 (32 / 55), 民國 Buddhist texts; style is not held fixed |
| Labels | `../mc_test_v2/labels.tsv`, old and modern rows only. LLM silver labels until the human check |
| Main input | The bare passage, no instructions or options |
| Two places, tested separately | **target:** last token of the word; the input is cut there, so it holds left context only. **end:** last token of the passage |
| Probe | L2 logistic regression, one per word, place and layer. Classes weighted equally; penalty chosen among 5 values inside the training folds |
| Cross-validation | 5 folds, repeated 10 times. Passages within 2,000 characters of each other in any source are never split (`groups.tsv`) |
| Layers | All reported. **The verdict uses only the mean AUROC over the middle third (layers 10 to 18 of 28)**, so no layer is picked after seeing results |

**Baselines**, with the same cross-validation. Each sees the same text as its probe: left context for *target*, both sides for *end*.

| Baseline | What it uses |
|---|---|
| tfidf | Character 1- to 3-grams |
| emb | Mean of the model's own input embeddings of the context: it knows 鐵路 and 輪船 are related, but not word order or the word's meaning here |
| topic | Counts of a fixed keyword list per word (in `probe.py`) |
| style | Rates of 32 classical and vernacular function words |
| source | Which collection the passage is from |

The keyword lists were written after we had seen these passages.

## Main numbers

For each place, the mean of 經濟 and 交通:

- **AUROC** of the probe (0.5 = chance, 1 = perfect ranking).
- **Gain** = probe AUROC − AUROC of the strongest baseline.

95% intervals: 5,000 resamples of whole groups. The strongest baseline is chosen again in each resample, which makes the test stricter.

## Decision, in this order, for each place

| Check | Reading |
|---|---|
| Layer 0 at the target is not exactly 0.50 for 經濟 or 交通, or the mean AUROC on shuffled labels is outside 0.45 to 0.55 | Run not usable |
| AUROC ≥ 0.75, gain ≥ 0.05 with its interval above 0, gain > 0 for both words, and both words above the 95th percentile of 100 label shuffles | Sense decodable beyond surface clues |
| AUROC ≥ 0.75 but not all of the above | Decodable, but surface clues may explain it |
| AUROC interval entirely below 0.75 | Not clearly decodable here |
| Anything else | Undecided |

*target* is the main place. *end* is a second test, not a second chance: if only *end* passes, say so.

## Reported only

- Balanced accuracy, 發明, every layer, and both places inside the multiple-choice prompt.
- **Whole collection held out:** train without one collection, test inside it. Collections with at least 4 rows of each sense.

## P3, exploratory: does the model know more than it answers?

- **Compare scores with scores:** probe AUROC against the AUROC of the model's own log P(modern) / P(old) from version 2. If they are about equal, the model ranks passages well and only its cutoff is off.
- **On the rows the model answers wrongly**, count how many each score gets right: the probe, tfidf, emb, and the model's own score with a cutoff learned from other rows. A gap counts as interesting only if the probe beats the last three.
- There are 27 wrong rows for the main words. **Before any claim, a person must check all of them**, mixed with as many correctly answered rows, without knowing which is which. Do not use those labels to correct the version 2 result: checking mostly the wrong rows would raise it unfairly.

## Limits

- A pass means the sense can be **decoded** beyond these baselines. It does not show that the model uses it, and it does not rule out a topic signal that the baselines miss.
- The probe learns from about 80 labelled passages; the multiple-choice answer uses no examples. So a better probe does not by itself mean the model "knows but does not say".
- With 22 and 32 modern rows, intervals are wide: only a large gain can pass.
- We know the version 2 results for these rows.
- Passages are cut at 64 characters on each side, so *end* is usually mid-sentence.
