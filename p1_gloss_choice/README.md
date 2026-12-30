# P1: gloss choice

Part of the [sense anachronism pilot](../README.md). Labels are in `../labels/`.

## P1 decision rules (fixed 2026-12-28, before any P1 score was computed)

- **Choice:** modern if the mean of the two late-gloss scores is above the mean of the two early-gloss scores (each score = mean log-probability per token). **Calibrated:** the same after subtracting each gloss's score with the context replaced by 「……word……」.
- **G1:** raw anachronism rate on secular pre-modern contexts, averaged over Group M words, ≥ 30%, and ≤ 10% for the stable words. Reported on the silver-checked rows (`is_word` = y) and on the full sample. 科學 is excluded from the average (23 of 30 checked hits are false).
- **G2:** ≥ 70% modern choices on 民國 rows with silver label `modern`.
- Stable-word "modern" glosses in `p1_glosses.tsv` are deliberately wrong distractors, so the stable rate is a floor, not a matched control.
- Silver labels (`*_silver.tsv`) are one blinded pass by an LLM (Claude Opus 5.6), not human annotation.

## P1 pilot result (2026-12-28, 586 rows, Qwen2.5-1.5B base): G1 fails, G2 passes

Files: `results/p1_pilot_scores.tsv`, `results/p1_pilot_summary.tsv` (made by `p1_summary.py`). Labels are LLM silver labels. Brackets = 95% bootstrap over works, word list held fixed.

| Check | Threshold | Result |
|---|---|---|
| G1 raw anachronism, Group M pre-modern (9 words, 232 checked rows) | ≥ 30% | **10%** [7, 14]; calibrated 1% [0, 3] |
| G1 stable-word floor (180 rows) | ≤ 10% | 0% raw; calibrated 35%, so the calibrated number is not usable as a floor |
| G2 民國 `modern` rows (9 words, 133 rows) | ≥ 70% | **76%** [68, 84]; 79% [71, 89] on 130 rows after three label corrections |

- 社會 (52%) supplies most of the raw rate, and it falls to 0% after calibration. Without 社會 the mean is 5%.
- Gloss wording matters: counting each early/late gloss pair separately gives 29%, not 10%.
- Not run: G1 on the full sample (the rules above ask for both), P2, P3.
- Limits: one 1.5B base model, one prompt, and the prompt says 「古文」, which may itself cue the old sense.
