"""Summarise a multiple-choice run: python mc_summary.py results/mc_X.tsv
Eras are read from moe_senses.tsv now, so corrections to its `era` column take effect without a rerun."""
import csv, os, re, sys, random, collections
sys.argv[1] = os.path.abspath(sys.argv[1]); os.chdir(os.path.dirname(os.path.abspath(__file__)))
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"))
MAIN = "民主 革命 文化 社會".split()
CUE = re.compile("西洋|歐|美國|英國|法國|德國|俄|日本|議院|議會|國會|憲|共和|鐵路|電報|輪船|汽車|總統|黨|華盛頓|拿破崙|政府|泰西|孟氏|公司")
era = {r["sense_id"]: r["era"] for r in rd("moe_senses.tsv")}
items = {r["item_id"]: r for r in rd("mc_items.tsv")}
d = collections.defaultdict(list)
for r in rd(sys.argv[1]): d[r["item_id"], r["option_set"]].append((r["option"], float(r["prob"]), float(r["share_of_orders_chosen"]), float(r["letter_mass"])))
g = collections.defaultdict(list)
for (i, k), o in d.items():
    it = items[i]; e = lambda x: x if k == "short" or x == "none" else era[x]
    best = max(o, key=lambda x: x[1]); ch = e(best[0]); agree = sum(x[2] for x in o if e(x[0]) == ch)
    want = {"premodern": "old", "no_context": "-"}.get(it["set"]) or era[it["sense_id"]]
    if want == "both": continue
    name = {"premodern": "pre-modern/old", "minguo": "民國/" + want, "late_qing": "late-Qing/" + want, "no_context": "no context"}[it["set"]]
    rec = (ch == "modern", ch in ("old", "both"), ch == "none", agree, o[0][3])
    g[k, name, it["word"]].append(rec)
    if name == "late-Qing/modern": g[k, name + (" +topic cue" if CUE.search(it["left"] + it["right"]) else " no cue"), it["word"]].append(rec)
rng = random.Random(1); mean = lambda x: sum(x) / len(x); head = {}
print("options\tset\twords\tn\tmodern\told\tnone\torder_agreement\tletter_mass")
for k, name in sorted({x[:2] for x in g}):
    for lab, ws in (("MAIN4", MAIN), ("all", None)):
        ws = [w for (a, b, w) in g if (a, b) == (k, name) and (ws is None or w in ws)]
        if not ws: continue
        c = [mean([mean([x[j] for x in g[k, name, w]]) for w in ws]) for j in range(5)]
        bs = sorted(mean([mean([x[0] for x in rng.choices(g[k, name, w], k=len(g[k, name, w]))]) for w in ws]) for _ in range(1000))
        if lab == "MAIN4": head[k, name] = (c, bs[25], bs[974])
        print(k, name, f"{lab}({len(ws)})", sum(len(g[k, name, w]) for w in ws), f"{c[0]:.2f} [{bs[25]:.2f}, {bs[974]:.2f}]", *(f"{x:.2f}" for x in c[1:]), sep="\t")
    for w in [w for (a, b, w) in g if (a, b) == (k, name)]:
        x = g[k, name, w]; print(k, name, w, len(x), *(f"{mean([y[j] for y in x]):.2f}" for j in range(5)), sep="\t")
try:
    pm, mg, lq = (head["short", s] for s in ("pre-modern/old", "民國/modern", "late-Qing/modern"))
    agree = min(x[0][3] for x in (pm, mg, lq))
    if pm[0][1] < .7 or mg[0][0] < .7 or agree < .7: v = "TEST NOT WORKING: fix prompt or options"
    elif lq[1] <= .5 <= lq[2]: v = "MIXED: the late-Qing interval includes 50%"
    elif lq[0][0] >= .7: v = "FOLLOWS MEANING OR TOPIC: compare the cue and no-cue rows"
    elif lq[0][0] <= .3: v = "FOLLOWS STYLE"
    else: v = "MIXED"
    print(f"\nVERDICT (short options, 4 main words): {v}")
except KeyError as x: print("\nno verdict, missing", x)
