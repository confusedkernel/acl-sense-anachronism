# Multiple-choice test, version 3: new words

**Status 2026-12-30: run on 4 models under the [locked rules](RULES.md). All four use more than period and style (meaning or topic).** Provisional until the human label check, which does not cover these words yet.

Mean of 選舉 and 物理:

| Model | % modern on modern rows | % modern on old rows | Gap [95%] | 選舉 | 物理 |
|---|---:|---:|---|---:|---:|
| Qwen2.5-1.5B-Instruct | 93 | 34 | 58 [47, 69] | 54 | 63 |
| Qwen2.5-7B-Instruct | 91 | 19 | 71 [61, 81] | 73 | 70 |
| Yi-1.5-9B-Chat | 82 | 9 | 72 [61, 83] | 72 | 73 |
| gemma-3-12b-it | 55 | 0 | 55 [41, 68] | 41 | 70 |

- Errors differ by model: Qwen 7B gives old 物理 the modern sense in 30% of rows; Gemma never does, but misses 45% of modern uses.
- **影響 (reported only, 13 modern / 29 old):** old uses are read as modern in 62% (Qwen 7B) to 100% (Qwen 1.5B) of rows. This could be anachronism, or a weak old option (反應極快，或不實的傳聞 joins two senses). The labels and the option need checking before this is used.

## Files
 `run.py` is a copy of version 2's. `make_items.py` builds the rows; `summary.py` applies the rules.

**Run:** on NCHC, `sbatch nchc.sh` in this folder. It also extracts the vectors for [P2.3](../p2_3_cross_word/README.md).
