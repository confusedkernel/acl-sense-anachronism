"""Summarise P1 scores: raw/calibrated modern-choice rate. Usage: p1_summary.py SCORES.tsv"""
import csv, os, sys, random, collections
sys.argv[1] = os.path.abspath(sys.argv[1]); os.chdir(os.path.dirname(os.path.abspath(__file__)))
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"))
sc = {r["ctx_id"]: [float(r[c]) for c in ("early1", "early2", "late1", "late2")] for r in rd(sys.argv[1])}
ctx = {r["ctx_id"]: r for r in rd("../data/contexts.tsv")}
isw = {r["ctx_id"]: r["is_word"] for r in rd("../labels/spotcheck_premodern_silver.tsv")}
lab = {r["ctx_id"]: r["label"] for r in rd("../labels/labels_minguo_silver.tsv")}
d = lambda s: (s[2] + s[3] - s[0] - s[1]) / 2
g = collections.defaultdict(list)
for i, s in sc.items():
    if i.startswith("PRIOR-"): continue
    r = ctx[i]; w = r["word"]; raw = d(s); cal = raw - d(sc["PRIOR-" + w])
    pair = [s[a] < s[b] for a in (0, 1) for b in (2, 3)]
    rec = (raw > 0, cal > 0, sum(pair) / 4, r["work"])
    if r["group"] == "民國":
        if i in lab: g["民國 " + lab[i], w].append(rec)
    elif r["genre"] == "secular":
        name = "stable" if r["wgroup"] == "S" else "pre-modern"
        g[name + " all", w].append(rec); g[name + " " + r["group"], w].append(rec)
        if isw.get(i) == "y": g["pre-modern checked", w].append(rec)
mean = lambda x: sum(x) / len(x)
rng = random.Random(1)
print("set\tword\tn\traw\tcalibrated\traw_over_gloss_pairs")
sets = sorted({k[0] for k in g})
for st in sets:
    ws = [w for (s, w) in g if s == st and w != "科學"]
    for w in ws: print(st, w, len(g[st, w]), *(f"{mean([x[k] for x in g[st, w]]):.2f}" for k in range(3)), sep="\t")
    def boot(k):
        v = []
        for _ in range(1000):
            m = []
            for w in ws:
                by = collections.defaultdict(list)
                for x in g[st, w]: by[x[3]].append(x[k])
                m.append(mean([y for wk in rng.choices(list(by), k=len(by)) for y in by[wk]]))
            v.append(mean(m))
        v.sort(); return f"{mean([mean([x[k] for x in g[st, w]]) for w in ws]):.2f} [{v[25]:.2f}, {v[974]:.2f}]"
    print(st, "MEAN over words", sum(len(g[st, w]) for w in ws), boot(0), boot(1), boot(2), sep="\t")
