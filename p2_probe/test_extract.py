"""Checks extract.py with invented passages. python test_extract.py MODEL (a small model is enough)"""
import csv, itertools, os, re, subprocess, sys, tempfile
import numpy as np, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
here = os.path.dirname(os.path.abspath(__file__)); from extract import mc_parts
rows = [("T1", "經濟", "某年某月有客自遠方來言其鄉人皆善", "之道而不得其傳聞者歎息久之"), ("T2", "經濟", "某年某月有客自遠方來言其鄉人皆善", "一二三四五六七八九十"), ("T3", "交通", "甲乙二村相距甚近其民常相", "往來無間"),
        ("T4", "發明", "先生講學於山中弟子問其義乃為之", "明日又講一章弟子皆喜而退各記所聞以示後之來者"), ("T5", "交通", "道", "便")]
d = tempfile.mkdtemp(); open(d + "/i.tsv", "w").write("item_id\tword\tleft\tright\n" + "".join("\t".join(r) + "\n" for r in rows))
subprocess.run([sys.executable, here + "/extract.py", "--model", sys.argv[1], "--out", d + "/v.npz", "--items", d + "/i.tsv", "--batch", "4"], check=True, stdout=subprocess.DEVNULL)
V = np.load(d + "/v.npz"); tok = AutoTokenizer.from_pretrained(sys.argv[1]); m = AutoModelForCausalLM.from_pretrained(sys.argv[1], dtype=torch.float32).eval()
def hs(s):
    with torch.inference_mode(): return np.stack([h[0].numpy() for h in m(torch.tensor([tok(s, add_special_tokens=False).input_ids]), output_hidden_states=True).hidden_states])
def near(a, b, name): e = np.abs(a - b).max() / np.abs(b).max(); print(name, f"max relative difference {e:.1e}", "OK" if e < 5e-3 else "FAILED")
opts = {r["word"]: [r["old"], r["modern"], "以上皆非"] for r in csv.DictReader(open(here + "/../mc_test_v2/options.tsv", encoding="utf-8"), delimiter="\t")}
src = open(here + "/../mc_test_v2/run.py", encoding="utf-8").read(); ns = dict(tok=tok, opts={k: list(zip(("old", "modern", "none"), v)) for k, v in opts.items()}); exec(re.search(r"def prompt\(.*?\n(?=enc)", src, re.S)[0], ns)
same = True
for i, (n, w, l, r) in enumerate(rows):
    full = hs(l + w + r); near(V["end"][i], full[:, -1], n + " end, batched vs alone")
    cut, whole = (tok(x, add_special_tokens=False).input_ids for x in (l + w, l + w + r)); near(V["target"][i], hs(l + w)[:, -1], n + " target, batched vs alone")
    if whole[:len(cut)] == cut: near(V["target"][i], full[:, len(cut) - 1], n + " target, cut passage vs full passage")
    else: print(n, "right-hand text merges into the word's last token (明|明日), so only the cut passage is safe", "OK" if n == "T4" else "FAILED")
    it = dict(word=w, left=l, right=r); ps = [ns["prompt"](it, o) for o in itertools.permutations(range(3))]
    same &= all(p == tok.apply_chat_template([{"role": "user", "content": "".join(mc_parts(it, opts[w], o))}], tokenize=False, add_generation_prompt=True) for p, o in zip(ps, itertools.permutations(range(3))))
    near(V["mc_answer"][i], np.mean([hs(p)[:, -1] for p in ps], 0), n + " mc_answer")
print("prompt identical to mc_test_v2/run.py", "OK" if same else "FAILED")
print("same left context, different right context: target identical", "OK" if np.allclose(V["target"][0], V["target"][1], rtol=1e-2, atol=1e-2) else "FAILED", "| end differs", "OK" if not np.allclose(V["end"][0], V["end"][1], atol=1e-2) else "FAILED")
