# Multiple-choice test, version 2

Same period and source, different meaning: does the model's answer change with the sense? **Read [RULES.md](RULES.md) first: locked 2026-12-30, before any run.**

| File | What |
|---|---|
| `RULES.md` | Metric, thresholds, rows, models |
| `items.tsv`, `options.tsv` | All the models see: 427 passages, 7 no-context prompts, and the answer options |
| `labels.tsv` | Senses, used only for scoring |
| `make_items.py` | Builds `items.tsv` and `labels.tsv` from `../labels/` |
| `run.py`, `summary.py`, `nchc.sh` | Run a model, apply the rules, do both for all four models |

**Run on NCHC**, after `git pull`, from inside this folder: `sbatch nchc.sh`. It downloads Yi-1.5-9B-Chat (about 18 GB) and gemma-3-12b-it (about 24 GB) the first time.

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

**Tested 2026-12-30:** verdicts on six invented result sets, rescoring with an invented human sheet, the job script with the model step faked, and `run.py` with Qwen2.5-1.5B-Instruct on CPU using the 7 no-context prompts only. Not tested: the GPU path of this script, and the real Yi and Gemma 3. Gemma 3's architecture was checked with a tiny random model (batched and single prompts agree).
