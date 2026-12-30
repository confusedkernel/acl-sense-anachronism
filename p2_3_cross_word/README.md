# P2.3: cross-word transfer to new domains

**Status 2026-12-30: rules locked; nothing has been run on the new words yet.** Read [RULES.md](RULES.md) first.

`extract.py` saves hidden states (GPU). `transfer.py` trains, tests and applies the rules (CPU); `transfer.py --test shared|generic|perword|oneword` checks known answers on invented vectors. `make_groups.py` built `groups.tsv`.

**Run:** the job in [mc_test_v3](../mc_test_v3/README.md) writes `vectors/Qwen2.5-7B-Instruct.npz` here on NCHC (about 1 GB, ignored by git). Copy it to `vectors/` on rainbow, then:

```bash
M=Qwen2.5-7B-Instruct; nice /home/weiling0318/envs/tte-pilot/bin/python transfer.py vectors/$M.npz | tee results/${M}_summary.txt
```
