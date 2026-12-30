"""POST HOC, 2026-12-30: the locked P2 comparison on subsets of rows, from saved held-out scores (no retraining). Changes no verdict.
python posthoc_subsets.py results/X"""
import csv, sys
import numpy as np
from probe import middle
Z = dict(np.load(sys.argv[1] + "_scores.npz")); mid = list(middle(int(Z["layers"]))); rd = lambda p: {r["item_id"]: r for r in csv.DictReader(open(p, encoding="utf-8"), delimiter="\t")}
I, L = rd("../mc_test_v2/items.tsv"), rd("../mc_test_v2/labels.tsv"); BASE = ["tfidf_left", "emb_left", "topic_left", "style_left", "source"]
def pairs(s, y): s = np.round(s, 9); d = s[y == 1][:, None] - s[y == 0][None]; return (d > 0) + .5 * (d == 0)
def boot(w, keep):
    ids = [str(i) for i in Z[w + "|ids"]]; k = np.array([keep(i, w) for i in ids]); y, g = Z[w + "|y"][k], Z[w + "|g"][k]; P = {b: pairs(Z[f"{w}|{b}"][k], y) for b in BASE}
    P["probe"] = np.mean([pairs(Z[f"{w}|target@{l}"][k], y) for l in mid], 0); u, gi = np.unique(g, return_inverse=True)
    C = np.random.default_rng(1).multinomial(len(u), np.ones(len(u)) / len(u), 5000)[:, gi].astype(float); a, b = C[:, y == 1], C[:, y == 0]; n = a.sum(1) * b.sum(1); n[n == 0] = np.nan
    return {q: (m.mean(), np.einsum("bi,ij,bj->b", a, m, b, optimize=True) / n) for q, m in P.items()}, f"{y.sum()}/{(1 - y).sum()}"
f = lambda p, b: "{:.3f} [{:.3f}, {:.3f}]".format(p, *np.nanpercentile(b, [2.5, 97.5]))
SETS = {"all rows (locked P2)": lambda i, w: True, "not used in version 1": lambda i, w: L[i]["seen_in_v1"] == "0", "word not already in left context": lambda i, w: w not in I[i]["left"], "word nowhere else in passage": lambda i, w: w not in I[i]["left"] + I[i]["right"], "both: not in v1, not in left context": lambda i, w: L[i]["seen_in_v1"] == "0" and w not in I[i]["left"]}
print("rows\tword\tmodern/old\tprobe\tstrongest baseline\tgain")
for name, keep in SETS.items():
    R = {w: boot(w, keep) for w in ("經濟", "交通", "發明")}
    for ws in (("經濟", "交通"), ("經濟",), ("交通",), ("發明",)):
        e = lambda k: (np.mean([R[w][0][k][0] for w in ws]), np.mean([R[w][0][k][1] for w in ws], 0)); p, q = e("probe"), [e(b) for b in BASE]; j = int(np.argmax([x[0] for x in q]))
        print(name, "+".join(ws), " + ".join(R[w][1] for w in ws), f(*p), f"{BASE[j]} {q[j][0]:.3f}", f(p[0] - q[j][0], p[1] - np.max([x[1] for x in q], 0)), sep="\t")
