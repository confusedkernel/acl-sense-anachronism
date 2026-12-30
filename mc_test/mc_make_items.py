"""Collect the labelled rows for the multiple-choice test into mc_items.tsv."""
import csv, os, collections
os.chdir(os.path.dirname(os.path.abspath(__file__)))
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"))
ctx = {r["ctx_id"]: r for r in rd("../data/contexts.tsv")}
out = []
add = lambda i, s, w, sid, src, l, r: out.append(dict(item_id=i, set=s, word=w, sense_id=sid, work=src, left=l, right=r))
for r in rd("../labels/spotcheck_premodern_silver.tsv"):
    c = ctx[r["ctx_id"]]
    if r["is_word"] == "y" and r["word"] != "科學" and c["genre"] == "secular":
        add(r["ctx_id"], "premodern", r["word"], "by_date", c["work"], c["left"], c["right"])
for r in rd("../labels/labels_minguo_silver.tsv"):
    c = ctx[r["ctx_id"]]
    if r["sense_id"] not in ("unclear", "not_word") and r["label"] != "unclear" and r["word"] != "科學":
        add(r["ctx_id"], "minguo", r["word"], r["sense_id"], c["work"], c["left"], c["right"])
for r in rd("../labels/labels_late_qing_silver.tsv"):
    if r["sense_id"] not in ("unclear", "not_word") and not r["dup_of"]:
        add(r["ctx_id"], "late_qing", r["word"], r["sense_id"], r["title"], r["left"], r["right"])
for w in dict.fromkeys(o["word"] for o in out): add("NOCTX-" + w, "no_context", w, "", "", "……", "……")
with open("mc_items.tsv", "w", encoding="utf-8", newline="") as f:
    w = csv.DictWriter(f, list(out[0]), delimiter="\t", lineterminator="\n"); w.writeheader(); w.writerows(out)
print(collections.Counter(o["set"] for o in out))
