"""python summary.py results/X [--p2 ../p2_probe/results/X]     Applies RULES.md."""
import argparse, os
import numpy as np
from sklearn.metrics import roc_auc_score
from probe import p2
HERE = os.path.dirname(os.path.abspath(__file__)); ap = argparse.ArgumentParser(); ap.add_argument("base"); ap.add_argument("--p2")
ap.add_argument("--items", default=HERE + "/../mc_test_v2/items.tsv"); ap.add_argument("--labels", default=HERE + "/../mc_test_v2/labels.tsv"); a = ap.parse_args()
Z = dict(np.load(a.base + "_scores.npz")); nl = int(Z["layers"]); mid = list(p2.middle(nl)); MAIN = ("經濟", "交通"); W = MAIN + ("發明",); CONDS = [str(c) for c in Z["conds"]]
I = {r["item_id"]: r for r in p2.rd(a.items)}; L = {r["item_id"]: r for r in p2.rd(a.labels)}
FAM = {"target": ["target"], "pre": ["pre"], "neutral": [c for c in CONDS if c.startswith("neutral")], "unrelated": [c for c in CONDS if c.startswith("unrelated")]}
def pairs(s, y): s = np.round(s, 9); d = s[y == 1][:, None] - s[y == 0][None]; return (d > 0) + .5 * (d == 0)
def boot(w, keep=lambda i, w: True):      # AUROC averaged over the middle layers, and over the words of a family
    k = np.array([keep(str(i), w) for i in Z[w + "|ids"]]); y, g = Z[w + "|y"][k], Z[w + "|g"][k]
    P = {c: np.mean([pairs(Z[f"{w}|{c}@{l}"][k], y) for l in mid], 0) for c in CONDS}; P |= {f: np.mean([P[c] for c in cs], 0) for f, cs in FAM.items()}
    u, gi = np.unique(g, return_inverse=True); C = np.random.default_rng(1).multinomial(len(u), np.ones(len(u)) / len(u), 5000)[:, gi].astype(float); A, B = C[:, y == 1], C[:, y == 0]; n = A.sum(1) * B.sum(1); n[n == 0] = np.nan
    return {c: (m.mean(), np.einsum("bi,ij,bj->b", A, m, B, optimize=True) / n) for c, m in P.items()}, f"{y.sum()}/{(1 - y).sum()}"
R = {w: boot(w) for w in W}; ci = lambda b: np.nanpercentile(b, [2.5, 97.5]); f = lambda p, b: "{:.2f} [{:.2f}, {:.2f}]".format(p, *ci(b))
def e(R, ws, c): return np.mean([R[w][0][c][0] for w in ws]), np.mean([R[w][0][c][1] for w in ws], 0)
def d(R, ws, c): x, y = e(R, ws, "target"), e(R, ws, c); return x[0] - y[0], x[1] - y[1]
print(f"Middle layers {mid[0]} to {mid[-1]} of {nl - 1}. AUROC, mean over these layers [95% interval, groups resampled]\n\nCHECKS"); bad = False
for c in CONDS:
    if c != "pre": v = [roc_auc_score(Z[w + "|y"], Z[f"{w}|{c}@0"]) for w in MAIN]; bad |= any(abs(x - .5) > 1e-6 for x in v); print(f"{c}: layer 0 {v[0]:.2f}, {v[1]:.2f} (must be 0.50)")
sh = [float(v) for k, v in Z.items() if "|shuffle" in k and k[:2] in MAIN]; bad |= not .45 <= np.mean(sh) <= .55; print(f"shuffled labels, mean {np.mean(sh):.2f} (must be 0.45 to 0.55)")
if a.p2:
    O = np.load(a.p2 + "_scores.npz"); o = np.mean([[roc_auc_score(O[w + "|y"], O[f"{w}|target@{l}"]) for l in mid] for w in MAIN]); t = e(R, MAIN, "target")[0]; bad |= abs(o - t) > .02; print(f"target here {t:.3f}, in P2 {o:.3f} (must agree within 0.02)")
def read(c):
    x, b = d(R, MAIN, c); lo, hi = ci(b)
    return "HIGHER" if x >= .05 and lo > 0 and all(d(R, [w], c)[0] > 0 for w in MAIN) else "ABOUT THE SAME" if lo > -.05 and hi < .05 else "UNCLEAR"
print("\nMAIN TEST, 經濟 + 交通: target minus control"); V = {c: read(c) for c in ("unrelated", "neutral", "pre")}; print(f"target\t{f(*e(R, MAIN, 'target'))}")
for c in V: print(c, f(*e(R, MAIN, c)), "difference " + f(*d(R, MAIN, c)), ", ".join(f"{w} {d(R, [w], c)[0]:+.2f}" for w in MAIN), V[c], sep="\t")
same = {c for c in V if V[c] == "ABOUT THE SAME"}; hi = {c for c in V if V[c] == "HIGHER"}
if bad: v = "RUN NOT USABLE"
elif {"unrelated", "neutral"} <= hi: v = "SPECIFIC TO THE WORD"
elif "pre" in same: v = "THE PRECEDING TEXT IS ALREADY ENOUGH"
elif {"unrelated", "neutral"} <= same: v = "ANY FIXED TOKEN DOES AS WELL"
else: v = "UNDECIDED"
print(f"RESULT: {v}   (PROVISIONAL until the human label check)\n\nREPORTED ONLY\nAUROC\t經濟+交通\t" + "\t".join(W))
for c in ["target", "pre", "neutral", "unrelated"] + [c for c in CONDS if ":" in c]: print(c, *[f(*e(R, ws, c)) for ws in (MAIN, *[[w] for w in W])], sep="\t")
print("\nTarget minus control\nrows\tmodern/old\tunrelated\tneutral\tpre")
SETS = {"all": lambda i, w: True, "not used in version 1": lambda i, w: L[i]["seen_in_v1"] == "0", "word not already in left context": lambda i, w: w not in I[i]["left"]}
for name, keep in SETS.items():
    Q = {w: boot(w, keep) for w in W}
    for ws in (MAIN, *[[w] for w in W]): print(f"{name}, {'+'.join(ws)}", " + ".join(Q[w][1] for w in ws), *[f(*d(Q, ws, c)) for c in ("unrelated", "neutral", "pre")], sep="\t")
print("\nEvery layer, AUROC\nlayer\t" + "\t".join(f"{w} {c}" for w in W for c in FAM))
for l in range(nl): print(l, *[f"{np.mean([roc_auc_score(Z[w + '|y'], Z[f'{w}|{c}@{l}']) for c in FAM[q]]):.2f}" for w in W for q in FAM], sep="\t")
