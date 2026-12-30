"""python transfer.py          Runs PLAN.md, prints the summary. CPU only.
python transfer.py --test   Known-answer check on invented vectors."""
import csv, importlib.util, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sp = importlib.util.spec_from_file_location("p2", H + "/../p2_probe/probe.py"); p2 = importlib.util.module_from_spec(sp); sp.loader.exec_module(p2)
import numpy as np
from multiprocessing import Pool
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold
TEST = "--test" in sys.argv; UN = ["unrelated:父母", "unrelated:森林", "unrelated:房屋"]; C4 = ["target"] + UN; W = ["經濟", "交通", "發明"]; REP = 2 if TEST else 10
def fit(A, y, g, seed):     # returns a scorer for centred rows; same steps as p2.one
    s = A.std(0); s[s < 1e-6] = np.inf; A = A / s; U, S, Vt = np.linalg.svd(A, full_matrices=False); k = S > 1e-8 * max(S[0], 1e-12); m = p2.fit(U[:, k] * S[k], y, g, seed); V = Vt[k].T
    return lambda B: m.decision_function((B / s) @ V)
def within(j):
    X, y, g = j; X = {c: v.astype(np.float64) for c, v in X.items()}; Z = {(a, b): np.zeros(len(y)) for a in X for b in X}
    for r in range(REP):
        for tr, te in StratifiedGroupKFold(5, shuffle=True, random_state=r).split(y, y, g):
            mu = {c: v[tr].mean(0) for c, v in X.items()}
            for a in X:
                f = fit(X[a][tr] - mu[a], y[tr], g[tr], r)
                for b in X: Z[a, b][te] += f(X[b][te] - mu[b]) / REP
    return Z
def across(j):
    A, y, g, B = j; A, B = A.astype(np.float64), B.astype(np.float64); return fit(A - A.mean(0), y, g, 0)(B - B.mean(0))
def pairs(s, y): s = np.round(s, 9); d = s[y == 1][:, None] - s[y == 0][None]; return (d > 0) + .5 * (d == 0)
def boot(P, y, g):
    u, gi = np.unique(g, return_inverse=True); C = np.random.default_rng(1).multinomial(len(u), np.ones(len(u)) / len(u), 5000)[:, gi].astype(float); a, b = C[:, y == 1], C[:, y == 0]; n = a.sum(1) * b.sum(1); n[n == 0] = np.nan
    return {k: np.r_[m.mean(), np.einsum("bi,ij,bj->b", a, m, b, optimize=True) / n] for k, m in P.items()}      # first entry = estimate, rest = resamples
F = lambda v: "{:.2f} [{:.2f}, {:.2f}]".format(v[0], *np.nanpercentile(v[1:], [2.5, 97.5])); lo = lambda v: np.nanpercentile(v[1:], 2.5); hi = lambda v: np.nanpercentile(v[1:], 97.5)
def run(V, lab, grp, left, emb, mid):
    at = {i: n for n, i in enumerate(V["item_id"])}; D = {}
    for w in W:
        ids = [r["item_id"] for r in lab if r["word"] == w]; D[w] = dict(ids=ids, n=[at[i] for i in ids], y=np.array([int(r["era"] == "modern") for r in lab if r["word"] == w]), g=np.array([grp[i] for i in ids]))
    J = [(({c: V[c][D[w]["n"], l] for c in C4}), D[w]["y"], D[w]["g"]) for w in W for l in mid]; K = []; JB = []
    for a in W:
        for b in W:
            if a == b: continue
            x, z = D[a], D[b]; k = ~np.isin(x["g"], z["g"]); n = np.array(x["n"])[k]
            for c in C4 + ["pre"]:
                for l in mid: K.append((a, b, c)); JB.append((V[c][n, l], x["y"][k], x["g"][k], V[c][z["n"], l]))
            K.append((a, b, "emb")); JB.append((emb[n], x["y"][k], x["g"][k], emb[z["n"]]))
            t = TfidfVectorizer(analyzer="char", ngram_range=(1, 3), min_df=2, sublinear_tf=True); A = t.fit_transform([left[i] for i, q in zip(x["ids"], k) if q]).toarray(); B = t.transform([left[i] for i in z["ids"]]).toarray(); s = A.std(0); s[s < 1e-6] = 1
            K.append((a, b, "tfidf")); JB.append((A * 10, x["y"][k], x["g"][k], B * 10)); D[a, b] = f"{int(k.sum())}/{len(k)}"
    with Pool(4 if TEST else 16) as p: R = p.map(within, J, chunksize=1); RB = p.map(across, JB, chunksize=4)
    E = {}
    for i, w in enumerate(W):
        P = {k: np.mean([pairs(R[i * len(mid) + q][k], D[w]["y"]) for q in range(len(mid))], 0) for k in R[0]}; E[w] = boot(P, D[w]["y"], D[w]["g"])
    print("A. BETWEEN CONDITIONS: AUROC, rows = trained on, columns = tested on")
    nm = lambda c, w: w if c == "target" else c.split(":")[-1]
    for w in W: print("\n" + w + "\t" + "\t".join(nm(c, w) for c in C4)); [print(nm(a, w), *[f"{E[w][a, b][0]:.2f}" for b in C4], sep="\t") for a in C4]
    loss = lambda w, a, b: (E[w][b, b] - E[w][a, b] + E[w][a, a] - E[w][b, a]) / 2; PT = [("target", u) for u in UN]; PU = [(UN[0], UN[1]), (UN[0], UN[2]), (UN[1], UN[2])]; m = lambda ws, Q: np.mean([loss(w, *q) for w in ws for q in Q], 0)
    print("\nloss\ttarget-unrelated\tunrelated-unrelated\tD\tper pair (target pairs | unrelated pairs)"); M = W[:2]
    for n, ws in (("經濟+交通", M), *[(w, [w]) for w in W]): print(n, F(m(ws, PT)), F(m(ws, PU)), F(m(ws, PT) - m(ws, PU)), " ".join(f"{m(ws, [q])[0]:.3f}" for q in PT) + " | " + " ".join(f"{m(ws, [q])[0]:.3f}" for q in PU), sep="\t")
    d = m(M, PT) - m(M, PU); sep = all(min(loss(w, *q)[0] for q in PT) > max(loss(w, *q)[0] for q in PU) for w in M)
    ra = "POOR EVERYWHERE, INCONCLUSIVE" if m(M, PU)[0] >= .1 else "TARGET-DEPENDENT DIRECTION" if d[0] >= .05 and lo(d) > 0 and sep else "SHARED DIRECTION" if hi(d) < .05 and m(M, PT)[0] < .05 else "UNCLEAR"
    print("READING A:", ra, "  (exploratory, provisional)"); S = {}
    for k, s in zip(K, RB): S.setdefault(k, []).append(pairs(s, D[k[1]]["y"]))
    X = {}
    for a, b in {k[:2]: 0 for k in S}: P = {c: np.mean(S[a, b, c], 0) for c in C4 + ["pre", "tfidf", "emb"]}; P["unrelated"] = np.mean([P[u] for u in UN], 0); X[a, b] = boot(P, D[b]["y"], D[b]["g"])
    cs = ["target", "pre", "unrelated", "tfidf", "emb"]; print("\nB. BETWEEN WORDS: AUROC\ntrain -> test\ttraining rows used\t" + "\t".join(cs))
    for a, b in X: print(f"{a} -> {b}", D[a, b], *[F(X[a, b][c]) for c in cs], sep="\t")
    q = {c: (X[M[0], M[1]][c] + X[M[1], M[0]][c]) / 2 for c in cs}; print("經濟 <-> 交通", "", *[F(q[c]) for c in cs], sep="\t"); g = [q["target"] - q[c] for c in ("tfidf", "emb")]; print("target minus tfidf", F(g[0]), "  minus emb", F(g[1]))
    rb = "NO CLEAR TRANSFER" if lo(q["target"]) <= .5 else "GENERAL OLD/MODERN DIRECTION" if min(map(lo, g)) > 0 else "TRANSFERS, BUT SHARED VOCABULARY MAY EXPLAIN IT"
    print("READING B:", rb, "  (exploratory, provisional)"); return ra, rb, E
