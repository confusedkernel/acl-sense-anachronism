# Human validation of the LLM labels

Protocol (Tyler, 2026-12-30): the LLM labels every row; a person checks a random 20%.

| File | What |
|---|---|
| `annotate.html` | **Easiest: give the annotator only this file.** It opens in any browser, works offline, and holds the passages, senses and instructions. They click through, press 下載答案 and send back `validation_sheet.csv` |
| `validation_sheet.csv` | **Or give this to the annotator.** 109 passages, opens in Excel. No LLM label, title or period |
| `標註說明.md` | **Give this with the CSV.** Instructions and the dictionary senses, with no hint about which are old or modern |
| `validation_key.tsv` | LLM labels. **Do not send, and do not open if you are the annotator** |
| `score.py` | `python score.py validation_sheet.csv` once the sheet is filled |
| `make_page.py`, `page_template.html` | Build `annotate.html`; never read the LLM labels |
| `make_sheet.py` | How the sample was drawn (seeded) |

**Sample.** 92 rows are a random 20% of the 445 labelled rows behind the version 2 test, drawn within each source and word. Late-Qing 革命 and 文化 are left out because that test does not use them. 17 more are a top-up, so that each main word (經濟, 交通, 發明) has at least 10 old and 10 modern rows: a plain 20% gives very few modern 經濟 rows. Report overall agreement from the random rows only.

**Rules, fixed before any human label.** Answers are compared as old / modern / other.

- **Pass:** ≥ 85% agreement on the random main-word rows, and ≥ 80% for each main word's old and modern LLM labels (random + top-up).
- **If a word fails:** work out why, revise the instructions, relabel all of its rows, and draw a new random 20%. Do not just correct the checked rows.
- **If it passes:** use the human label where the two differ, and report the agreement and kappa.

**Limits.** The LLM saw 40 characters on each side; the annotator sees 64, as the tested models do. With about 60 random main-word rows, the interval on agreement is about ±9 points. One annotator cannot show how often people disagree with each other; a second person on the same sheet would.
