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
