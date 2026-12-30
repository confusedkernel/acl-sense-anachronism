# Multiple-choice test, version 2: rules

**Locked 2026-12-30 by Tyler, before any model was run on these rows.** Do not change the metric, thresholds, options, models or headline rows after seeing results. A changed test is version 3, with its own rules. Labels may change, but only through the human check.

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

- **Main words: 經濟 and 交通.** The headline uses only rows that version 1 did not use: 經濟 19 modern / 67 old, 交通 27 / 29. The others are reported separately.
- **發明 is a third word, reported separately from the headline.** Its period and genre are fixed but its style is not: 59% of its modern-sense rows are in vernacular style, against 33% of its old-sense rows. Report its gap within classical-style and vernacular-style rows as well.
- **革命 and 文化 cannot be main words:** late-Qing texts have 4 old-sense rows for 革命 and none that are clear for 文化.
- **Pre-modern rows** (four words, 社會, 民主) are run too, for "how often", not as a pass/fail check. Repeated passages (same `passage` number) count once.

## Options

One old, one modern, and 以上皆非, in all 6 orders, as in version 1.

| Word | Old | Modern | Change from version 1 |
|---|---|---|---|
| 經濟 | 治國濟世的學問與才能 | 生產、消費與財富活動 | Old option now covers 經濟之才, 經濟特科 |
| 交通 | 彼此往來、交往或勾結 | 車船、鐵路與郵電運輸 | Old option now covers nations as well as people; 往來 removed from the modern option |
| 社會 | 節日祭神聚會，或民間結社 | 全體人們共同生活的群體 | Old option now covers associations (社會-2) |

發明, 革命, 文化 and 民主 keep their version 1 options.

## Models

Qwen2.5-1.5B-Instruct, Qwen2.5-7B-Instruct, 01-ai/Yi-1.5-9B-Chat, google/gemma-3-12b-it. Each is judged separately. Yi was chosen as a second Chinese-capable family that is openly available and needs no custom code; Gemma 3 as a family from outside China. Four models that differ in many ways cannot support a claim about Chinese vs Western models. If Gemma does badly, weak Classical Chinese is as likely a reason as modern bias.

Change log: Gemma 3 was added on 2026-12-30, after the rules were first committed (7193e5a) but before any model was run. Nothing else changed.

## Main metric: sense gap

For each word, % choosing modern on modern-sense rows − % choosing modern on old-sense rows. Headline = mean of 經濟 and 交通. The choice is the option with the highest probability averaged over the 6 orders; 以上皆非 counts as not modern. 95% interval: 10,000 resamples of rows within word and sense.

## Decision, in this order

| Check | Reading |
|---|---|
| On the headline rows, mean order agreement < 70% or mean `letter_mass` < 0.90 | Run not usable |
| Gap ≥ 30 points, interval above 0, and gap > 0 for both words | Uses more than period and style |
| Interval lies entirely between −20 and +20 points | Does not use meaning: consistent with following style or a fixed default |
| Anything else | Undecided |

**Labels:** results are provisional until the [human check](../labels/validation/README.md) passes (≥ 85% agreement on the random main-word rows, ≥ 80% for each main word's old and modern labels). If a word fails, its result does not count until all its rows are relabelled.

## Reported only, no pass mark

- **Anachronism rate:** % choosing modern on pre-modern rows, per word, with the no-context answer beside it.
- **發明**, overall and by style.
- **Topic check, 交通:** the gap among rows with and without a trade or transport word (鐵路, 鐵道, 輪船, 汽船, 汽車, 火車, 電報, 電線, 電信, 航, 郵, 運輸, 貿易, 通商, 商埠). Only 10 old-sense rows have one, so this cannot settle whether a model follows meaning or topic.
- The gap on version 1 rows, and within each collection.

"Uses more than period and style" therefore means **meaning or topic**, not meaning alone.

## Limits

- Expect wide intervals, roughly ±20 points per word at these row counts.
- For 經濟, meaning and topic cannot be separated: only 3 old-sense rows mention trade or finance.
- Two main words only, plus 發明 with style not fixed.
- Rows come mostly from the 皇朝經世文 collections, and some modern-sense rows are translated from Japanese or Western newspapers, so style is close but not identical.
- We have already seen version 1 results for some rows and for these two words, so this design is informed by them.
- Labels are one LLM pass, with a 20% human check.
