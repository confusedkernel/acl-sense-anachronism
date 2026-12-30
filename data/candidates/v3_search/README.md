# Search for version 3: topic-conflict passages and more words

**Update 2026-12-30: five words are now labelled** (LLM silver, one pass; `../../../labels/labels_senses_v3_words_silver.tsv`). These counts replace the guesses below. "Places" are runs of hits more than 2,000 characters apart, a fairer count of independent evidence.

| Word | Old / modern rows | Old / modern places | Use |
|---|---:|---:|---|
| 選舉 | 78 / 142 | 54 / 38 | **Main word.** 39 modern rows come from one chamber-of-commerce statute, so cap rows per place |
| 物理 | 51 / 25 | 37 / 18 | **Main word.** Many modern rows are lists of school subjects |
| 影響 | 29 / 13 | 29 / 8 | Supporting: few modern places, and half of the old rows are the set phrase 捷於影響 |
| 生產 | 14 / 15 | 14 / 11 | Supporting: small |
| 機關 | 0 / 53 | 0 / 14 | **Drop:** no old "scheme" sense; the rest is 22 rows of "device", which is both old and modern |

The rest of this file was written before labelling. Counts of old and modern below are rough guesses from one LLM reading 20 random passages per word, so each share can easily be off by 20 points.

`candidates.tsv`: 1,861 distinct passages for 10 words, 64 characters on each side. `src` = `core` (17 late-Qing works that contain modern senses; mainly the three 皇朝經世文 collections from the 1890s on) or `extra` (14 other Qing works, mostly earlier, where modern senses are rare). Old-sense rows for a comparison should come from `core`, otherwise source and period differ again.

## More words

| Word | Core passages | Old use | Modern use | Rough old / modern | Verdict |
|---|---:|---|---|---:|---|
| 選舉 | 231 | selecting men for office | voting | 90 / 140 | **Best** |
| 影響 | 45 | shadow and echo: quick response; vague hearsay | influence | 30 / 15 | **Good**; old uses are often the set phrase 捷於影響 |
| 物理 | 92 | principles of things | physics | 30 / 30 | **Good**; about a third unclear |
| 內閣 | 136 | Qing Grand Secretariat | cabinet | 65 / 70 | Usable; follows which country is discussed |
| 生產 | 37 | livelihood, family property | production | 15 / 20 | Usable, small |
| 機關 | 78 | mechanism, device | organ of the state | 55 / 20 | Usable; the "old" use is often modern machinery |
| 文明 | 396 | brilliance, high culture; also a Japanese era name | civilization | 60 / 330 | Possible; the line between the senses is hard to draw |
| 組織 | 37 | weaving | organizing | 8 / 28 | Too few old |

Read and dropped: 總統, 代表, 衛生, 世界 (nearly all modern in core), 經理 (nearly all old), 運動 (mostly plain "motion", which is still current), 文學 (many false hits from 天文學).

## Topic conflict in the two main words

Keyword lists give a first cut (`scripts/conf.py`); the numbers below are after reading the hits, short windows only.

| Word | Old sense, modern-looking topic | Modern sense, no matching topic word |
|---|---:|---:|
| 交通 | about 10 already labelled (trade with foreign countries), plus about 12 new, nearly all from earlier works | 14 already labelled |
| 經濟 | about 3 | 3 to 5 |

**交通 can support a small topic-conflict test. 經濟 cannot from real passages in these sources.**
