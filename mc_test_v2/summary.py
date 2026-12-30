"""python summary.py results/X.tsv      Applies RULES.md. Labels are read from labels.tsv now, so relabelling needs no new model run."""
import collections, csv, os, random, sys
path = os.path.abspath(sys.argv[1]); os.chdir(os.path.dirname(os.path.abspath(__file__)))
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"))
lab = {r["item_id"]: r for r in rd("labels.tsv")}; res = collections.defaultdict(dict)
for r in rd(path): res[r["item_id"]][r["option"]] = (float(r["prob"]), float(r["share_of_orders_chosen"]), float(r["letter_mass"]))
miss = set(lab) - set(res)
if miss: sys.exit(f"incomplete run: {len(miss)} labelled items have no scores")
pick = {i: max(o, key=lambda k: o[k][0]) for i, o in res.items()}
rng = random.Random(1); mean = lambda x: sum(x) / len(x); pc = lambda x: f"{100 * x:.0f}"
def sel(word, era, st=("late_qing", "minguo"), **k):
    return [i for i, r in lab.items() if r["word"] == word and r["era"] == era and r["set"] in st and all(str(r[a]) == str(b) for a, b in k.items())]
mod = lambda ids: [pick[i] == "modern" for i in ids]
def gap(words, B=10000, **k):
    d = [(mod(sel(w, "modern", **k)), mod(sel(w, "old", **k))) for w in words]
    if any(not m or not o for m, o in d): return None
    b = sorted(mean([mean(rng.choices(m, k=len(m))) - mean(rng.choices(o, k=len(o))) for m, o in d]) for _ in range(B))
    return mean([mean(m) - mean(o) for m, o in d]), b[int(.025 * B)], b[int(.975 * B) - 1], d
def line(name, words, **k):
    g = gap(words, 2000 if k.pop("quick", 0) else 10000, **k)
    if g is None: print(f"{name}\t-"); return None
    n = "/".join(str(sum(len(x[j]) for x in g[3])) for j in (0, 1))
    print(f"{name}\t{n}\t{pc(mean([mean(x[0]) for x in g[3]]))}\t{pc(mean([mean(x[1]) for x in g[3]]))}\t{pc(g[0])} [{pc(g[1])}, {pc(g[2])}]"); return g
print("HEADLINE: rows not used in version 1\nrows\tn modern/old\t% modern on modern rows\t% modern on old rows\tgap [95%]")
H = line("經濟 + 交通", ["經濟", "交通"], seen_in_v1=0); each = [line("  " + w, [w], seen_in_v1=0) for w in ("經濟", "交通")]
ids = [i for w in ("經濟", "交通") for e in ("old", "modern") for i in sel(w, e, seen_in_v1=0)]
agree, mass = mean([res[i][pick[i]][1] for i in ids]), mean([res[i]["old"][2] for i in ids])
print(f"\norder agreement {agree:.2f} (needs .70)   letter mass {mass:.3f} (needs .90)")
if agree < .7 or mass < .9: v = "RUN NOT USABLE"
elif H[0] >= .3 and H[1] > 0 and all(g[0] > 0 for g in each): v = "USES MORE THAN PERIOD AND STYLE"
elif -.2 < H[1] and H[2] < .2: v = "DOES NOT USE MEANING"
else: v = "UNDECIDED"
llm = sum(lab[i]["source"] == "llm" for i in ids)
print(f"RESULT: {v}" + ("   (PROVISIONAL: no human check applied)" if llm == len(ids) else ""))
print("\nREPORTED ONLY, no pass mark\nrows\tn modern/old\t% modern on modern rows\t% modern on old rows\tgap [95%]")
line("經濟 + 交通, all rows", ["經濟", "交通"], quick=1); line("經濟 + 交通, version 1 rows", ["經濟", "交通"], seen_in_v1=1, quick=1)
line("發明, all rows", ["發明"], quick=1)
for s in ("classical", "vernacular"): line(f"發明, {s} style", ["發明"], style=s, quick=1)
for t in (1, 0): line(f"交通, {'with' if t else 'without'} a trade/transport word", ["交通"], topic_word=t, quick=1)
for w in ("經濟", "交通"):
    for k in sorted({lab[i]["work"] for i in sel(w, "old")} & {lab[i]["work"] for i in sel(w, "modern")}): line(f"{w}, {k}", [w], work=k, quick=1)
def dist(ids): c = collections.Counter(pick[i] for i in ids); return "\t".join(pc(c[k] / len(ids)) for k in ("modern", "old", "none"))
print("\nPre-modern rows, old sense (anachronism rate = % modern)\nword\tn\t% modern\t% old\t% none\tno context")
for w in dict.fromkeys(r["word"] for r in lab.values() if r["set"] == "premodern"):
    x = sel(w, "old", ("premodern",))
    if x: print(w, len(x), dist(x), pick.get("NOCTX-" + w, "-"), sep="\t")
print("\nAll choices on the main rows\nword\trows\tn\t% modern\t% old\t% none")
for w in ("經濟", "交通", "發明"):
    for e in ("modern", "old"): x = sel(w, e); print(w, e, len(x), dist(x), sep="\t")
