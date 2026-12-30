"""python posthoc.py vectors/X.npz     POST HOC, not in RULES.md; cannot change the verdict. Same training as the main test.
Each new word alone, and only pairs of one modern and one old passage from the same text (`work`)."""
import sys
from collections import Counter
from multiprocessing import Pool
import transfer as t, numpy as np       # transfer first: it limits threads
from sklearn.feature_extraction.text import TfidfVectorizer
V = dict(np.load(sys.argv[1])); at = {i: n for n, i in enumerate(V["item_id"])}; grp = {r["item_id"]: r["group"] for r in t.rd(t.H + "/groups.tsv")}; it = {r["item_id"]: r for f in ("2", "3") for r in t.rd(t.H + f"/../mc_test_v{f}/items.tsv")}
lab = [r for r in t.rd(t.H + "/../mc_test_v2/labels.tsv") if r["word"] in t.TRAIN and r["set"] == "late_qing"] + [r for r in t.rd(t.H + "/../mc_test_v3/labels.tsv") if r["use"] == "1"]; D = {}
for w in t.TRAIN + t.NEW:
    x = [r for r in lab if r["word"] == w and r["era"] in ("old", "modern") and r["item_id"] in at]; D[w] = tuple(map(np.array, ([at[r["item_id"]] for r in x], [int(r["era"] == "modern") for r in x], [grp[r["item_id"]] for r in x], [r.get("work", "") for r in x])))
left = [it[i]["left"] for i in V["item_id"]]; J, K = [], []
for w in t.NEW:
    n, z, h, _ = D[w]; P = [(D[a][0][k], D[a][1][k], D[a][2][k], np.array([a] * k.sum())) for a in t.TRAIN for k in [~np.isin(D[a][2], h)]]; idx, y, g, wd = map(np.concatenate, zip(*P))
    v = TfidfVectorizer(analyzer="char", ngram_range=(1, 3), min_df=2, sublinear_tf=True); A = v.fit_transform([left[i] for i in idx]).toarray(); X = [("tfidf", A, v.transform([left[i] for i in n]).toarray()), ("emb", V["emb_left"][idx], V["emb_left"][n])]
    X += [(c, V[c][idx, l], V[c][n, l]) for c in ["target", "pre"] + t.UN[2 if w in t.TWO else 1] for l in t.middle(V["pre"].shape[1])]
    for c, a, b in X: J.append((a, y, wd, g, b, 0)); K.append((w, "unrelated" if c[:2] == "un" else c))
with Pool(16) as p: R = p.map(t.score, J)
for w in t.NEW:
    y, g, src = D[w][1:]; M = {c: np.mean([t.pairs(s, y) for s, k in zip(R, K) if k == (w, c)], 0) for c in ("target", "unrelated", "pre", "tfidf", "emb")}; B = t.boot(M, y, g)
    print(f"\n{w}: word itself minus", *[f"{c} {t.F(B['target'] - B[c])}" for c in list(M)[1:]], sep="\t")
    S = src[y == 1][:, None] == src[y == 0][None]; b = Counter(src[y == 1]), Counter(src[y == 0]); print("modern/old by text:", ", ".join(f"{s} {b[0][s]}/{b[1][s]}" for s in sorted(b[0] | b[1], key=lambda s: -(b[0] + b[1])[s])))
    u, gi = np.unique(g, return_inverse=True); C = np.random.default_rng(1).multinomial(len(u), np.ones(len(u)) / len(u), 5000)[:, gi].astype(float); C = np.vstack([np.ones(len(y)), C]); a, o = C[:, y == 1], C[:, y == 0]; q = lambda m: np.einsum("bi,ij,bj->b", a, m, o, optimize=True); n = q(S * 1.); n[n == 0] = np.nan
    W = {c: q(m * S) / n for c, m in M.items()}; print(f"same-text pairs only ({S.sum()} of {S.size}):", *[f"{c} {t.F(v)}" for c, v in W.items()], f"word itself minus unrelated {t.F(W['target'] - W['unrelated'])}", sep="\t")
