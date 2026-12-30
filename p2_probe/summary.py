"""python summary.py results/X ../mc_test_v2/results/X.tsv     Applies RULES.md. Fast; needs no vectors."""
import collections, csv, sys
import numpy as np
from sklearn.metrics import roc_auc_score
from probe import cv, middle
base, mcp = sys.argv[1:3]; Z = np.load(base + "_scores.npz"); mid = list(middle(int(Z["layers"]))); nl = int(Z["layers"]); B = 5000
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t")); MAIN = ("經濟", "交通"); W = MAIN + ("發明",)
sh = collections.defaultdict(list)
for r in rd(base + "_shuffles.tsv"): sh[r["word"], r["place"]].append(float(r["auroc"]))
prob = collections.defaultdict(dict)
for r in rd(mcp): prob[r["item_id"]][r["option"]] = float(r["prob"])
pick = {i: max(o, key=o.get) for i, o in prob.items()}
BASE = {"target": ["tfidf_left", "emb_left", "topic_left", "style_left", "source"], "end": ["tfidf_full", "emb_full", "topic_full", "style_full", "source"]}
BASE["mc_target"], BASE["mc_answer"] = BASE["target"], BASE["end"]
def pairs(s, y): s = np.round(s, 9); d = s[y == 1][:, None] - s[y == 0][None]; return (d > 0) + .5 * (d == 0)        # its mean is the AUROC
D = {}
for w in W:
    y, g = Z[w + "|y"], Z[w + "|g"]; ids = [str(i) for i in Z[w + "|ids"]]; P = {}
    for p in BASE: P[p] = np.mean([pairs(Z[f"{w}|{p}@{l}"], y) for l in mid], 0)
    for b in BASE["target"] + BASE["end"]: P[b] = pairs(Z[f"{w}|{b}"], y)
    mc = np.array([np.log((prob[i]["modern"] + 1e-6) / (prob[i]["old"] + 1e-6)) for i in ids]); P["mc"] = pairs(mc, y)
    rng = np.random.default_rng(1); u, gi = np.unique(g, return_inverse=True); C = rng.multinomial(len(u), np.ones(len(u)) / len(u), B)[:, gi]   # resample whole groups
    a, b = C[:, y == 1].astype(float), C[:, y == 0].astype(float); n = a.sum(1) * b.sum(1); n[n == 0] = np.nan
    D[w] = dict(y=y, g=g, ids=ids, mc=mc, pt={k: m.mean() for k, m in P.items()}, bs={k: np.einsum("bi,ij,bj->b", a, m, b, optimize=True) / n for k, m in P.items()}, n=(int(y.sum()), int((1 - y).sum())))
def est(ws, k): return np.mean([D[w]["pt"][k] for w in ws]), np.mean([D[w]["bs"][k] for w in ws], 0)
def ci(b): return np.nanpercentile(b, [2.5, 97.5])
f = lambda p, b: f"{p:.2f} [{ci(b)[0]:.2f}, {ci(b)[1]:.2f}]"
def gain(ws, p):    # over the strongest baseline, re-chosen in every resample
    x, b = est(ws, p); q = [est(ws, k) for k in BASE[p]]; i = int(np.argmax([e[0] for e in q])); return x - q[i][0], b - np.max([e[1] for e in q], 0), BASE[p][i]
print(f"Middle layers {mid[0]} to {mid[-1]} of {nl - 1}. AUROC, mean over these layers [95% interval, groups resampled]")
for w in W: print(w, "modern/old", "/".join(map(str, D[w]["n"])), end="   ")
bad = []; print("\n\nCHECKS")
for w in MAIN:
    s = Z[f"{w}|target@0"]; v = roc_auc_score(D[w]["y"], s); print(f"{w}: layer 0 at the word {v:.2f} (must be 0.50)"); bad += [w] if abs(v - .5) > 1e-6 else []
for p in ("target", "end"):
    m = np.mean([np.mean(sh[w, p]) for w in MAIN]); print(f"{p}: shuffled labels, mean {m:.2f} (must be 0.45 to 0.55)"); bad += [p] if not .45 <= m <= .55 else []
