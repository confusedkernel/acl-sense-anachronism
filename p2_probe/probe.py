"""python probe.py vectors/X.npz --out results/X     Trains the probes and baselines; writes X_scores.npz and X_shuffles.tsv.
One probe per word, place and layer: L2 logistic regression, features standardised and penalty chosen inside the training folds,
classes weighted equally. Every score is held out: 5 folds x REPEATS, passages of one group never split. CPU only."""
import argparse, csv, os, re, sys, warnings
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ.setdefault(v, "1")
import numpy as np, sklearn
from multiprocessing import Pool
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import StratifiedGroupKFold
warnings.filterwarnings("ignore"); sklearn.set_config(assume_finite=True, skip_parameter_validation=True)
HERE = os.path.dirname(os.path.abspath(__file__)); rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"))
WORDS = ("經濟", "交通", "發明"); PLACES = ("target", "end", "mc_target", "mc_answer"); CS = (1e-4, 1e-3, 1e-2, 1e-1, 1.0)
TOPIC = {"經濟": "財 商 貿 銀 幣 稅 農 工 礦 貨 富 利 價 銀行 公司 鐵路 資本 生產",
         "交通": "鐵路 鐵道 輪船 汽船 汽車 火車 電報 電線 電信 航 郵 運輸 貿易 通商 商埠",
         "發明": "器 機 電 火藥 科學 技術 工業 印刷 飛機 原子 物理 化學"}
