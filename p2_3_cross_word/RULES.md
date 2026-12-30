# P2.3: does the old/modern signal carry over to words from other domains?

**LOCKED 2026-12-30, approved by Tyler before anything was run on the new words. Do not change the words, metric, thresholds or rows after seeing results.** Labels may change, but only through the human check.

**Background:** in [P2.2](../p2_2_transfer/README.md) a probe trained on 經濟 worked on 交通 and back (0.82), better at the word itself than at an unrelated word (0.67). That was found after the fact, and both words' modern senses sit in commercial or foreign-affairs text. This test makes a prediction in advance, on politics (選舉) and science (物理).

## Setup

| Part | Choice |
|---|---|
| Model, layers | Qwen2.5-7B-Instruct, mean AUROC over layers 10 to 18, as in P2 |
| Training | 經濟 (22 modern / 83 old) and 交通 (32 / 40) together, version 2 labels. Each word and sense gets equal weight, and each word is centred separately |
| **Main test words** | **選舉** (58 / 64) and **物理** (23 / 43), capped rows from [version 3](../mc_test_v3/RULES.md) |
| Supporting words | 影響 (13 / 29); 生產 (up to 14 / 14), trained on 交通 only, because 經濟 is the same domain |
| Overlap | A training passage within 2,000 characters of any test passage is left out. Training rows left, modern / old: for 選舉 44 / 106, for 物理 51 / 115 |

| Condition | The input ends with |
|---|---|
| target | The word itself |
| unrelated | 父母, 森林, 房屋 (AUROC averaged). For 選舉, which is two tokens: 飲食, 草木, 牛馬. The same replacement is used in training and testing |
| pre | Nothing added. Weaker evidence, since the last token differs between passages |
| tfidf, emb | Baselines on the left context: character 1- to 3-grams; mean input embedding |

## Main numbers

Mean over 選舉 and 物理. **T** = AUROC at the word itself. **Difference** = T minus the unrelated words. 95% intervals: 5,000 resamples of whole groups of test passages; the trained probe is held fixed.

## Decision, in this order

| Check | Result |
|---|---|
| A fixed ending is not exactly 0.50 at layer 0, 200 label shuffles average outside 0.45 to 0.55, or 經濟 ↔ 交通 is more than 0.03 from P2.2 | Run not usable |
| T's interval reaches 0.50, or T is not above the 95th percentile of the shuffles | No clear transfer |
| The interval of either word alone reaches 0.50 | Undecided: only one word |
| T is not above tfidf and emb, each with the interval of the difference above 0 | Transfers, but vocabulary may explain it |
| T ≥ 0.65, difference ≥ 0.05 with its interval above 0, and above 0 for both words | **Shared signal, stronger at the word** |
| Anything else | Transfers, not shown to depend on the word |

## Reported only

Supporting words; leave one word out over all six (經濟 and 生產 never train each other); 選舉 with one-token replacements.

## Limits

- The best result covers these words in this model and these sources. It would not show a general historical direction, or that the model uses it.
- The unrelated words control for text type only as far as the model still represents it at an unrelated word.
- 物理 has 23 modern rows, many from lists of school subjects.
- Intervals cover the choice of test passages, not the choice of training passages or words.
- LLM labels, provisional until a human check that includes the new words.