print("\nMAIN TEST")
for p in ("target", "end"):
    x, b = est(MAIN, p); G, gb, k = gain(MAIN, p); each = [gain([w], p)[0] for w in MAIN]; q = [(D[w]["pt"][p], np.percentile(sh[w, p], 95)) for w in MAIN]
    if bad: v = "RUN NOT USABLE"
    elif x >= .75 and G >= .05 and ci(gb)[0] > 0 and min(each) > 0 and all(i > j for i, j in q): v = "SENSE DECODABLE BEYOND SURFACE CLUES"
    elif x >= .75: v = "DECODABLE, BUT SURFACE CLUES MAY EXPLAIN IT"
    elif ci(b)[1] < .75: v = "NOT CLEARLY DECODABLE HERE"
    else: v = "UNDECIDED"
    print(f"{p}: probe {f(x, b)}; strongest baseline {k}; gain {f(G, gb)}; per word {', '.join(f'{w} {e:+.2f}' for w, e in zip(MAIN, each))}\nRESULT {p}: {v}   (PROVISIONAL until the human label check)")
print("\nREPORTED ONLY\nAUROC\t" + "\t".join(("經濟+交通",) + W))
for k in ["target", "end", "mc_target", "mc_answer"] + BASE["target"][:-1] + BASE["end"]: print(k + "\t" + "\t".join(f(*est(ws, k)) for ws in (MAIN, *[[w] for w in W])))
print("\nshuffled labels, 95th percentile\t" + "\t".join(f"{w} {np.percentile(sh[w, 'target'], 95):.2f} / {np.percentile(sh[w, 'end'], 95):.2f}" for w in W) + "\t(target / end)")
bal = lambda y, s: ((s[y == 1] > 0).mean() + (s[y == 0] <= 0).mean()) / 2
print("\nBalanced accuracy\t" + "\t".join(W))
for k in ("target", "end", "mc_target", "mc_answer"): print(k + "\t" + "\t".join(f"{np.mean([bal(D[w]['y'], Z[f'{w}|{k}@{l}']) for l in mid]):.2f}" for w in W))
for k in ("tfidf_left", "emb_left", "tfidf_full", "emb_full"): print(k + "\t" + "\t".join(f"{bal(D[w]['y'], Z[f'{w}|{k}']):.2f}" for w in W))
print("\nWhole collection held out: AUROC inside each collection with at least 4 rows of each sense\nword\tcollection\tmodern/old\ttarget\tend\ttfidf_left\ttfidf_full\temb_left\temb_full")
for w in W:
    wk, y = Z[w + "|w"], D[w]["y"]
    for c in sorted(set(wk)):
        i = wk == c; n = y[i].sum(), (1 - y[i]).sum()
        if min(n) < 4 or np.isnan(Z[f"{w}|tfidf_full|work"][i]).any(): continue
        A = lambda k: roc_auc_score(y[i], Z[k][i])
        print(w, c, f"{n[0]}/{n[1]}", *[f"{np.mean([A(f'{w}|{p}@{l}|work') for l in mid]):.2f}" for p in ("target", "end")], *[f"{A(f'{w}|{k}|work'):.2f}" for k in ("tfidf_left", "tfidf_full", "emb_left", "emb_full")], sep="\t")
print("\nEvery layer, AUROC\nlayer\t" + "\t".join(f"{w} {p}" for w in W for p in ("target", "end", "mc_answer")))
for l in range(nl): print(l, *[f"{roc_auc_score(D[w]['y'], Z[f'{w}|{p}@{l}']):.2f}" for w in W for p in ("target", "end", "mc_answer")], sep="\t")
print("\nP3, EXPLORATORY: does the model know more than it answers?\nmc = the model's own multiple-choice score, log P(modern) / P(old)")
for k in ("mc_target", "mc_answer", "end"):
    x, b = est(MAIN, k); m, mb = est(MAIN, "mc"); print(f"{k} {f(x, b)} minus mc {f(m, mb)} = {f(x - m, b - mb)}")
print("\nRows the model answers wrongly: how many does each score get right (held out)?\nmc, new cutoff = the model's own score with a cutoff learned from other rows\nword\trows\tn\tmc, new cutoff\tmc_target\tmc_answer\tend\ttfidf_full\temb_full")
S = {}
for w in W: S[w] = cv(D[w]["mc"][:, None], D[w]["y"], D[w]["g"], 10)
for w in W:
    for e, name in ((1, "modern"), (0, "old")):
        i = np.array([pick[q] != name for q in D[w]["ids"]]) & (D[w]["y"] == e); mean = lambda p: np.mean([Z[f"{w}|{p}@{l}"] for l in mid], 0)
        if i.any(): print(w, name, i.sum(), *[int(((s[i] > 0) == e).sum()) for s in (S[w], mean("mc_target"), mean("mc_answer"), mean("end"), Z[f"{w}|tfidf_full"], Z[f"{w}|emb_full"])], sep="\t")
