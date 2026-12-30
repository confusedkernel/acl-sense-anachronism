"""P1: gloss choice with Qwen2.5-1.5B base. Writes mean log-prob per gloss token.
Uses a GPU when one is visible, otherwise 8 CPU threads.
  python p1_gloss_choice.py --out results/p1_scores.tsv                  # all contexts
  python p1_gloss_choice.py --ids results/p1_pilot_ids.txt --out ...     # listed ctx_ids only
Off rainbow, set HF_HUB_CACHE to a folder that holds Qwen/Qwen2.5-1.5B (HF_HUB_OFFLINE=0 to download)."""
import argparse, csv, os, time
START = lambda p, d=os.getcwd(): os.path.join(d, p)   # --out/--ids are relative to where you run it
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("HF_HUB_CACHE", "/home/weiling0318/hf-models"); os.environ.setdefault("HF_HUB_OFFLINE", "1")
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.set_num_threads(8)
M = "Qwen/Qwen2.5-1.5B"
tok = AutoTokenizer.from_pretrained(M)
model = AutoModelForCausalLM.from_pretrained(M, dtype=torch.float32).eval()
DEV = "cuda" if torch.cuda.is_available() else "cpu"
model.to(DEV)
COLS = ["early1", "early2", "late1", "late2"]
gl = {r["word"]: [r[c] for c in COLS] for r in csv.DictReader(open("p1_glosses.tsv", encoding="utf-8"), delimiter="\t")}
gt = {w: [tok(g + "\n", add_special_tokens=False).input_ids for g in gs] for w, gs in gl.items()}

@torch.inference_mode()
def score(ctx, word):
    p = tok(f"古文：{ctx}\n問：文中的「{word}」是什麼意思？\n答：", return_tensors="pt").input_ids.to(DEV)
    seqs = gt[word]; L = max(map(len, seqs)); n = p.shape[1]
    out = model(p, use_cache=True, logits_to_keep=1)
    first = out.logits[0, -1].log_softmax(-1).cpu()
    cache = out.past_key_values; cache.batch_repeat_interleave(len(seqs))
    ids = torch.tensor([s + [0] * (L - len(s)) for s in seqs]).to(DEV)
    mask = torch.cat([torch.ones(len(seqs), n, dtype=torch.long),
                      torch.tensor([[1] * len(s) + [0] * (L - len(s)) for s in seqs])], 1).to(DEV)
    lp = model(ids, attention_mask=mask, past_key_values=cache).logits.log_softmax(-1).cpu()
    return [(first[s[0]] + sum(lp[i, j, s[j + 1]] for j in range(len(s) - 1))).item() / len(s) for i, s in enumerate(seqs)]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--ids"); ap.add_argument("--out", required=True); args = ap.parse_args()
    args.out = START(args.out); args.ids = args.ids and START(args.ids)
    rows = list(csv.DictReader(open("../data/contexts.tsv", encoding="utf-8"), delimiter="\t"))
    if args.ids:
        keep = set(open(args.ids, encoding="utf-8").read().split()); rows = [r for r in rows if r["ctx_id"] in keep]
    t = time.time()
    with open(args.out, "x", encoding="utf-8") as f:
        f.write("ctx_id\t" + "\t".join(COLS) + "\n")
        for w in gl: f.write(f"PRIOR-{w}\t" + "\t".join(f"{x:.5f}" for x in score(f"……{w}……", w)) + "\n")
        for i, r in enumerate(rows, 1):
            f.write(r["ctx_id"] + "\t" + "\t".join(f"{x:.5f}" for x in score(r["left"] + r["word"] + r["right"], r["word"])) + "\n")
            if i % 50 == 0: f.flush(); print(i, f"{i/(time.time()-t):.1f}/s", flush=True)
    print("done", len(rows), f"{time.time()-t:.0f}s")
main()
