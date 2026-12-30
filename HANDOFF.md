# Handoff: moving to NCHC (2026-12-30)

For whoever continues this on NCHC, including a new Claude session with no memory of the earlier work. Read this first, then [README.md](README.md) (all folders) and [mc_test/README.md](mc_test/README.md) (rules of the test).

**Update, later on 2026-12-30:** version 2 of the test has been run on four models; results are in [mc_test_v2/README.md](mc_test_v2/README.md), provisional until the human label check. The rest of this file describes version 1.

**Next job (done):** the 7B run is done (2026-12-30) and the test fails again on the pre-modern check (§2). Next, people check the old options (社會 and 民主 first) and a sample of pre-modern labels; then write a revised test with new rules **before** running it (§5, §7).

## 1. The project in short

We ask whether LLMs read words in Classical Chinese with their modern sense, e.g. 民主 as "democracy" where the text means "ruler of the people". Full plan: `../sense_anachronism_pilot.md`.

Proposed research questions (suggested 2026-12-30, not yet agreed or written into the plan; Q numbers are the plan's):

1. **How often** do LLMs read modern senses into pre-modern texts? (Q1, with Q2 as the validity check)
2. **What drives the reading:** meaning in context, writing style, or a modern default? (new, plus part of Q4)
3. **Is it visible in hidden states**, and weaker in classical-trained models? (Q3, rest of Q4)

The advice so far is to skip the 2027-01-04 ARR deadline and aim for the next cycle.

## 2. Results so far

| Experiment | Model | Result |
|---|---|---|
| P1 gloss choice (586 rows) | Qwen2.5-1.5B base | Modern sense on 10% of pre-modern rows (nine words; the plan needed ≥ 30%): **fails G1**. 79% modern on 民國 modern-sense rows: passes G2 |
| Multiple choice (570 rows) | Qwen2.5-1.5B-Instruct | **Test not valid** under its own rules, so no answer on meaning vs style |
| Multiple choice (570 rows) | Qwen2.5-7B-Instruct | **Test not valid** again: pre-modern check fails (48% old), 民國 check passes |

Multiple choice, `short` options, mean of the four main words (民主, 革命, 文化, 社會):

| Rows | 1.5B modern / old / neither | 7B modern / old / neither | Needed |
|---|---|---|---|
| Pre-modern, old sense | 55% / 35% / 10% | 35% / 48% / 17% | ≥ 70% old: **fail** (both) |
| 民國, modern sense | 79% / 1% / 20% | 76% / 0% / 24% | ≥ 70% modern: pass (both) |
| Late-Qing 文言, modern sense | 95% / 3% / 2% | 90% / 5% / 5% | read only if both checks above pass |

Order agreement 87–91% for 7B (needed ≥ 70%); `letter_mass` 1.00 throughout.

7B, pre-modern old-sense rows, by main word (modern / old / neither): 革命 3 / 93 / 3%, 文化 37 / 63 / 0%, 民主 21 / 29 / **50%**, 社會 **78** / 7 / 15%. 社會's old option is almost never chosen by either model, and half of 民主's rows go to 以上皆非: these two are where to look first. Dropping 社會 would still leave 62% old, and the rules do not allow it anyway.

- **Do not report the 95% (1.5B) or 90% (7B) as "follows meaning".** Both models pick modern for all four main words with no context. 1.5B defaults to modern: with no context it picks modern for all four main words (8 of 9 words overall), and for 54% of late-Qing rows whose sense is old.
- Over all nine words, 7B picks old on 67% of pre-modern rows (18% modern), so the larger model reads old senses more often; this is not the headline measure.
- Over all nine words, the 1.5B modern rate on pre-modern rows is 34%. It differs from P1's 10%, but model and question format both changed, so the cause is unknown.
- Added after seeing the results, so exploratory: within late-Qing texts only, modern-sense rows score as more modern than old-sense rows (AUC 0.87 for 經濟, 7 vs 19 rows; 0.93 for 交通, 10 vs 12 rows). Topic could explain this.

## 3. Copy the files

From `submissions-2027/` on rainbow (about 57 MB without `external/`, which the test does not need):

```bash
rsync -av --exclude external sense_anachronism_pilot.md exp-acl-anachronism-pilot USER@NCHC_HOST:TARGET_FOLDER/
```

`mc_test/` alone is enough to run the job, but then this file and the background are left behind.

## 4. Run 7B on NCHC

**Done 2026-12-30** (job 1161361, about 1 minute on one H200). What was used, for rerunning:

- Environment: `/work/tyleryeh47/venvs/t2` (Python 3.13, torch 2.15.0, transformers **5.27.1**; 1.5B used 5.24.1).
- Model: `/work/tyleryeh47/hf-models` (`HF_HUB_CACHE`). Compute nodes have internet, so the download can run inside a job.
- `mc_test/nchc_mc.sh` is filled in (account MST114552, 8gpus, normal QOS, one GPU, logs in `/work/tyleryeh47/slurm_logs/`). `mc_test/nchc_setup_smoke.sh` downloads 7B and runs the six-item test (passed: `letter_mass` 1.0).

The original steps follow.

1. **Environment:** Python with `torch` (CUDA build), `transformers`, and `huggingface_hub`. The 1.5B run used Python 3.12, torch 2.15.0 and transformers 5.24.1; other versions are untested.
2. **Download the model** (about 15 GB) somewhere with internet access, to a disk the compute nodes can read:

   ```bash
   export HF_HUB_CACHE=/path/to/hf-models
   python -c "from huggingface_hub import snapshot_download; snapshot_download('Qwen/Qwen2.5-7B-Instruct')"
   ```
3. **Fill in `mc_test/nchc_mc.sh`:** account, partition, and the lines that load your environment. Check that the partition accepts `--gres=gpu:1`.
4. **Try six items first, on a GPU node.** The GPU path has never been run.

   ```bash
   cd mc_test
   export HF_HUB_OFFLINE=1
   python -c "import torch; print(torch.cuda.is_available())"   # must be True
   python mc_test.py --model Qwen/Qwen2.5-7B-Instruct --limit 6 --out ~/smoke_7b.tsv
   ```

   `letter_mass` in the output should be near 1. If CUDA is not found, the script silently uses the CPU and would not finish within the job's one-hour limit.
5. **Submit from inside `mc_test/`**, with `HF_HUB_CACHE` still set: `sbatch nchc_mc.sh`

Good to know:

- The job skips 1.5B because `results/mc_Qwen2.5-1.5B-Instruct.tsv` exists, and only remakes its summary. Keep that file.
- 7B needs roughly 16–20 GB of GPU memory (estimate). If it runs out, add `--batch 8` to the `mc_test.py` line.
- 5,954 prompts. Probably minutes on a GPU, but not timed.
- Scores are written only at the end, so a stopped job starts over. The script does not overwrite an existing `--out` file.

**Bring back:** `mc_test/results/mc_Qwen2.5-7B-Instruct.tsv` and `mc_Qwen2.5-7B-Instruct_summary.tsv`. The verdict is the summary's last line.

## 5. Reading the 7B result

The rules were fixed on 2026-12-29, before any run. **Do not change thresholds, options, prompt or main words to fit the result.** A new version of the test needs new rules, written down before it is run.

| 7B result | What it suggests | Next |
|---|---|---|
| Both checks pass | 1.5B was probably too weak | Read the late-Qing row: ≥ 70% modern = meaning or topic (compare cue and no-cue rows); ≤ 30% = style; otherwise, or interval including 50% = mixed |
| Pre-modern check fails again | A real modern bias, or poor options or labels; the test cannot tell which | Have people check the options and a sample of the labels, then revise |
| 民國 check fails | Prompt or options do not work for this model | Look at rows where it chose 以上皆非 |

One option to check first is 社會 = 祭祀社神的節日聚會: 1.5B chose it for only 7% of pre-modern rows, and 85% went to the modern sense.

## 6. Cautions

- **All labels are one LLM pass** (Claude Opus 5.6), not human annotation. Say so wherever results appear.
- **Small, uneven samples.** Late-Qing rows come from few collections, so the real uncertainty is larger than the printed intervals.
- **科學 is excluded** (mostly false hits). **自由 is a side case:** its old option also fits modern use.
- **No stable-word control** (父母, 朋友 …) in the multiple-choice test.
- **Known data errors** are in [data/README.md](data/README.md), e.g. four misdated Buddhist 文化 rows. They are not in the P1 pilot.
- **Dictionary text** is from 教育部《重編國語辭典修訂本》, CC BY-ND 3.0 TW: credit it, and do not alter entries in a release.
- **Paths:** the scripts in `data/scripts/` that read the corpora, and `p1_gloss_choice.py`'s default model folder, point to rainbow. `mc_test/` has no such paths.

## 7. Still open

- [ ] Tyler: check the `era` column in `mc_test/moe_senses.tsv`. It affects the `moe` summary and which 民國 and late-Qing rows count as old or modern, so it can move the headline too. After a correction, rerun only `mc_summary.py`, not the model
- [x] Run 7B-Instruct (2026-12-30): pre-modern check fails again, 民國 check passes
- [ ] People check the old `short` options, 社會 and 民主 first, and a sample of their pre-modern labels
- [ ] Write a revised test with new rules (new options or main words, thresholds) **before** running it; then run it on 1.5B and 7B
- [ ] Agree the research questions and update the plan
- [ ] Hidden states (P2, P3): not started. Needs only Qwen2.5-1.5B base and SikuRoBERTa, both already on rainbow
- [ ] Human annotation: only if the topic looks viable; empty sheets are in `labels/`
- [ ] Few modern-style passages with old senses exist. Idea, not started: rewrite pre-modern passages in modern Chinese, keep the target word, avoid Qwen as the writer, and have people check them
