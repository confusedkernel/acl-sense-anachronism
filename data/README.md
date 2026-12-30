# Data: contexts and candidates

Part of the [sense anachronism pilot](../README.md). Scripts are in `scripts/`; section numbers refer to the [plan](../../sense_anachronism_pilot.md).

## Files

| File | What |
|---|---|
| `words.tsv` | The 10 Group M words with both glosses, and 6 stable controls (group S). `modern_sense_from` is a rough decade, **to verify** in 漢語大詞典 |
| `occurrences.tsv.gz` | Every occurrence (not sampled), with work, period, genre, edition, file, offset and the window |
| `works.tsv` | Every kanripo work and CBETA 民國 file looked at, with cleaned character count, hits and the reason when dropped |
| `contexts.tsv` | The sample used by P1/P2. `ctx_id` = word-group code-genre-number; group codes E 早期, M 中期, L 晚期, R 民國; genre s secular, b buddhist |
| `results/counts.tsv` | Occurrences and cleaned characters per word, period and genre, before dedup |
| `results/sample_summary.tsv` | Pool size and sample size per stratum, plus 民國 quotations, short windows dropped and raw totals |

Re-running `scripts/sample_contexts.py` is deterministic. It writes the two empty sheets in `../labels/` and refuses to overwrite a sheet that already has labels in it.

## Data rules

Pre-modern text comes from the **kanripo source files** in `/mnt/md0/archives/sindia/` (`exp-collecting-corpora/kanseki/source/` and `exp-kanripo-full-corpora/source/`), not from `corpus/xml/kanripo-*`. The XML merges the 四庫 提要 (written by Qing editors) and the interlinear notes into the main text. For example, 周易集解 (labelled 隋唐) begins with its 提要. Cleaning is the TTE pilot step 3 code, copied into `scripts/sources.py`: it skips front and back matter, removes notes and non-Han characters, and turns missing characters into gaps that no window crosses.

Work selection, with the reasons recorded in `works.tsv`:

- **Kept:** KR1–KR4 (經史子集) and KR6 (佛部). KR5 (道部) is not used.
- **Period:** from the KR-Catalog dynasty, mapped to 先秦 / 漢 / 魏晉南北朝 / 隋唐五代 / 宋元 / 明 / 清 and to the plan's groups: 早期 (先秦–魏晉南北朝), 中期 (隋唐五代–宋元), 晚期 (明–清).
- **Dropped for dynasty:** blank (mostly KR6), 日本, 新羅, 高麗, 民國 and a few odd values. Ten 正文 classics with no catalogue dynasty are dated by hand (`DYNASTY_FIX`).
- **清:** 文淵閣本 (WYG) only, so every 清 text is from before 1789. KR6 清 is dropped, because 卍續藏 dates are uncertain.
- **經部 (KR1):** only works up to 漢. Later 經部 works are commentaries that quote earlier text.
- **Other periods:** any base edition. Every one of them is pre-1789, so the dating rule holds.

Modern-period text comes from `corpus/xml/cbeta`, files with dynasty 民國. These are almost all 太虛, 印順 and 呂澂, so all are tagged `buddhist`. Each CBETA volume prefix (e.g. `cbeta_TX0009`) counts as one work for the 5-per-work cap.

**Change from the plan:** pre-modern Buddhist texts (KR6) are included as a separate `buddhist` stratum. The 民國 side is all Buddhist, so this gives a genre-matched pre-modern comparison as well as the stable-word control.

Deduplication and sampling (`scripts/sample_contexts.py`):

- **Duplicate key:** 24 characters on each side of the word.
- **Pre-modern duplicates:** a passage that appears in several works is kept once, in the earliest-period copy, so quotations keep their original date.
- **民國 contexts that quote pre-modern text** (same key): flagged `quotes_premodern` and left out of the main 民國 sample. They are candidates for the old-sense set in §5.2 step 4.
- **Short windows:** windows with fewer than 16 characters on either side are dropped.
- **Sampling:** up to 100 per word × period group × genre, at most 5 per work, seed 20261224.

## Results so far (2026-12-24)

Pass over the sources: 5,648 kanripo works kept out of 7,690 (reasons in `works.tsv`), plus 2,460 CBETA 民國 files. Cleaned characters: 先秦 1.1M, 漢 4.3M, 魏晉南北朝 24.3M, 隋唐五代 75.2M, 宋元 186.1M, 明 128.3M, 清 121.0M (文淵閣本 only), 民國 13.0M. Full table in `results/counts.tsv`.

Contexts sampled (`contexts.tsv`, 8,267 rows; cap 100 per cell). Last column = 民國 occurrences that repeat a pre-modern passage, left out of the 民國 sample:

