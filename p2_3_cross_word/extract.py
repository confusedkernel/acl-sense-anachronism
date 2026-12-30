"""python extract.py --model Qwen/Qwen2.5-7B-Instruct --out vectors/X.npz     (as in P2.1, with more words and replacements)
Hidden state of the last token, every layer, for the left context followed by: the word itself, nothing, or a replacement.
The input always stops there. Reads passages only, never the labels."""
import argparse, csv, os, time
import numpy as np, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
HERE = os.path.dirname(os.path.abspath(__file__)); rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"))
ONE, TWO = ["父母", "森林", "房屋"], ["飲食", "草木", "牛馬"]     # replacements of one and two tokens
CONDS = {"target": None, "pre": ""} | {f"un1:{w}": w for w in ONE} | {f"un2:{w}": w for w in TWO}
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--out", required=True); ap.add_argument("--batch", type=int, default=16)
    ap.add_argument("--items", default=HERE + "/../mc_test_v2/items.tsv," + HERE + "/../mc_test_v3/items.tsv"); ap.add_argument("--groups", default=HERE + "/groups.tsv"); a = ap.parse_args()
    if os.path.exists(a.out): raise SystemExit(f"{a.out} exists; not overwriting")
    use = {r["item_id"] for r in rd(a.groups)}; items = [r for f in a.items.split(",") for r in rd(f) if r["item_id"] in use]
    tok = AutoTokenizer.from_pretrained(a.model); pad = tok.pad_token_id if tok.pad_token_id is not None else tok.eos_token_id; enc = lambda s: tok(s, add_special_tokens=False).input_ids
    for c, s in CONDS.items():
        if s: assert len(enc(s)) == (1 if s in ONE else 2), f"unexpected token count for {s}"
    bad = [r["item_id"] for r in items for s in CONDS.values() if s != "" and enc(r["left"] + (s or r["word"])) != enc(r["left"]) + enc(s or r["word"])]
    print("left out, the added word changes how the left context is split:", sorted(set(bad))); assert len(set(bad)) <= 5; items = [r for r in items if r["item_id"] not in bad]
    gpu = torch.cuda.is_available(); print("cuda", gpu, flush=True); t0 = time.time()
    if not gpu: torch.set_num_threads(8)
    model = AutoModelForCausalLM.from_pretrained(a.model, dtype=torch.bfloat16 if gpu else torch.float32).eval().to("cuda" if gpu else "cpu")
    @torch.inference_mode()
    def last(texts):
        ids = [enc(s) for s in texts]; out = [None] * len(ids); order = sorted(range(len(ids)), key=lambda i: len(ids[i]))
        for b in range(0, len(order), a.batch):
            ii = order[b:b + a.batch]; n = max(len(ids[i]) for i in ii)
            x = torch.tensor([[pad] * (n - len(ids[i])) + ids[i] for i in ii], device=model.device); m = torch.tensor([[0] * (n - len(ids[i])) + [1] * len(ids[i]) for i in ii], device=model.device)
            h = model(input_ids=x, attention_mask=m, position_ids=(m.cumsum(-1) - 1).clamp(min=0), output_hidden_states=True, use_cache=False, logits_to_keep=1).hidden_states
            h = torch.stack([k[:, -1].float() for k in h], 1).cpu().numpy()
            for j, i in enumerate(ii): out[i] = h[j]
        v = np.stack(out).astype(np.float16); assert np.isfinite(v).all(), "float16 overflow"; return v
    out = {"item_id": np.array([r["item_id"] for r in items])}; E = model.get_input_embeddings()
    with torch.inference_mode(): out["emb_left"] = np.stack([E(torch.tensor(enc(r["left"]), device=model.device)).float().mean(0).cpu().numpy() for r in items])
    for c, s in CONDS.items(): out[c] = last([r["left"] + (r["word"] if s is None else s) for r in items]); print(c, f"{time.time()-t0:.0f}s", flush=True)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True); np.savez(a.out, **out); print("done", len(items), "passages", len(CONDS), "conditions", out["pre"].shape[1], "layers with embeddings")
if __name__ == "__main__": main()
