"""python summary.py results/X.tsv [--labels labels.tsv]     Applies RULES.md."""
import collections, csv, os, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t")); LP = sys.argv[sys.argv.index("--labels") + 1] if "--labels" in sys.argv else H + "/labels.tsv"
lab = rd(LP); res = collections.defaultdict(dict); MAIN = ("選舉", "物理"); W = MAIN + ("影響", "生產")
for r in rd(sys.argv[1]): res[r["item_id"]][r["option"]] = (float(r["prob"]), float(r["share_of_orders_chosen"]), float(r["letter_mass"]))
miss = [r["item_id"] for r in lab if r["item_id"] not in res]
if miss: sys.exit(f"incomplete run: {len(miss)} items have no scores")
pick = {i: max(o, key=lambda k: o[k][0]) for i, o in res.items()}
def gap(w, rows):     # first entry = estimate, rest = 10,000 resamples of whole places
    x = [r for r in rows if r["word"] == w and r["era"] in ("old", "modern")]; y = np.array([r["era"] == "modern" for r in x]); m = np.array([pick[r["item_id"]] == "modern" for r in x], float)
    u, g = np.unique([r["place"] for r in x], return_inverse=True); C = np.vstack([np.ones(len(x)), np.random.default_rng(1).multinomial(len(u), np.ones(len(u)) / len(u), 10000)[:, g]])
    with np.errstate(invalid="ignore"): a, b = (C[:, y] @ m[y]) / C[:, y].sum(1), (C[:, ~y] @ m[~y]) / C[:, ~y].sum(1)
    return a, b, a - b, f"{y.sum()}/{(~y).sum()}"
ci = lambda v: np.nanpercentile(v[1:], [2.5, 97.5]); f = lambda v: "{:.0f} [{:.0f}, {:.0f}]".format(100 * v[0], *(100 * ci(v)))
def line(n, ws, rows): G = [gap(w, rows) for w in ws]; a, b, d = (np.mean([g[k] for g in G], 0) for k in range(3)); print(n, " + ".join(g[3] for g in G), f"{100*a[0]:.0f}", f"{100*b[0]:.0f}", f(d), sep="\t"); return d, G
used = [r for r in lab if r["use"] == "1"]; print("HEADLINE: capped rows\nrows\tn modern/old\t% modern on modern rows\t% modern on old rows\tgap [95%]"); D, G = line("選舉 + 物理", MAIN, used)
for w in MAIN: line("  " + w, [w], used)
ids = [r["item_id"] for r in used if r["word"] in MAIN]; agree, mass = np.mean([res[i][pick[i]][1] for i in ids]), np.mean([res[i]["old"][2] for i in ids]); print(f"\norder agreement {agree:.2f} (needs .70)   letter mass {mass:.3f} (needs .90)"); lo, hi = ci(D)
v = "RUN NOT USABLE" if agree < .7 or mass < .9 else "USES MORE THAN PERIOD AND STYLE" if D[0] >= .3 and lo > 0 and all(g[2][0] > 0 for g in G) else "DOES NOT USE MEANING" if -.2 < lo and hi < .2 else "UNDECIDED"
print(f"RESULT: {v}   (PROVISIONAL until the human label check)\n\nREPORTED ONLY\nrows\tn modern/old\t% modern on modern rows\t% modern on old rows\tgap [95%]")
for w in W[2:]: line(w, [w], used)
for w in W: line(w + ", all rows, no cap", [w], lab)
print("\nword\trows\tn\t% modern\t% old\t% none\tno context")
for w in W:
    for e in ("modern", "old"): x = [pick[r["item_id"]] for r in used if r["word"] == w and r["era"] == e]; print(w, e, len(x), *[f"{100 * x.count(k) / len(x):.0f}" for k in ("modern", "old", "none")], pick.get("NOCTX-" + w, "-"), sep="\t")