| Word | 早期 sec | 早期 bud | 中期 sec | 中期 bud | 晚期 sec | 晚期 bud | 民國 | 民國 quoting pre-modern |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 經濟 | 14 | 0 | 100 | 33 | 100 | 23 | 100 | 0 |
| 革命 | 65 | 3 | 100 | 33 | 100 | 6 | 100 | 0 |
| 民主 | 29 | 7 | 100 | 47 | 100 | 6 | 100 | 0 |
| 自由 | 21 | 100 | 100 | 100 | 100 | 100 | 100 | 3 |
| 文化 | 11 | 0 | 100 | 23 | 100 | 3 | 100 | 0 |
| 發明 | 56 | 23 | 100 | 100 | 100 | 100 | 100 | 43 |
| 交通 | 99 | 80 | 100 | 100 | 100 | 18 | 100 | 0 |
| 階級 | 24 | 17 | 100 | 100 | 100 | 100 | 100 | 1 |
| 社會 | 0 | 1 | 13 | 8 | 34 | 1 | 100 | 0 |
| 科學 | 0 | 0 | 30 | 3 | 37 | 1 | 100 | 0 |
| 父母 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 157 |
| 朋友 | 100 | 100 | 100 | 100 | 100 | 85 | 100 | 4 |
| 飲食 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 131 |
| 道路 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 9 |
| 山川 | 100 | 64 | 100 | 100 | 100 | 100 | 49 | 5 |
| 日月 | 100 | 100 | 100 | 100 | 100 | 100 | 100 | 59 |

What this means:

1. **早期 is thin for Group M.** Only 交通 reaches 100 secular contexts. 經濟 (14), 文化 (11), 階級 (24) and 民主 (29) are small, and 社會 and 科學 have none. Report early-period rates per word with intervals, or pool 早期 with 中期.
2. **社會 and 科學 barely exist before 民國** (≤ 50 contexts each, all periods together). Many 科學 hits are false bigrams (分科學習, 同科學術, 書學), not 科舉之學. Expect the D6 spot check to remove a large share. Treat both words as secondary.
3. **False hits are common for some words.** 宇文化及 (a person) was 39% of pre-modern 文化 and is now filtered by rule. Other bigrams across word boundaries (民+主, 自+由, 科+學) are left to the D6 spot check, which decides whether a word needs another rule or should be dropped.
4. **The stable controls are about 10× more frequent than Group M** (e.g. 宋元: 父母 ~15,000 vs 經濟 ~1,200). The plan asked for frequency-matched controls. Either accept this and say so, or swap in rarer stable words before P2.
5. **民國 text rarely quotes the classical sense.** Fewer than 5 民國 contexts per Group M word repeat a pre-modern passage, except 發明 (43). The old-sense-in-民國 set (§5.2 step 4) will have to come from the 民國 labels, not from quotations.
6. **山川 has only 49 民國 contexts.** Everything else reaches 100.

## Style × sense candidates (2026-12-28)

Follow-up idea: P1 cannot tell sense from writing style, so look for (A) classical style + modern sense and (B) vernacular style + old sense. Scripts as run: `scripts/style_sense_search/` (they take the scratch folder with `hits.tsv` from `ext.py` as argument). Style = counts of vernacular vs classical function words in the 64+64 window. These are **unlabelled candidates**.

| File | What |
|---|---|
| `candidates/cellA_late_qing.tsv` | Classical-style hits in 18 chosen late-Qing ctext works (mostly 皇朝經世文新編 / 續集 / 三編, 太炎文錄初編) |
| `candidates/cellA_cbeta_classical_style.tsv` | Same style rule on CBETA 民國; often semi-literary modern prose, so a weaker A |
| `candidates/cellB_premodern_vernacular.tsv` | Vernacular-style hits in kanripo pre-modern text (語錄, 朱子語類): old sense by date |
| `candidates/cellB_qing_vernacular.tsv` | Vernacular-style hits in Qing ctext; includes 老殘游記 (1900s, modern senses) and modern notes, so not dated by rule |
| `candidates/v3_search/` | Late-Qing passages for 8 more words, 經濟 and 交通, with a [report](candidates/v3_search/README.md) (2026-12-30) |
| `candidates/cellB_vernacular_old_sense.tsv` | Keyword-selected hits in CBETA 民國 / Foguangshan; many are modern sense |

Known problems: 文化 is also a Japanese era name (1804–1818); 太炎文錄 has heavy OCR errors; some ctext files contain modern editorial text (長生殿, 學治臆說); 經世文 編 volumes reprint each other.

**Dating error in `contexts.tsv`:** four pre-modern *buddhist* 文化 rows are later editorial text (文化-Mb001, Mb002, Mb009: Japanese colophons; Mb023: a modern book citation). KR6 is therefore not safely pre-1789. The P1 pilot used secular rows only and is not affected.
