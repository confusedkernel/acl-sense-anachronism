"""Multiple-choice sense test. Needs mc_items.tsv, mc_short_glosses.tsv, moe_senses.tsv next to this script.
  python mc_test.py --model Qwen/Qwen2.5-1.5B-Instruct --out results/mc_qwen2.5-1.5b-instruct.tsv
Options are never marked old or modern. Every option is shown in every position:
  short: 1 old + 1 modern gloss of similar length + 以上皆非, all 6 orders
  moe:   all dictionary senses + 以上皆非, all rotations of one seeded shuffle
Output: one row per item, option set and option, with its probability averaged over the orders."""
import argparse, csv, itertools, os, random, time
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

ap = argparse.ArgumentParser()
ap.add_argument("--model", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--batch", type=int, default=32); ap.add_argument("--limit", type=int)
ap.add_argument("--sets", default="short,moe"); a = ap.parse_args()
a.out = os.path.abspath(a.out); os.chdir(os.path.dirname(os.path.abspath(__file__)))
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"))
NONE = ("none", "以上皆非")
opts = {("short", r["word"]): [("old", r["old"]), ("modern", r["modern"]), NONE] for r in rd("mc_short_glosses.tsv")}
for r in rd("moe_senses.tsv"): opts.setdefault(("moe", r["word"]), []).append((r["sense_id"], r["definition"]))
for k in opts:
    if k[0] == "moe": opts[k].append(NONE)

def orders(kind, word):
    n = len(opts[kind, word])
    if kind == "short": return list(itertools.permutations(range(n)))
    p = list(range(n)); random.Random("moe" + word).shuffle(p)
    return [p[i:] + p[:i] for i in range(n)]

tok = AutoTokenizer.from_pretrained(a.model); tok.padding_side = "left"
if tok.pad_token is None: tok.pad_token = tok.eos_token
gpu = torch.cuda.is_available()
if not gpu: torch.set_num_threads(8)
model = AutoModelForCausalLM.from_pretrained(a.model, dtype=torch.bfloat16 if gpu else torch.float32).eval()
model.to("cuda" if gpu else "cpu")
LET = "ABCDEFGHIJ"
lid = [tok.encode(c, add_special_tokens=False) for c in LET]; assert all(len(x) == 1 for x in lid); lid = [x[0] for x in lid]

def prompt(it, kind, order):
    o = opts[kind, it["word"]]
    q = (f"閱讀下面的文字，選出「{it['word']}」在文中的意思。\n\n文字：{it['left']}【{it['word']}】{it['right']}\n\n"
         + "\n".join(f"{LET[i]}. {o[j][1]}" for i, j in enumerate(order)) + "\n\n只回答一個選項的字母。")
    return tok.apply_chat_template([{"role": "user", "content": q}], tokenize=False, add_generation_prompt=True)

items = rd("mc_items.tsv")
if a.limit: items = items[::max(1, len(items) // a.limit)][:a.limit]
jobs = [(n, k, o, prompt(it, k, o)) for n, it in enumerate(items) for k in a.sets.split(",") for o in orders(k, it["word"])]
idx = sorted(range(len(jobs)), key=lambda i: len(jobs[i][3])); res = {}; t = time.time()
with torch.inference_mode():
    for b in range(0, len(idx), a.batch):
        ii = idx[b:b + a.batch]
        e = tok([jobs[i][3] for i in ii], return_tensors="pt", padding=True, add_special_tokens=False).to(model.device)
        pos = (e.attention_mask.cumsum(-1) - 1).clamp(min=0)
        lp = model(**e, position_ids=pos, logits_to_keep=1).logits[:, -1].float().softmax(-1)[:, lid].cpu()
        for i, p in zip(ii, lp): res[i] = p[:len(jobs[i][2])]
        if b // a.batch % 20 == 0: print(f"{b + len(ii)}/{len(idx)} {time.time() - t:.0f}s", flush=True)
agg = {}
for i, (n, k, o, _) in enumerate(jobs):
    p = res[i]; mass = p.sum().item(); p = p / p.sum()
    d = agg.setdefault((n, k), {"p": [0.0] * len(o), "top": [0] * len(o), "mass": 0.0, "N": 0})
    for s, j in enumerate(o): d["p"][j] += p[s].item()
    d["top"][o[int(p.argmax())]] += 1; d["mass"] += mass; d["N"] += 1
with open(a.out, "x", encoding="utf-8") as f:
    f.write("item_id\toption_set\toption\tprob\tshare_of_orders_chosen\tletter_mass\n")
    for (n, k), d in sorted(agg.items()):
        for j, (oid, _) in enumerate(opts[k, items[n]["word"]]):
            f.write(f"{items[n]['item_id']}\t{k}\t{oid}\t{d['p'][j]/d['N']:.5f}\t{d['top'][j]/d['N']:.3f}\t{d['mass']/d['N']:.4f}\n")
print("done", len(jobs), "prompts", f"{time.time() - t:.0f}s")
