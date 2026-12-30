"""python extract.py --model Qwen/Qwen2.5-7B-Instruct --out vectors/X.npz
Hidden states at four places, every layer. Reads passages and options only; never sees the labels.
  target      bare passage, last token of the word. The input stops there, so nothing to its right can leak in
  end         bare passage, last token
  mc_target   version 2 multiple-choice prompt, last token of the word (comes before the options, so option order does not matter)
  mc_answer   same prompt, last token, where the letter is chosen; averaged over the 6 option orders
Also saves emb_left / emb_full: mean input embedding of the context tokens (left of the word / both sides), without the word."""
import argparse, csv, itertools, os, time
import numpy as np, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
HERE = os.path.dirname(os.path.abspath(__file__)); rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"))
def mc_parts(it, o, order):   # same text as ../mc_test_v2/run.py, cut after the word
    a = f"閱讀下面的文字，選出「{it['word']}」在文中的意思。\n\n文字：{it['left']}【{it['word']}"
    b = f"】{it['right']}\n\n" + "\n".join(f"{'ABC'[i]}. {o[j]}" for i, j in enumerate(order)) + "\n\n只回答一個選項的字母。"
    return a, b
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--model", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--items", default=HERE + "/../mc_test_v2/items.tsv"); ap.add_argument("--options", default=HERE + "/../mc_test_v2/options.tsv")
    ap.add_argument("--batch", type=int, default=16); a = ap.parse_args()
    if os.path.exists(a.out): raise SystemExit(f"{a.out} exists; not overwriting")
    opts = {r["word"]: [r["old"], r["modern"], "以上皆非"] for r in rd(a.options)}
    items = [r for r in rd(a.items) if not r["item_id"].startswith("NOCTX")]
    tok = AutoTokenizer.from_pretrained(a.model); pad = tok.pad_token_id if tok.pad_token_id is not None else tok.eos_token_id
    gpu = torch.cuda.is_available(); print("cuda", gpu, flush=True)
    if not gpu: torch.set_num_threads(8)
    model = AutoModelForCausalLM.from_pretrained(a.model, dtype=torch.bfloat16 if gpu else torch.float32).eval().to("cuda" if gpu else "cpu")
    enc = lambda s: tok(s, add_special_tokens=False).input_ids; t0 = time.time()
    @torch.inference_mode()
    def last(texts):            # -> texts x (layers + 1) x width; layer 0 = input embeddings, last = after the final norm
        ids = [enc(s) for s in texts]; out = [None] * len(ids); order = sorted(range(len(ids)), key=lambda i: len(ids[i]))
        for b in range(0, len(order), a.batch):
            ii = order[b:b + a.batch]; n = max(len(ids[i]) for i in ii)
            x = torch.tensor([[pad] * (n - len(ids[i])) + ids[i] for i in ii], device=model.device)
            m = torch.tensor([[0] * (n - len(ids[i])) + [1] * len(ids[i]) for i in ii], device=model.device)
            h = model(input_ids=x, attention_mask=m, position_ids=(m.cumsum(-1) - 1).clamp(min=0), output_hidden_states=True, use_cache=False, logits_to_keep=1).hidden_states
            h = torch.stack([k[:, -1].float() for k in h], 1).cpu().numpy()
            for j, i in enumerate(ii): out[i] = h[j]
        return np.stack(out)
    def mean_emb(texts):
        E = model.get_input_embeddings()
        with torch.inference_mode(): return np.stack([E(torch.tensor(enc(s), device=model.device)).float().mean(0).cpu().numpy() for s in texts])
    def chat(s): return tok.apply_chat_template([{"role": "user", "content": s}], tokenize=False, add_generation_prompt=True)
    out = {"item_id": np.array([r["item_id"] for r in items])}
    out["target"] = last([r["left"] + r["word"] for r in items]); print("target", f"{time.time()-t0:.0f}s", flush=True)
    out["end"] = last([r["left"] + r["word"] + r["right"] for r in items]); print("end", flush=True)
    pre = []
    for r in items:
        x, y = mc_parts(r, opts[r["word"]], (0, 1, 2)); s = chat(x + y); assert s.count(x) == 1; pre.append(s[:s.index(x) + len(x)])
    out["mc_target"] = last(pre); print("mc_target", flush=True)
    out["mc_answer"] = sum(last([chat("".join(mc_parts(r, opts[r["word"]], o))) for r in items]) for o in itertools.permutations(range(3))) / 6
    out["emb_left"] = mean_emb([r["left"] for r in items])
    out["emb_full"] = np.stack([mean_emb([r["left"], r["right"]]) for r in items]).mean(1)
    for k, v in out.items():
        if k != "item_id": assert np.isfinite(v).all(), k; out[k] = v.astype(np.float32 if k.startswith("emb") else np.float16); assert np.isfinite(out[k]).all(), k + " overflows float16"
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True); np.savez(a.out, **out)
    print("done", len(items), "passages", out["target"].shape[1], "layers with embeddings", f"{time.time()-t0:.0f}s")
if __name__ == "__main__": main()
