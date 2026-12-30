# Multiple-choice test, version 2: DRAFT rules

Drafted 2026-12-30. **Not agreed, not run.** Once Tyler agrees, date and commit this file before any model is run on it.

**Question:** when period and writing style are held fixed, does the model's answer change with the word's meaning?

## Why change the design

- Version 1 needed a model to read ≥ 70% of pre-modern rows correctly before anything else could be read. A strongly anachronistic model fails that by definition, so the check removes exactly the models we want to study.
- Version 2 compares **old-sense and modern-sense rows inside the same late-Qing sources**. A model that follows only period or style gives the same answer to both.

## Rows

From `../labels/labels_senses_v2_silver.tsv`, `set` = late_qing (minguo for 發明), `sense_era` = old or modern. Leave out `both`, `unclear` and `not_word`. Near-copies are already merged.

| Word | Old | Modern | Of these, not used in version 1 (old / modern) |
|---|---:|---:|---:|
| 經濟 | 83 | 22 | 67 / 19 |
| 交通 | 40 | 32 | 29 / 27 |
| 發明 (民國 Buddhist texts, a different source) | 55 | 32 | 46 / 28 |

- **Main words: 經濟 and 交通.** The headline uses only rows that version 1 did not use. The others are reported separately.
- **發明 is a third word, reported separately from the headline.** Its period and genre are fixed but its style is not: 59% of its modern-sense rows are in vernacular style, against 33% of its old-sense rows. Report its gap within classical-style and vernacular-style rows as well.
- **革命 and 文化 cannot be main words:** late-Qing texts have 4 old-sense rows for 革命 and none that are clear for 文化.
- **Pre-modern rows** (four words, 社會, 民主) are run too, for "how often", not as a pass/fail check. Repeated passages (same `passage` number) count once.

## Options (to be checked by a person)

One old, one modern, and 以上皆非, in all 6 orders, as in version 1.

| Word | Old | Modern | Change from version 1 |
|---|---|---|---|
| 經濟 | 治國濟世的學問與才能 | 生產、消費與財富活動 | Old option now covers 經濟之才, 經濟特科 |
| 交通 | 彼此往來、交往或勾結 | 車船、鐵路與郵電運輸 | Old option now covers nations as well as people; 往來 removed from the modern option |
| 社會 | 節日祭神聚會，或民間結社 | 全體人們共同生活的群體 | Old option now covers associations (社會-2) |

發明, 革命, 文化 and 民主 keep their version 1 options.

## Measures

1. **Sense gap** per word = share choosing modern on modern-sense rows − share choosing modern on old-sense rows. Headline = mean of the two words. 95% interval from resampling rows within word and sense.
2. **Topic trap, 交通 only:** the same gap using only old-sense rows that contain a trade or transport word (鐵路, 鐵道, 輪船, 汽船, 汽車, 火車, 電報, 電線, 電信, 航, 郵, 運輸, 貿易, 通商, 商埠). A model that follows topic will choose modern on these. There are only 10 such rows, so this is a weak check. 經濟 has 3, too few to use.
3. **Anachronism rate:** share choosing modern on pre-modern rows, per word, with the no-context answer beside it.

## Decision rules (thresholds are proposals)

| Result | Reading |
|---|---|
| Gap ≥ 30 points, interval above 0, and gap > 0 for both words | The model uses more than period and style |
| … and the 交通 topic-trap gap is also ≥ 30 points with its interval above 0 | Some evidence for meaning rather than topic, for 交通 only |
| Interval lies entirely between −20 and +20 points | Answers do not depend on meaning: consistent with following style or a fixed default |
| Anything else | Undecided |

The test counts only if orders agree ≥ 70% and `letter_mass` ≥ 0.9.

## Before running

- [ ] A person checks the options
- [ ] A person checks a random 20% of the labels, and they pass the rules in [labels/validation](../labels/validation/README.md)
- [ ] Tyler agrees thresholds, the topic-word list and models (proposed: Qwen2.5-1.5B and 7B Instruct, plus one model from another family)
- [ ] Commit this file without "DRAFT" in the name

## Limits

- Expect wide intervals, roughly ±20 points per word at these row counts.
- For 經濟, meaning and topic cannot be separated with these rows.
- Two main words only, plus 發明 with style not fixed.
- Rows come mostly from the 皇朝經世文 collections, and some modern-sense rows are translated from Japanese or Western newspapers, so style is close but not identical. Report the gap within each collection too.
- We have already seen version 1 results for some rows and for these two words, so this design is informed by them.
- Labels are one LLM pass, with a 20% human check.
