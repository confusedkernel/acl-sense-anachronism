# P2.2: do probes transfer between conditions and between words?

**Run 2026-12-30 following [PLAN.md](PLAN.md). Exploratory, and provisional until the human label check.** Qwen2.5-7B-Instruct, P2.1 vectors, layers 10 to 18. `transfer.py` runs everything in under a minute on CPU; `transfer.py --test` checks known answers on invented vectors; `results/` holds the output.

## A. Between conditions (word itself, 父母, 森林, 房屋): unclear

| | Target–unrelated loss | Unrelated–unrelated loss | Difference D |
|---|---:|---:|---:|
| 經濟 + 交通 | 0.05 [0.04, 0.07] | 0.07 [0.04, 0.09] | −0.01 [−0.04, 0.01] |

No sign that the word has its own old/modern direction: probes move to and from the target about as well as among the unrelated words. "Shared direction" was missed only because the target loss was not below 0.05.

## B. Between words: a general old/modern direction

AUROC when trained on one word and tested on the other:

| | Word itself | Unrelated word | Nothing added | tfidf | Averaged embeddings |
|---|---:|---:|---:|---:|---:|
| 經濟 → 交通 | 0.68 [0.58, 0.79] | 0.58 | 0.45 | 0.58 | 0.57 |
| 交通 → 經濟 | 0.96 [0.92, 0.99] | 0.77 | 0.53 | 0.57 | 0.61 |
| **Mean** | **0.82 [0.77, 0.87]** | 0.67 [0.59, 0.75] | 0.49 [0.39, 0.61] | 0.58 [0.48, 0.68] | 0.59 [0.50, 0.68] |

- A probe trained on one word separates the senses of the other far better than vocabulary does (+0.24 [0.15, 0.33] over tfidf).
- **Post hoc** (`posthoc.py`): transfer is better at the word itself than at unrelated words, by 0.15 [0.09, 0.21], and by 0.17 [0.10, 0.25] when the test rows come only from the three 經世文 collections. The unrelated words have an advantage here, since the same token is used in training and testing, and still do worse.
- **Uneven:** strong for 交通 → 經濟, weak for 經濟 → 交通.

**What it may mean:** something about old vs modern use that 經濟 and 交通 share becomes easier to read when the model reaches the word. **What it does not show:** that this is historical. Both words' modern senses sit in translated, commercial or foreign-affairs passages, so the shared direction could be that kind of text. More words with different topics are the test.
