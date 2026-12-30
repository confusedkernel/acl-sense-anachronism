"""Draw the human validation sample from ../labels_senses_v2_silver.tsv. Seeded; refuses to overwrite.
random: 20% of the rows the version 2 test uses, drawn within each set x word, whatever the LLM label.
topup:  extra random rows so each main word has at least 10 old and 10 modern (by LLM label). Scored separately."""
import collections, csv, math, os, random
os.chdir(os.path.dirname(os.path.abspath(__file__)))
rows = [r for r in csv.DictReader(open("../labels_senses_v2_silver.tsv", encoding="utf-8"), delimiter="\t")
        if not (r["set"] == "late_qing" and r["word"] in ("革命", "文化"))]
MAIN = [("late_qing", "經濟"), ("late_qing", "交通"), ("minguo", "發明")]
rng = random.Random(20261230); g = collections.defaultdict(list)
for r in rows: g[r["set"], r["word"]].append(r)
pick = []
for k in sorted(g):
    x = g[k][:]; rng.shuffle(x); n = math.ceil(.2 * len(x))
    pick += [(r, "random") for r in x[:n]]
    if k in MAIN:
        for e in ("old", "modern"):
            need = 10 - sum(r["sense_era"] == e for r in x[:n])
            pick += [(r, "topup") for r in [r for r in x[n:] if r["sense_era"] == e][:max(0, need)]]
rng.shuffle(pick)
order = sorted(range(len(pick)), key=lambda i: pick[i][0]["word"])   # one word at a time, random within the word
with open("validation_sheet.csv", "x", encoding="utf-8-sig", newline="") as f, open("validation_key.tsv", "x", encoding="utf-8", newline="") as h:
    a = csv.writer(f); b = csv.writer(h, delimiter="\t", lineterminator="\n")
    a.writerow(["編號", "詞", "原文", "答案", "備註"]); b.writerow(["no", "ctx_id", "set", "word", "sample", "llm_sense_id", "llm_era"])
    for n, i in enumerate(order, 1):
        r, s = pick[i]; no = f"V{n:03d}"
        a.writerow([no, r["word"], f"{r['left']}【{r['word']}】{r['right']}", "", ""])
        b.writerow([no, r["ctx_id"], r["set"], r["word"], s, r["sense_id"], r["sense_era"]])
print(len(rows), "rows in the pool;", collections.Counter(s for _, s in pick))
print(collections.Counter((r["set"], r["word"], s) for r, s in pick))
