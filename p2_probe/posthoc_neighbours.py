"""POST HOC, 2026-12-30, written after seeing the locked P2 result; not part of RULES.md and changes no verdict.
Do the few characters just before the word explain the target probe? Baselines limited to the last k characters of left context.
python posthoc_neighbours.py results/X"""
import csv, os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ.setdefault(v, "1")
import numpy as np
from multiprocessing import Pool
from probe import cv, middle
Z = dict(np.load(sys.argv[1] + "_scores.npz")); mid = list(middle(int(Z["layers"]))); W = ("經濟", "交通", "發明")
T = {r["item_id"]: r["left"] for r in csv.DictReader(open("../mc_test_v2/items.tsv", encoding="utf-8"), delimiter="\t")}
def near(l, k): return "".join(chr(0xE000 + i) + c for i, c in enumerate(l[::-1][:k]))      # position mark + character, nearest first
F = {f"last {k}": (lambda l, k=k: l[-k:]) for k in (2, 4, 8, 16)}
F["last 4, with position"] = lambda l: near(l, 4); F["all 64 + last 4 with position"] = lambda l: l + near(l, 4)
def run(j): w, k = j; return cv(None, Z[w + "|y"], Z[w + "|g"], 10, 0, [F[k](T[str(i)]) for i in Z[w + "|ids"]])
def pairs(s, y): s = np.round(s, 9); d = s[y == 1][:, None] - s[y == 0][None]; return (d > 0) + .5 * (d == 0)
if __name__ == "__main__":
    J = [(w, k) for w in W for k in F]
    with Pool(12) as p: S = dict(zip(J, p.map(run, J, chunksize=1)))
    R = {}
    for w in W:
        y, g = Z[w + "|y"], Z[w + "|g"]; u, gi = np.unique(g, return_inverse=True); C = np.random.default_rng(1).multinomial(len(u), np.ones(len(u)) / len(u), 5000)[:, gi].astype(float); a, b = C[:, y == 1], C[:, y == 0]
        P = {k: pairs(S[w, k], y) for k in F}; P["tfidf_left"] = pairs(Z[w + "|tfidf_left"], y); P["probe, middle layers"] = np.mean([pairs(Z[f"{w}|target@{l}"], y) for l in mid], 0); P["probe, layer 1"] = pairs(Z[w + "|target@1"], y)
        R[w] = {k: (m.mean(), np.einsum("bi,ij,bj->b", a, m, b, optimize=True) / (a.sum(1) * b.sum(1))) for k, m in P.items()}
    f = lambda p, b: "{:.2f} [{:.2f}, {:.2f}]".format(p, *np.nanpercentile(b, [2.5, 97.5])); e = lambda ws, k: (np.mean([R[w][k][0] for w in ws]), np.mean([R[w][k][1] for w in ws], 0))
    print("AUROC\t經濟+交通\t" + "\t".join(W) + "\tprobe (middle layers) minus this, 經濟+交通")
    q = e(W[:2], "probe, middle layers")
    for k in R["經濟"]: m = e(W[:2], k); print(k, f(*m), *[f(*e([w], k)) for w in W], f(q[0] - m[0], q[1] - m[1]), sep="\t")
