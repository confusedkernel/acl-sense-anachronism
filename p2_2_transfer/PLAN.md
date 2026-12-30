# P2.2: do probes transfer between conditions and between words?

**Exploratory. Written 2026-12-30, before running it, but after seeing P2 and P2.1.** It supports no headline claim. Uses the P2.1 vectors, labels, groups, folds and middle layers (10 to 18).

## A. Between conditions, for each word

Train on one condition (the word itself, 父母, 森林, 房屋), test on held-out passages in another. Each condition is centred on its own training-fold mean, so a constant shift caused by a different token does not count; scaling and direction come from the training condition.

- **Loss** of a pair = AUROC(trained and tested on the test condition) − AUROC(trained on the other one), averaged over both directions.
- **D** = mean loss of the 3 target–unrelated pairs − mean loss of the 3 unrelated–unrelated pairs. Mean of 經濟 and 交通, 95% interval from 5,000 paired group resamples.

| Reading, in this order | When |
|---|---|
| Transfer is poor everywhere: inconclusive | Mean unrelated–unrelated loss ≥ 0.10 |
| Target-dependent direction | D ≥ 0.05, interval above 0, and for both words every target pair loses more than every unrelated pair |
| Shared direction | D interval below 0.05 and mean target-pair loss < 0.05 |
| Unclear | Anything else |

"Target-dependent" would not mean "sense-specific": 父母, 森林 and 房屋 are concrete nouns, while 經濟 and 交通 are abstract and fit the sentence. Three words also say little about how much transfer normally varies.

## B. Between words

Train on all passages of one word, test on another word, at the word itself, at nothing added (pre) and at the unrelated words. Training passages in the same group as a test passage are left out. Each word is centred on its own mean. The same is done with tfidf and the averaged input embeddings of the left context.

- **General old/modern direction** (main pair 經濟 ↔ 交通, mean of both directions): AUROC interval above 0.50, and higher than both baselines with the interval of the difference above 0.
- Above 0.50 but not above the baselines: shared vocabulary may explain it.
- 發明 is reported too, but comes from another period and genre.
