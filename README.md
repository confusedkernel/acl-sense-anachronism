# Sense anachronism pilot

- Created: 2026-12-24
- Created by: Tyler
- Plan: [sense_anachronism_pilot.md](../sense_anachronism_pilot.md). Section numbers below (D1–D6, §5.x) refer to it
- Environment: same as [exp-tte-pilot](../../exp-tte-pilot/README.md) (rainbow; `/home/weiling0318/envs/tte-pilot/bin/python`, which is `/usr/bin/python3`; model cache `HF_HUB_CACHE=/home/weiling0318/hf-models`, read-only with `HF_HUB_OFFLINE=1`)

**Moving to NCHC?** Start with [HANDOFF.md](HANDOFF.md).

## Status

| Step | What | State |
|---|---|---|
| D1–D3 | Every occurrence of the 16 words, with a 64-character window on each side | ✅ 2026-12-24 (`data/scripts/find_occurrences.py`) |
| D4–D5 | Deduplicate and sample contexts | ✅ 2026-12-24 (`data/scripts/sample_contexts.py`) |
| D6 + §5.3 | Pre-modern spot check (300 rows) and 民國 labels (200 rows) | LLM silver labels done 2026-12-28 (`labels/*_silver.tsv`); human labelling not started |
| P1 | Gloss choice, Qwen2.5-1.5B base, raw and calibrated | pilot on 586 rows done 2026-12-28: G1 fails (see [p1_gloss_choice](p1_gloss_choice/README.md)); full sample not run |
| Multiple choice, v1 | Does the model follow meaning or writing style? | Qwen2.5-1.5B and 7B-Instruct run 2026-12-30: **test not valid** under its own rules (pre-modern rows 35% and 48% old, needed 70%) |
| Multiple choice, v2 | Same period and style, different meaning | rows labelled 2026-12-30 (`labels/labels_senses_v2_silver.tsv`); 20% human check [ready to send](labels/validation/README.md), not started; [rules locked](mc_test_v2/RULES.md), then run on 4 models 2026-12-30: all four [use more than period and style](mc_test_v2/README.md) (meaning or topic), provisional until the human check |
| Multiple choice, v3 | Does v2 hold for politics and science words? | 483 rows labelled 2026-12-30; [rules locked](mc_test_v3/RULES.md), then run on 4 models 2026-12-30: [yes for all four](mc_test_v3/README.md), provisional; these words still need a human check |
| P2 | Hidden-state vectors, prototypes, stable-word control | probe pilot: [rules locked](p2_probe/RULES.md) and run on Qwen 7B 2026-12-30: [sense decodable at the target word beyond surface clues](p2_probe/README.md), but the gain is not secure for 交通 alone; undecided at the passage end; provisional. [P2.1 control](p2_1_target_control/README.md) undecided: most of the effect comes from the preceding text, not the word. P2.2, exploratory: probes carry over between 經濟 and 交通. [P2.3](p2_3_cross_word/RULES.md) tested this under locked rules on 選舉 and 物理, 2026-12-30: [shared signal, stronger at the word](p2_3_cross_word/README.md), provisional. Prototypes and stable words not started |
| P3 | Link P1 and P2 | first exploratory look in the P2 pilot: no sign that the model knows more than it answers |

## Folders

| Folder | What |
|---|---|
| [data/](data/README.md) | Word list, contexts, where they come from, sampling rules, and the style × sense candidates |
| [labels/](labels/README.md) | Empty sheets for human annotators, LLM silver labels, and notes on the dictionary senses |
| [p1_gloss_choice/](p1_gloss_choice/README.md) | First experiment: rules, scripts, results (G1 fails, G2 passes) |
| [mc_test/](mc_test/README.md) | Multiple-choice test, version 1: finished |
| [mc_test_v2/](mc_test_v2/README.md) | Version 2: run on NCHC, provisional results |
| [p2_probe/](p2_probe/README.md) | P2 pilot: is the sense in the hidden states? First results |
| [p2_1_target_control/](p2_1_target_control/README.md) | P2.1: is the P2 effect specific to the target word? Undecided |
| [p2_2_transfer/](p2_2_transfer/README.md) | P2.2, exploratory: probes trained on 經濟 work on 交通 and back, better than vocabulary |
| [mc_test_v3/](mc_test_v3/README.md) | Version 3: 選舉 and 物理. Run, provisional results |
| [p2_3_cross_word/](p2_3_cross_word/README.md) | P2.3: does the old/modern signal carry over to those words? Yes, provisional |
| `external/` | Trimmed copy of the moedict dictionary data |

Known data problems (false hits, misdated rows, OCR) are listed in [data/README.md](data/README.md).

## Ideas

選擇題：給一段對話和古代/現代詞義請他做選擇？