def test(case):
    r = np.random.default_rng(3); lab, grp, left, V, y, w_ = [], {}, {}, {}, [], []
    for w, m, o in (("經濟", 22, 83), ("交通", 32, 40), ("發明", 32, 55)):
        for e in [1] * m + [0] * o: i = f"F{len(lab)}"; lab.append(dict(item_id=i, word=w, era="modern" if e else "old")); grp[i] = f"G{len(lab) // 2}"; left[i] = "".join(chr(0x4e00 + k) for k in r.integers(300, size=64)); y.append(2 * e - 1); w_.append(w)
    n = len(y); ax = {k: r.normal(size=300) * .3 for k in ("shared", "own") + tuple(W)}; V["item_id"] = np.array([l["item_id"] for l in lab])
    for c in C4 + ["pre"]: d = np.array([ax["own"] if case == "own" and c == "target" else ax[w] if case == "perword" else ax["shared"] for w in w_]); V[c] = r.normal(size=(n, 2, 300)) + (np.array(y)[:, None] * d)[:, None] + r.normal(size=300) * 5
    return run(V, lab, grp, left, r.normal(size=(n, 300)), [0, 1])[:2]
if __name__ == "__main__":
    if TEST:
        import contextlib, io
        for case, want in (("shared", ("SHARED DIRECTION", "GENERAL OLD/MODERN DIRECTION")), ("own", ("TARGET-DEPENDENT DIRECTION", "GENERAL OLD/MODERN DIRECTION")), ("perword", ("SHARED DIRECTION", "NO CLEAR TRANSFER"))):
            with contextlib.redirect_stdout(io.StringIO()): got = test(case)
            print(case, "OK" if got == want else "FAILED", got)
    else:
        os.chdir(H); V = dict(np.load("../p2_1_target_control/vectors/Qwen2.5-7B-Instruct.npz")); O = np.load("../p2_probe/vectors/Qwen2.5-7B-Instruct.npz"); at = {i: n for n, i in enumerate(O["item_id"])}; emb = O["emb_left"][[at[i] for i in V["item_id"]]]
        lab = [r for r in p2.rd("../mc_test_v2/labels.tsv") if r["set"] != "premodern" and r["era"] in ("old", "modern")]; mid = list(p2.middle(V["pre"].shape[1])); E = run(V, lab, {r["item_id"]: r["group"] for r in p2.rd("../p2_probe/groups.tsv")}, {r["item_id"]: r["left"] for r in p2.rd("../mc_test_v2/items.tsv")}, emb, mid)[2]
        Z = np.load("../p2_1_target_control/results/Qwen2.5-7B-Instruct_scores.npz"); q = [abs(E[w][c, c][0] - np.mean([roc_auc_score(Z[w + "|y"], Z[f"{w}|{c}@{l}"]) for l in mid])) for w in W for c in C4]; print(f"\ncheck: same-condition AUROCs differ from P2.1 by at most {max(q):.4f}")
