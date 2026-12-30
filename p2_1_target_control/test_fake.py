"""python test_fake.py CASE DIR     Known-answer checks on invented vectors and labels. CASE: specific, generic, before, noise, leak"""
import os, subprocess, sys
import numpy as np
from extract import CONDS
case, d = sys.argv[1], os.path.abspath(sys.argv[2]); os.makedirs(d); r = np.random.default_rng(7); here = os.path.dirname(os.path.abspath(__file__)); I, L, G, y = [], [], [], []; n = 0
for w, m, o in (("經濟", 22, 83), ("交通", 32, 40), ("發明", 32, 55)):
    for e in [1] * m + [0] * o: n += 1; I.append(f"F{n}\t{w}\t甲乙\t丙丁"); L.append(f"F{n}\tlate_qing\t{w}\t{'modern' if e else 'old'}\tllm\t{n % 2}\tclassical\t0\tW1"); G.append(f"F{n}\tG{n // 2}"); y.append(e)
wr = lambda f, h, x: open(f"{d}/{f}", "w").write(h + "\n" + "\n".join(x) + "\n")
wr("items.tsv", "item_id\tword\tleft\tright", I); wr("labels.tsv", "item_id\tset\tword\tera\tsource\tseen_in_v1\tstyle\ttopic_word\twork", L); wr("groups.tsv", "item_id\tgroup", G)
y = np.array(y); ax = r.normal(size=200) * .3; on = {"specific": ["target"], "generic": [c for c in CONDS if c != "pre"], "before": list(CONDS), "leak": ["target"], "noise": []}[case]; V = {"item_id": np.array([f"F{i+1}" for i in range(n)])}
for c in CONDS:
    h = r.normal(size=(n, 7, 200)); h[:, 1:] += (2 * y - 1)[:, None, None] * ax * (c in on); h[:, 0] = h[:, 1] if case == "leak" or c == "pre" else 1.; V[c] = h.astype(np.float16)
np.savez(d + "/v.npz", **V); k = dict(cwd=here, check=True, capture_output=True, text=True); py = sys.executable
subprocess.run([py, "probe.py", d + "/v.npz", "--out", d + "/r", "--labels", d + "/labels.tsv", "--groups", d + "/groups.tsv", "--repeats", "2", "--shuffles", "10", "--procs", "3"], **k)
s = subprocess.run([py, "summary.py", d + "/r", "--items", d + "/items.tsv", "--labels", d + "/labels.tsv"], **k).stdout; open(d + "/summary.txt", "w").write(s); got = [x for x in s.splitlines() if x.startswith("RESULT")][0][8:].split("   ")[0]
want = {"specific": ["SPECIFIC TO THE WORD"], "generic": ["ANY FIXED TOKEN DOES AS WELL"], "before": ["THE PRECEDING TEXT IS ALREADY ENOUGH"], "leak": ["RUN NOT USABLE"], "noise": ["UNDECIDED", "THE PRECEDING TEXT IS ALREADY ENOUGH", "ANY FIXED TOKEN DOES AS WELL"]}[case]
print(case, "OK" if got in want else "FAILED", got)
