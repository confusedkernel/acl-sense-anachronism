"""python run.py --model Qwen/Qwen2.5-7B-Instruct --out results/X.tsv
Reads items.tsv and options.tsv only: the models and this script never see the labels.
Every item gets one old gloss, one modern gloss and 以上皆非 in all 6 orders, not marked as old or modern."""
import argparse, collections, csv, itertools, os, time
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--out", required=True)
ap.add_argument("--batch", type=int, default=32); ap.add_argument("--only", help="run only item ids starting with this")
a = ap.parse_args(); a.out = os.path.abspath(a.out); os.chdir(os.path.dirname(os.path.abspath(__file__)))
if os.path.exists(a.out): raise SystemExit(f"{a.out} exists; not overwriting")
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"))
opts = {r["word"]: [("old", r["old"]), ("modern", r["modern"]), ("none", "以上皆非")] for r in rd("options.tsv")}
tok = AutoTokenizer.from_pretrained(a.model); tok.padding_side = "left"
if tok.pad_token is None: tok.pad_token = tok.eos_token
gpu = torch.cuda.is_available(); print("cuda", gpu, flush=True)
if not gpu: torch.set_num_threads(8)
model = AutoModelForCausalLM.from_pretrained(a.model, dtype=torch.bfloat16 if gpu else torch.float32).eval().to("cuda" if gpu else "cpu")
def prompt(it, order):
    o = opts[it["word"]]
    q = (f"閱讀下面的文字，選出「{it['word']}」在文中的意思。\n\n文字：{it['left']}【{it['word']}】{it['right']}\n\n"
         + "\n".join(f"{'ABC'[i]}. {o[j][1]}" for i, j in enumerate(order)) + "\n\n只回答一個選項的字母。")
    return tok.apply_chat_template([{"role": "user", "content": q}], tokenize=False, add_generation_prompt=True)
enc = lambda s: tok(s, add_special_tokens=False).input_ids
items = [r for r in rd("items.tsv") if not a.only or r["item_id"].startswith(a.only)]
jobs = [(n, o, prompt(it, o)) for n, it in enumerate(items) for o in itertools.permutations(range(3))]
# the letter's token as it appears right after the prompt (tokenizers differ in how they treat a lone letter)
base = enc(jobs[0][2]); lid = []
for c in "ABC":
    x = enc(jobs[0][2] + c); assert x[:-1] == base, "the letter is not a single separate token for this model"; lid.append(x[-1])
assert len(set(lid)) == 3; print("letter tokens", tok.convert_ids_to_tokens(lid), flush=True)
idx = sorted(range(len(jobs)), key=lambda i: len(jobs[i][2])); res = {}; t = time.time()
with torch.inference_mode():
    for b in range(0, len(idx), a.batch):
        ii = idx[b:b + a.batch]
        e = tok([jobs[i][2] for i in ii], return_tensors="pt", padding=True, add_special_tokens=False).to(model.device)
        pos = (e.attention_mask.cumsum(-1) - 1).clamp(min=0)
        p = model(input_ids=e.input_ids, attention_mask=e.attention_mask, position_ids=pos, logits_to_keep=1).logits[:, -1].float().softmax(-1)[:, lid].cpu()
        for i, q in zip(ii, p): res[i] = q
        if b // a.batch % 20 == 0: print(f"{b + len(ii)}/{len(idx)} {time.time() - t:.0f}s", flush=True)
agg = collections.defaultdict(lambda: [[0.0] * 3, [0] * 3, 0.0])
for i, (n, o, _) in enumerate(jobs):
    p = res[i]; m = p.sum().item(); d = agg[n]; d[2] += m / 6
    for s, j in enumerate(o): d[0][j] += (p[s] / m).item() / 6
    d[1][o[int(p.argmax())]] += 1
with open(a.out, "x", encoding="utf-8") as f:
    f.write("item_id\toption\tprob\tshare_of_orders_chosen\tletter_mass\n")
    for n, (p, c, m) in sorted(agg.items()):
        for j, k in enumerate(("old", "modern", "none")): f.write(f"{items[n]['item_id']}\t{k}\t{p[j]:.5f}\t{c[j]/6:.3f}\t{m:.4f}\n")
print("done", len(jobs), "prompts", f"{time.time() - t:.0f}s")
