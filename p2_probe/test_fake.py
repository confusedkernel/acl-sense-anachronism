"""Checks probe.py and summary.py on invented passages, labels and vectors with a known answer. Uses no real passage or label.
python test_fake.py CASE DIR     CASE: sense (signal only in the vectors), surface (signal only in the text), noise, leak (signal at layer 0), bias (model ranks rows well but always leans old)"""
import os, subprocess, sys
import numpy as np
case, d = sys.argv[1], os.path.abspath(sys.argv[2]); os.makedirs(d); r = np.random.default_rng(5); here = os.path.dirname(os.path.abspath(__file__))
hz = [chr(0x4e00 + i) for i in range(300)]; I, L, G, M, y = [], [], [], [], []; n = 0
for w, m, o in (("經濟", 22, 83), ("交通", 32, 40), ("發明", 32, 55)):
    for e in [1] * m + [0] * o:
        t = r.choice(hz, 128)
        if case == "surface": t[r.choice(128, 24, False)] = r.choice(hz[:12] if e else hz[12:24], 24)
        n += 1; I.append(f"F{n}\t{w}\t{''.join(t[:64])}\t{''.join(t[64:])}"); L.append(f"F{n}\tlate_qing\t{w}\t{'modern' if e else 'old'}\tllm\t0\tclassical\t0\tW{r.integers(3)}"); G.append(f"F{n}\tG{n // 2}")
        q = r.normal(1.5 * (2 * e - 1)) - (4 if case == "bias" else 0); p = .98 / (1 + np.exp(-q)); M += [f"F{n}\told\t{.98 - p:.5f}\t1\t1", f"F{n}\tmodern\t{p:.5f}\t1\t1", f"F{n}\tnone\t0.02\t1\t1"]; y.append(e)
wr = lambda f, h, x: open(f"{d}/{f}", "w").write(h + "\n" + "\n".join(x) + "\n")
wr("items.tsv", "item_id\tword\tleft\tright", I); wr("labels.tsv", "item_id\tset\tword\tera\tsource\tseen_in_v1\tstyle\ttopic_word\twork", L); wr("groups.tsv", "item_id\tgroup", G); wr("mc.tsv", "item_id\toption\tprob\tshare_of_orders_chosen\tletter_mass", M)
y = np.array(y); nl, dim = 7, 300; axis = r.normal(size=dim); V = {"item_id": np.array([f"F{i+1}" for i in range(n)])}
bag = np.array([[x.count(c) for c in hz] for x in I], float) @ r.normal(size=(300, dim)) * .5
for p in ("target", "end", "mc_target", "mc_answer"):
    h = r.normal(size=(n, nl, dim))
    if case in ("sense", "leak", "bias"): h[:, 1:] += (2 * y - 1)[:, None, None] * axis * .25
    if case == "surface": h[:, 1:] += bag[:, None]
    if p == "target": h[:, 0] = 1. if case != "leak" else h[:, 1]
    V[p] = h.astype(np.float16)
for s in ("left", "full"): V["emb_" + s] = (r.normal(size=(n, dim)) + (bag if case == "surface" else 0)).astype(np.float32)
np.savez(d + "/v.npz", **V); py = sys.executable; k = dict(cwd=here, check=True, stdout=open(d + "/log", "w"))
subprocess.run([py, "probe.py", d + "/v.npz", "--out", d + "/r", "--items", d + "/items.tsv", "--labels", d + "/labels.tsv", "--groups", d + "/groups.tsv", "--repeats", "2", "--shuffles", "10", "--procs", "4"], **k)
s = subprocess.run([py, "summary.py", d + "/r", d + "/mc.tsv"], cwd=here, check=True, capture_output=True, text=True).stdout; open(d + "/summary.txt", "w").write(s)
want = {"sense": "SENSE DECODABLE BEYOND SURFACE CLUES", "bias": "SENSE DECODABLE BEYOND SURFACE CLUES", "surface": "DECODABLE, BUT SURFACE CLUES MAY EXPLAIN IT", "noise": "NOT CLEARLY DECODABLE HERE", "leak": "RUN NOT USABLE"}[case]
got = [x.split(": ", 1)[1].split("   ")[0] for x in s.splitlines() if x.startswith("RESULT")]; print(case, "OK" if got == [want] * 2 else "FAILED", got)
