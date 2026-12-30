# Labels

Part of the [sense anachronism pilot](../README.md). `*_silver.tsv` = one pass by an LLM (Claude Opus 5.6), **not human annotation**. The 民國 and pre-modern rows were shuffled together with all metadata hidden; for the late-Qing rows only the title was hidden. Dictionary sense ids for the 民國 rows were added in a second look. The sheets without `_silver` are the empty ones for human annotators.

| File | What |
|---|---|
| `labels_minguo.tsv` | §5.3: 20 民國 contexts per Group M word. Fill `label` with modern / classical / unclear / not_word. Rows with `double=1` (5 per word, 50 total) also go to the second annotator, in `label2` |
| `spotcheck_premodern.tsv` | D6: 30 secular pre-modern contexts per Group M word, 10 per period group. `is_word` y/n (n = false hit such as 自+由); `modern_sense` y/n (should be n everywhere) |
| `labels_minguo_silver.tsv`, `spotcheck_premodern_silver.tsv` | The same two sheets with LLM labels |

## Dictionary senses and sense-level labels (2026-12-28)

Dictionary: 教育部《重編國語辭典修訂本》 via [g0v/moedict.tw](https://github.com/g0v/moedict.tw), commit `61f7a13`, trimmed copy in `../external/moedict.tw`: only the entry files `data/dictionary/pack`, the licence and the README are kept (see `SOURCE.txt`). Dictionary content is CC BY-ND 3.0 TW: credit it and do not alter entries when releasing data.

| File | What |
|---|---|
| `../mc_test/moe_senses.tsv` | Numbered senses, definitions verbatim (`../data/scripts/moe_senses.py`). `era` (old / modern / both) is **our** assignment; the dictionary gives no dates. Ids with `P` are project-made senses that the dictionary lacks |
| `labels_minguo_silver.tsv` | Now also has `sense_id` and `sense_era` |
| `labels_late_qing_silver.tsv` | 210 late-Qing rows, 30 per word for 7 words; `dup_of` marks repeated passages. 124 rows are non-duplicate and modern |

- The dictionary has no old sense for 民主 or 科學.
- 自由-1 (不受拘束) is `both`: it is current today and in pre-modern text, so only 自由-2 (legal right) is diagnostic.
- Its quotations are not dates: 發明-1 (創作前所未有的事物) cites 西遊記.
- Three 民國 labels were wrong in the first pass and are corrected (自由-Rb049, 發明-Rb006, 交通-Rb002). G2 changes from 76% to **79%** [71, 89] on 130 rows; G1 is unchanged. `../p1_gloss_choice/results/p1_pilot_summary.tsv` is regenerated.
- All labels are one LLM pass, not human annotation.

## Second pass, by sense (2026-12-30)

`labels_senses_v2_silver.tsv`, 570 rows, for the [version 2 test](../mc_test_v2/RULES.md). Every distinct late-Qing candidate for 經濟, 交通, 革命, 文化 (327, near-copies merged), plus the pre-modern rows of version 1 for these words, 社會 and 民主 (146), plus the distinct 民國 rows for 發明 in `../data/contexts.tsv` (97: 55 old, 32 modern, 10 unclear or not the word). Labelled with the dictionary sense ids from a 40+40-character window, shuffled, with title, period and earlier label hidden. Same LLM, one pass, **not human annotation**. A person will check a random 20%: see [validation/](validation/README.md).

| Late-Qing rows | Old | Modern | Both, unclear or not the word |
|---|---:|---:|---:|
| 經濟 | 83 | 22 | 9 |
| 交通 | 40 | 32 | 16 |
| 革命 | 4 | 65 | 2 |
| 文化 | 0 | 41 | 13 |

- **Consistency with the first pass:** 83 of 94 repeated late-Qing rows (88%) got the same old/modern/other label. One of the 11 changes is a switch between old and modern (LQ021); the rest involve `unclear` or 交通-1. This is the same LLM agreeing with itself, not accuracy.
- **發明:** 16 of the 20 rows labelled before kept their label group; none switched between old and modern.
- **社會:** 11 of 27 pre-modern rows are 社會-2 (association), which the version 1 options did not offer. `sense_era` is `both` for this sense and for 交通-1, because they are still in use; in pre-modern rows they are old by date.
- **False hits found in version 1's pre-modern rows:** 民主-Ls096 and 文化-Ms012 (文化殿, a hall).
- `ctx_id` starting `LR` = new row; `seen_in_v1` = 1 if the row was in the version 1 test; `passage` = same number for overlapping pre-modern passages.

## Five candidate words for version 3 (2026-12-30)

`labels_senses_v3_words_silver.tsv`, 483 late-Qing rows for 選舉, 影響, 物理, 生產 and 機關, with senses in `moe_senses_v3_words.tsv` (`era` is our assignment). LLM labels, one pass, **not human annotation**, seen with 34 characters on each side. Built by `label_v3_words.py`. `block` marks hits that lie close together in one source. Counts and advice: [search report](../data/candidates/v3_search/README.md).
