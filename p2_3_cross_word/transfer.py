"""python transfer.py vectors/X.npz     Applies RULES.md. CPU only.
python transfer.py --test CASE        Known-answer check on invented vectors: shared, generic, perword, oneword"""
import csv, os, sys, warnings
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(v, "1")
import numpy as np, sklearn
from multiprocessing import Pool
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold
warnings.filterwarnings("ignore"); sklearn.set_config(assume_finite=True, skip_parameter_validation=True)
H = os.path.dirname(os.path.abspath(__file__)); rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t")); CS = (1e-4, 1e-3, 1e-2, 1e-1, 1.0)
TRAIN, NEW, SUP = ("經濟", "交通"), ("選舉", "物理"), ("影響", "生產"); ALL = TRAIN + NEW + SUP; TWO = {"選舉"}; NOT = {"經濟": "生產", "生產": "經濟"}     # same domain: never train one, test the other
UN = {1: ["un1:父母", "un1:森林", "un1:房屋"], 2: ["un2:飲食", "un2:草木", "un2:牛馬"]}
def middle(n): L = n - 1; return list(range(L // 3 + 1, 2 * L // 3 + 1))
def score(j):       # train on several words, each word and sense weighted equally; test word centred on its own mean
    A, y, wd, g, B, seed = j; A = A.astype(np.float64); B = B.astype(np.float64); B = B - B.mean(0); w = np.zeros(len(y))
    for k in set(wd):
        i = wd == k; A[i] -= (A[i & (y == 1)].mean(0) + A[i & (y == 0)].mean(0)) / 2
        for c in (0, 1): w[i & (y == c)] = 1 / (i & (y == c)).sum()
    w *= len(y) / w.sum(); s = np.sqrt((w[:, None] * A ** 2).sum(0) / w.sum()); s[s < 1e-6] = np.inf; A, B = A / s, B / s
    if not A.any(): return np.zeros(len(B))
    U, S, Vt = np.linalg.svd(A, full_matrices=False); k = S > 1e-8 * S[0]; X, T = U[:, k] * S[k], B @ Vt[k].T; m = lambda C, i: LogisticRegression(C=C, max_iter=500).fit(X[i], y[i], sample_weight=w[i]); q = np.zeros(len(CS))
    for tr, va in StratifiedGroupKFold(3, shuffle=True, random_state=seed).split(X, y, g):
        if len(set(y[tr])) == 2 == len(set(y[va])): q += [roc_auc_score(y[va], m(C, tr).decision_function(X[va]), sample_weight=w[va]) for C in CS]
    return m(CS[int(q.argmax())], np.arange(len(y))).decision_function(T)
def pairs(s, y): s = np.round(s, 9); d = s[y == 1][:, None] - s[y == 0][None]; return (d > 0) + .5 * (d == 0)
def boot(P, y, g):  # first entry = estimate, rest = 5,000 resamples of whole groups
    u, gi = np.unique(g, return_inverse=True); C = np.random.default_rng(1).multinomial(len(u), np.ones(len(u)) / len(u), 5000)[:, gi].astype(float); a, b = C[:, y == 1], C[:, y == 0]; n = a.sum(1) * b.sum(1); n[n == 0] = np.nan
    return {k: np.r_[m.mean(), np.einsum("bi,ij,bj->b", a, m, b, optimize=True) / n] for k, m in P.items()}
ci = lambda v: np.nanpercentile(v[1:], [2.5, 97.5]); F = lambda v: "{:.2f} [{:.2f}, {:.2f}]".format(v[0], *ci(v)); lo = lambda v: ci(v)[0]
def run(V, D, left, procs=16, shuffles=200, check=None):
    """D[word] = (index into V, y, group) as arrays; left = left contexts in V order."""
    mid = middle(V["pre"].shape[1]); J, K = [], []
    def add(tag, tr, te, conds, layers=mid, perm=None):
        n, z, h = D[te]; idx, y, g, wd = [], [], [], []
        for w in tr:
            a, b, c = D[w]; k = ~np.isin(c, h); b = b[k]
            if perm is not None: b = np.random.default_rng(1000 + perm + 7919 * ALL.index(w)).permutation(b)
            idx.append(a[k]); y.append(b); g.append(c[k]); wd += [w] * k.sum()
        idx, y, g, wd = np.concatenate(idx), np.concatenate(y), np.concatenate(g), np.array(wd)
        for c in conds:
            if c == "tfidf": v = TfidfVectorizer(analyzer="char", ngram_range=(1, 3), min_df=2, sublinear_tf=True); A = v.fit_transform([left[i] for i in idx]).toarray(); X = [(A, v.transform([left[i] for i in n]).toarray())]
            elif c == "emb": X = [(V["emb_left"][idx], V["emb_left"][n])]
            else: X = [(V[c][idx, l], V[c][n, l]) for l in layers]
            for A, B in X: K.append((tag, te, c)); J.append((A, y, wd, g, B, 0))
        return f"{len(y)}"
    vec = ["target", "pre"] + UN[1] + UN[2]; used = {}
    for w in NEW + SUP: used["main", w] = add("main", [t for t in TRAIN if NOT.get(w) != t], w, vec + ["tfidf", "emb"])
    for w in ALL: used["loo", w] = add("loo", [t for t in ALL if t not in (w, NOT.get(w))], w, vec + ["tfidf", "emb"])
    for a, b in (TRAIN, TRAIN[::-1]): add("p22", [a], b, ["target"])
    for w in NEW: add("zero", TRAIN, w, ["target"] + UN[1] + UN[2], [0])
    for s in range(shuffles):
        for w in NEW: add(f"shuffle{s}", TRAIN, w, ["target"], [mid[0], mid[len(mid) // 2], mid[-1]], s)
    with Pool(procs) as p: R = p.map(score, J, chunksize=2)
    G = {}
    for (tag, w, c), s in zip(K, R): G.setdefault((tag, w), {}).setdefault(c, []).append(pairs(s, D[w][1]))
    E = {}
    for (tag, w), P in G.items():
        P = {c: np.mean(m, 0) for c, m in P.items()}
        if UN[1][0] in P:
            for t in (1, 2): P[f"un{t}"] = np.mean([P[u] for u in UN[t]], 0)
            P["unrelated"] = P["un2" if w in TWO else "un1"]
        E[tag, w] = boot(P, D[w][1], D[w][2]) if tag in ("main", "loo") else {c: np.array([m.mean()]) for c, m in P.items()}
    print("CHECKS"); z = [E["zero", w][c][0] for w in NEW for c in UN[1] + UN[2] + ["target"]]; bad = max(abs(np.array(z) - .5)) > 1e-6; print(f"layer 0, every fixed ending: {min(z):.2f} to {max(z):.2f} (must be 0.50)")
    sh = np.array([[E[f"shuffle{s}", w]["target"][0] for w in NEW] for s in range(shuffles)]).mean(1); bad |= not .45 <= sh.mean() <= .55; print(f"shuffled training labels: mean {sh.mean():.2f} (must be 0.45 to 0.55), 95th percentile {np.percentile(sh, 95):.2f}")
    p22 = np.mean([E["p22", b]["target"][0] for b in TRAIN]); print(f"經濟 <-> 交通 here {p22:.2f}" + (f", in P2.2 {check:.2f} (must agree within 0.03)" if check else "")); bad |= bool(check) and abs(p22 - check) > .03
    cs = ["target", "unrelated", "pre", "tfidf", "emb"]; M = {c: np.mean([E["main", w][c] for w in NEW], 0) for c in cs}; d = {c: M["target"] - M[c] for c in cs[1:]}; each = lambda c: [E["main", w]["target"][0] - (E["main", w][c][0] if c else .5) for w in NEW]
    print("\nMAIN TEST: trained on 經濟 + 交通, AUROC on\ntest word\tmodern/old\ttraining rows\t" + "\t".join(cs))
    show = lambda tag, w: print(w, f"{D[w][1].sum()}/{(1 - D[w][1]).sum()}", used[tag, w], *[F(E[tag, w][c]) for c in cs], sep="\t")
    for w in NEW: show("main", w)
    print("mean", "", "", *[F(M[c]) for c in cs], sep="\t"); print("word itself minus", *[f"{c} {F(d[c])}" for c in cs[1:]], sep="\t")
    T = M["target"]; ok = all(lo(E["main", w]["target"]) > .5 for w in NEW)
    if bad: v = "RUN NOT USABLE"
    elif lo(T) <= .5 or T[0] <= np.percentile(sh, 95): v = "NO CLEAR TRANSFER"
    elif not ok: v = "UNDECIDED: ONLY ONE WORD"
    elif lo(d["tfidf"]) <= 0 or lo(d["emb"]) <= 0: v = "TRANSFERS, BUT VOCABULARY MAY EXPLAIN IT"
    elif T[0] >= .65 and d["unrelated"][0] >= .05 and lo(d["unrelated"]) > 0 and min(each("unrelated")) > 0: v = "SHARED SIGNAL, STRONGER AT THE WORD"
    else: v = "TRANSFERS, NOT SHOWN TO DEPEND ON THE WORD"
    print(f"RESULT: {v}   (PROVISIONAL until the human label check)\n\nREPORTED ONLY\nSupporting words, same training")
    for w in SUP: show("main", w)
    print("\nLeave one word out (經濟 and 生產 never train each other)\ntest word\tmodern/old\ttraining rows\t" + "\t".join(cs)); [show("loo", w) for w in ALL]; print("mean of 6", "", "", *[F(np.mean([E["loo", w][c] for w in ALL], 0)) for c in cs], sep="\t")
    print("\n選舉 with one-token replacements", F(E["main", "選舉"]["un1"])); return v
def test(case):
    r = np.random.default_rng(11); N = dict(zip(ALL, ((22, 83), (32, 40), (58, 64), (23, 43), (13, 29), (14, 14)))); y, wd = [], []
    for w, (m, o) in N.items(): y += [1] * m + [0] * o; wd += [w] * (m + o)
    y, wd = np.array(y), np.array(wd); n = len(y); Q = np.linalg.qr(r.normal(size=(300, 7)))[0].T * np.sqrt(300) * .2; ax = dict(zip(("s",) + ALL, Q)); V = {"emb_left": r.normal(size=(n, 300))}
    for c in ["target", "pre"] + UN[1] + UN[2]:
        on = {"shared": c == "target", "generic": True, "perword": True, "oneword": c == "target"}[case]; d = np.array([ax[w] if case == "perword" or case == "oneword" and w == "物理" else ax["s"] for w in wd]); h = r.normal(size=(n, 4, 300)); h[:, 1:] += ((2 * y - 1)[:, None] * d * on)[:, None]; h[:, 0] = 1.; V[c] = h
    g = np.array([f"G{i // 2}" for i in range(n)]); left = ["".join(chr(0x4e00 + k) for k in r.integers(300, size=64)) for _ in range(n)]
    return run(V, {w: (np.where(wd == w)[0], y[wd == w], g[wd == w]) for w in ALL}, left, procs=4, shuffles=100)
if __name__ == "__main__":
    if sys.argv[1] == "--test":
        import contextlib, io
        b = io.StringIO()
        with contextlib.redirect_stdout(b): v = test(sys.argv[2])
        want = {"shared": ["SHARED SIGNAL, STRONGER AT THE WORD"], "generic": ["TRANSFERS, NOT SHOWN TO DEPEND ON THE WORD"], "perword": ["NO CLEAR TRANSFER"], "oneword": ["UNDECIDED: ONLY ONE WORD"]}[sys.argv[2]]
        print(sys.argv[2], "OK" if v in want else "FAILED", v); print(b.getvalue() if "-v" in sys.argv or v not in want else "")
    else:
        V = dict(np.load(sys.argv[1])); at = {i: n for n, i in enumerate(V["item_id"])}; grp = {r["item_id"]: r["group"] for r in rd(H + "/groups.tsv")}; txt = {r["item_id"]: r["left"] for f in ("2", "3") for r in rd(H + f"/../mc_test_v{f}/items.tsv")}
        lab = [r for r in rd(H + "/../mc_test_v2/labels.tsv") if r["word"] in TRAIN and r["set"] == "late_qing"] + [r for r in rd(H + "/../mc_test_v3/labels.tsv") if r["use"] == "1"]; D = {}
        for w in ALL: x = [r for r in lab if r["word"] == w and r["era"] in ("old", "modern") and r["item_id"] in at]; D[w] = (np.array([at[r["item_id"]] for r in x]), np.array([int(r["era"] == "modern") for r in x]), np.array([grp[r["item_id"]] for r in x]))
        run(V, D, [txt[i] for i in V["item_id"]], check=.82)