STYLE = list("的了們這那麼是在就都很沒呢嗎之也矣焉乎者其於而以則曰耳哉乃")
def middle(n): L = n - 1; return range(L // 3 + 1, 2 * L // 3 + 1)     # n counts the embedding layer 0
def fit(X, y, g, seed):
    """Best C by AUROC over 3 inner grouped folds, then refit on all training rows."""
    best = CS[0]
    try:
        s = np.zeros(len(CS)); k = 0
        for tr, va in StratifiedGroupKFold(3, shuffle=True, random_state=seed).split(X, y, g):
            if len(set(y[tr])) < 2 or len(set(y[va])) < 2: continue
            k += 1
            for i, C in enumerate(CS): s[i] += roc_auc_score(y[va], LogisticRegression(C=C, class_weight="balanced", max_iter=300).fit(X[tr], y[tr]).decision_function(X[va]))
        if k: best = CS[int(s.argmax())]
    except ValueError: pass
    return LogisticRegression(C=best, class_weight="balanced", max_iter=1000).fit(X, y)
def one(X, y, g, tr, te, seed, texts=None):
    if texts is not None:
        v = TfidfVectorizer(analyzer="char", ngram_range=(1, 3), min_df=2, sublinear_tf=True); A = v.fit_transform([texts[i] for i in tr]).toarray(); B = v.transform([texts[i] for i in te]).toarray()
        A, B = A * 10, B * 10                                                        # unit-length rows: bring to the scale the penalties expect
    else: A, B = X[tr].astype(np.float64), X[te].astype(np.float64)
    m = A.mean(0); A, B = A - m, B - m
    if texts is None: s = A.std(0); s[s < 1e-6] = np.inf; A, B = A / s, B / s         # constant features become 0
    if A.shape[1] > len(tr):                                                         # exact: L2 regression only uses the span of the training rows
        U, S, Vt = np.linalg.svd(A, full_matrices=False); k = S > 1e-8 * max(S[0], 1e-12); A, B = U[:, k] * S[k], B @ Vt[k].T
    if not A.any(): return np.zeros(len(te))
    return fit(A, y[tr], g[tr], seed).decision_function(B)
def cv(X, y, g, repeats, seed=0, texts=None):
    z = np.zeros(len(y))
    for r in range(repeats):
        for tr, te in StratifiedGroupKFold(5, shuffle=True, random_state=seed + r).split(y, y, g):
            assert not set(g[tr]) & set(g[te]) and len(set(y[tr])) == 2; z[te] += one(X, y, g, tr, te, seed + r, texts)
    return z / repeats
def held_out(X, y, g, w, texts=None):                                                # each collection scored by a probe that never saw it
    z = np.full(len(y), np.nan)
    for c in sorted(set(w)):
        te = np.where(w == c)[0]; gs = set(g[te]); tr = np.array([i for i in range(len(y)) if w[i] != c and g[i] not in gs], int)
        if len(set(y[te])) == 2 and len(tr) and len(set(y[tr])) == 2: z[te] = one(X, y, g, tr, te, 0, texts)
    return z
def job(j):
    kind, name, X, y, g, w, t, rep, seed = j
    if kind == "cv": return cv(X, y, g, rep, seed, t)
    if kind == "work": return held_out(X, y, g, w, t)
    p = np.random.default_rng(seed).permutation(y); return roc_auc_score(p, cv(X, p, g, 1, seed, t))
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("vectors"); ap.add_argument("--out", required=True); ap.add_argument("--procs", type=int, default=int(os.environ.get("SLURM_CPUS_PER_TASK", 8)))
    ap.add_argument("--repeats", type=int, default=10); ap.add_argument("--shuffles", type=int, default=100)
    ap.add_argument("--items", default=HERE + "/../mc_test_v2/items.tsv"); ap.add_argument("--labels", default=HERE + "/../mc_test_v2/labels.tsv"); ap.add_argument("--groups", default=HERE + "/groups.tsv")
    a = ap.parse_args(); V = np.load(a.vectors); at = {i: n for n, i in enumerate(V["item_id"])}; V = {k: V[k] for k in V.files if k != "item_id"}
    txt = {r["item_id"]: r for r in rd(a.items)}; grp = {r["item_id"]: r["group"] for r in rd(a.groups)}
    lab = [r for r in rd(a.labels) if r["set"] != "premodern" and r["era"] in ("old", "modern")]; nl = V["target"].shape[1]; jobs = []
    out = {}
    for word in WORDS:
        R = [r for r in lab if r["word"] == word]; ids = [r["item_id"] for r in R]; n = [at[i] for i in ids]
        y = np.array([int(r["era"] == "modern") for r in R]); g = np.array([grp[i] for i in ids]); w = np.array([r["work"] for r in R])
        out[f"{word}|ids"] = np.array(ids); out[f"{word}|y"] = y; out[f"{word}|g"] = g; out[f"{word}|w"] = w
        L = [txt[i]["left"] for i in ids]; F = [txt[i]["left"] + "\n" + txt[i]["right"] for i in ids]
        feats = {}
        for s, T in (("left", L), ("full", F)):
            feats[f"tfidf_{s}"] = (None, T); feats[f"emb_{s}"] = (V["emb_" + s][n], None)
            feats[f"topic_{s}"] = (np.array([[t.count(k) for k in TOPIC[word].split()] for t in T], float), None)
            feats[f"style_{s}"] = (np.array([[t.count(k) / max(len(t), 1) for k in STYLE] for t in T]), None)
        feats["source"] = (np.array([[float(x == c) for c in sorted(set(w))] for x in w]), None)
        for p in PLACES:
            for l in range(nl): feats[f"{p}@{l}"] = (V[p][n, l], None)
        mid = set(middle(nl))
        for k, (X, T) in feats.items():
            jobs.append(("cv", f"{word}|{k}", X, y, g, w, T, a.repeats, 0))
            if "@" not in k or int(k.split("@")[1]) in mid:
                if k != "source": jobs.append(("work", f"{word}|{k}|work", X, y, g, w, T, 1, 0))
        ml = sorted(mid)
        for p in PLACES:                                                            # one shuffle = one random relabelling, averaged over 3 middle layers
            for s in range(a.shuffles):
                for l in (ml[0], ml[len(ml) // 2], ml[-1]): jobs.append(("shuffle", f"{word}|{p}|{s}", V[p][n, l], y, g, w, None, 1, 1000 + s))
    print(len(jobs), "jobs,", a.procs, "processes", flush=True); sh = {}
    order = np.random.default_rng(0).permutation(len(jobs))
    with Pool(a.procs) as pool:
        for c, (i, r) in enumerate(zip(order, pool.imap(job, (jobs[i] for i in order), chunksize=4))):
            if jobs[i][0] == "shuffle": sh.setdefault(jobs[i][1], []).append(r)
            else: out[jobs[i][1]] = r
            if c % 1000 == 0: print(c, flush=True)
    out["layers"] = np.array(nl); np.savez_compressed(a.out + "_scores.npz", **out)
    with open(a.out + "_shuffles.tsv", "w", encoding="utf-8") as f:
        f.write("word\tplace\tshuffle\tauroc\n")
        for k, v in sorted(sh.items()): f.write(k.replace("|", "\t") + f"\t{np.mean(v):.4f}\n")
    print("done")
if __name__ == "__main__": main()
