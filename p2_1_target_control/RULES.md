# P2.1 target-specificity control: rules

**Locked 2026-12-30 by Tyler, before anything was run on the real passages.** Do not change the conditions, metric, thresholds, layers or rows after seeing results. A changed test is a new version. Labels may change, but only through the human check.

**Question:** P2 found that the old/modern sense can be decoded at the target word (AUROC 0.96). Is that tied to the word itself, or would any token in that position carry the same information about the preceding text?

## Conditions

Same model, passages, labels, groups, folds, probe, penalty choice and middle layers (10 to 18) as [P2](../p2_probe/RULES.md). Input = left context plus one of these; the last token is probed. A separate probe is trained for each condition.

| Condition | Added after the left context | Asks |
|---|---|---|
| target | The word itself | Same as P2 |
| pre | Nothing | Is the sense predictable before the word appears? |
| neutral | 某某 or □ (AUROC averaged) | Does a placeholder gather the context as well? |
| unrelated | 父母, 森林 or 房屋 (AUROC averaged) | Does any ordinary word gather it as well? |

Each replacement is one token for Qwen, as 經濟 and 交通 are, and none changes how the left context is split. The unrelated words have stable senses; 朋友 and 道路 were left out because they are close to senses of 交通, and 文章 because it often appears with old-sense 經濟. Three words are used so that one odd word cannot decide the result.

**target minus pre cannot settle the question alone.** The last token before the word differs from passage to passage, while the target is always the same token, which by itself makes the probe's job easier. The replacements are also a fixed token, so they are the fair comparison.

## Main numbers

Target AUROC minus control AUROC, mean of 經濟 and 交通, all 177 rows as in P2. 95% interval: 5,000 paired resamples of whole groups. Each control is read as:

| Reading | When |
|---|---|
| Higher | Difference ≥ 0.05, interval above 0, and above 0 for both words |
| About the same | Interval entirely between −0.05 and +0.05 |
| Unclear | Anything else |

## Decision, in this order

| Check | Result |
|---|---|
| Layer 0 not exactly 0.50 for any fixed token, shuffled labels outside 0.45 to 0.55, or target AUROC more than 0.02 from P2 | Run not usable |
| Target higher than **both** unrelated and neutral | Specific to the word |
| Target about the same as pre | The preceding text is already enough |
| Target about the same as both unrelated and neutral | Any fixed token does as well |
| Anything else | Undecided |

## Reported only

- Every condition, word and layer, and 發明 (two tokens, so its replacements do not match it exactly).
- The same differences on the 142 rows not used in version 1, and on rows where the word does not already appear in the left context (3 經濟 and 6 交通 rows drop out; in those, a replacement still leaves the real word earlier in the text).

## Limits

- "Specific to the word" means the real word makes the sense easier to decode than these replacements do. It does not show that the model uses it, or that the representation is historical.
- A replacement makes the sentence odd. Some of any difference may come from that, not from the word's own senses.
- Target AUROC is already 0.99 for 經濟, so a strong control leaves little room for a difference. "Undecided" is likely if the controls reach about 0.92.
- We know the P2 results, and this test was designed because of them. Labels are still LLM labels.
