# Multiple-choice test, version 3: rules

**LOCKED 2026-12-30, approved by Tyler before any model was run on these rows. Do not change the words, metric, thresholds or rows after seeing results.** Labels may change, but only through the human check.

**Question:** does the version 2 result hold for new words from other domains? The design is the same as [version 2](../mc_test_v2/RULES.md); only the words change. 經濟 and 交通 are not run again.

## Rows

Late-Qing sources with modern senses, LLM labels (`../labels/labels_senses_v3_words_silver.tsv`). At most 3 passages per place, word and sense, and passages of one word never overlap. A place is a run of hits less than 2,000 characters apart in one source. Which passages are kept depends on a hash of their id.

| Word | Role | Modern / old rows | Modern / old places |
|---|---|---:|---:|
| 選舉 | Main | 58 / 64 | 37 / 54 |
| 物理 | Main | 23 / 43 | 17 / 37 |
| 影響 | Reported only | 13 / 29 | 8 / 29 |
| 生產 | Reported only | 14 / 14 | 11 / 14 |

## Options

One old, one modern and 以上皆非, in all 6 orders. Prompt and `run.py` are the same as in version 2.

| Word | Old | Modern |
|---|---|---|
| 選舉 | 選拔推薦人才擔任職務 | 由眾人投票選出代表或首長 |
| 物理 | 事物的道理與常情 | 研究物質與運動的學科 |
| 影響 | 反應極快，或不實的傳聞 | 對人或事物產生的作用 |
| 生產 | 謀生治產，維持家計 | 製造、出產貨物與財富 |

## Metric and decision

Sense gap = % choosing modern on modern rows − % choosing modern on old rows. Headline = mean of 選舉 and 物理. 95% interval: 10,000 resamples of whole places (version 2 resampled single rows). Each model is judged separately, in this order:

| Check | Reading |
|---|---|
| Order agreement < 70% or letter mass < 0.90 | Run not usable |
| Gap ≥ 30 points, interval above 0, and gap > 0 for both words | Uses more than period and style |
| Interval entirely between −20 and +20 | Does not use meaning |
| Anything else | Undecided |

Models: Qwen2.5-1.5B-Instruct, Qwen2.5-7B-Instruct, Yi-1.5-9B-Chat, gemma-3-12b-it, as in version 2.

## Limits

- "More than period and style" still means **meaning or topic**.
- Many modern 物理 rows are lists of school subjects, which make the sense easy to guess.
- 選舉 and 物理 were chosen after looking at how often each sense occurs, not at any model result.
- Labels come from one LLM pass on 34 characters each side; the models see 64. Results are provisional until a human check of these words: 20% at random, with the same pass marks as in [version 2's check](../labels/validation/README.md).
