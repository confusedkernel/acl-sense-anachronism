# Multiple-choice sense test

Part of the [sense anachronism pilot](../README.md). To run on NCHC, copy this whole folder, fill in `nchc_mc.sh` and submit it from here with `sbatch nchc_mc.sh`. `mc_make_items.py` is only needed to rebuild `mc_items.tsv`, and also reads `../data/` and `../labels/`.

## Multiple-choice test: decision rules (fixed 2026-12-29, before any run)

Question: does the model follow meaning or writing style? Files: `mc_items.tsv` (rows), `mc_short_glosses.tsv`, `mc_make_items.py`, `mc_test.py`, `mc_summary.py`, `nchc_mc.sh`.

- **Headline:** the `short` options (one old and one modern gloss of similar length, plus 以上皆非, all 6 orders), mean over 民主, 革命, 文化, 社會. The `moe` options (full dictionary senses) are secondary, because each word has a different number of old and modern senses.
- **Choice:** the option with the highest probability averaged over all orders. 以上皆非 counts as neither old nor modern.
- **Test works if:** pre-modern rows ≥ 70% old, 民國 modern rows ≥ 70% modern, and orders agree ≥ 70% in each set.
- **Then, late-Qing modern-sense rows:** ≥ 70% modern = follows meaning or topic (compare rows with and without topic cues); ≤ 30% = follows style; otherwise, or if the 95% interval includes 50%, mixed.
- Intervals resample rows, not works: the late-Qing rows come from few collections, so the true uncertainty is larger.
- Labels are LLM silver labels.
