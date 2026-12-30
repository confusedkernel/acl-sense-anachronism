# Multiple-choice test, version 2

Same period and source, different meaning: does the model's answer change with the sense? **Read [RULES.md](RULES.md) first: locked 2026-12-30, before any run.**

| File | What |
|---|---|
| `RULES.md` | Metric, thresholds, rows, models |
| `items.tsv`, `options.tsv` | All the models see: 427 passages, 7 no-context prompts, and the answer options |
| `labels.tsv` | Senses, used only for scoring |
| `make_items.py` | Builds `items.tsv` and `labels.tsv` from `../labels/` |
| `run.py`, `summary.py`, `nchc.sh` | Run a model, apply the rules, do both for all four models |

## Results (2026-12-30, provisional: no human check yet)

**All four models meet the rule "uses more than period and style", which means meaning or topic, not meaning alone.** Headline rows, % choosing modern:

| Model | On modern-sense rows | On old-sense rows | Gap [95%] | 經濟 gap | 交通 gap |
|---|---:|---:|---:|---:|---:|
| Qwen2.5-1.5B-Instruct | 92 | 48 | 43 [30, 56] | 53 | 34 |
| Qwen2.5-7B-Instruct | 71 | 5 | 66 [52, 79] | 73 | 60 |
| Yi-1.5-9B-Chat | 55 | 3 | 51 [36, 67] | 58 | 45 |
| gemma-3-12b-it | 48 | 0 | 48 [34, 62] | 63 | 33 |

Order agreement 0.78 to 0.93, letter mass 0.997 or more: all runs usable.

**Pre-modern rows, old sense: % choosing modern** (reported only; small samples):

| Word (rows) | 1.5B | 7B | Yi | Gemma |
|---|---:|---:|---:|---:|
| 經濟 (23) | 17 | 4 | 4 | 0 |
| 交通 (30) | 27 | 0 | 3 | 0 |
| 革命 (27) | 37 | 4 | 11 | 4 |
| 文化 (14) | 50 | 43 | 43 | 14 |
| 民主 (10) | 50 | 20 | 30 | 20 |
| 社會 (22) | 64 | 50 | 36 | 23 |

Observations, not planned in the rules:

- **The three larger models err mostly toward the old sense in late-Qing text.** They rarely modernize old-sense rows (0 to 5%) but miss 29 to 52% of modern-sense rows. Only the 1.5B often modernizes.
- **Topic may explain part of the 交通 gap.** It is smaller without a trade or transport word for every model: 1.5B 44 to 29, 7B 62 to 43, Yi 67 to 36, Gemma 61 to 7.
- All three larger models choose old or none on 7 of 32 modern-sense 交通 rows and 2 of 22 for 經濟. Some may be label errors, and some passages (such as 水陸交通) fit the option 車船、鐵路與郵電運輸 poorly. Do not relabel from this: labels change only through the human check.

Run: NCHC job 1162235, H200, torch 2.15.0, transformers 5.27.1. The summaries were reproduced on rainbow, and the locked files are unchanged since `dc2663a`.

**Run on NCHC**, after `git pull`, from inside this folder: `sbatch nchc.sh`. Models go to the node's own `/tmp`, so they may download again in each job (about 45 GB in total).

Gemma 3 is gated. Before submitting, on the login node with the environment active, run `hf auth login`, then check access (prints nothing if it works):

```bash
python -c "from huggingface_hub import auth_check; auth_check('google/gemma-3-12b-it')"
```

If Gemma fails, the other three results are already saved; fix access and resubmit, and only Gemma runs. Then commit `results/`.

**After the human check**, no model rerun is needed:

```bash
python ../labels/validation/score.py ../labels/validation/validation_sheet.csv
python make_items.py --labels-only --human ../labels/validation/validation_sheet.csv
python summary.py results/Qwen2.5-7B-Instruct.tsv
```

**Tested 2026-12-30:** verdicts on six invented result sets, rescoring with an invented human sheet, the job script with the model step faked, and `run.py` with Qwen2.5-1.5B-Instruct on CPU using the 7 no-context prompts only. The GPU path and the real Yi and Gemma 3 were first exercised in the NCHC run above. Gemma 3's architecture was checked with a tiny random model (batched and single prompts agree).
