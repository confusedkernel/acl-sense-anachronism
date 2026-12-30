"""Build items.tsv (all the models see) and labels.tsv (scoring only) from ../labels/labels_senses_v3_words_silver.tsv.
use = 1 marks rows that count: old or modern, at most CAP per place, word and sense, and windows of one word never overlap.
Which rows are kept depends on a hash of the id, not on any result.   --labels-only rebuilds labels.tsv after relabelling."""
import collections, csv, hashlib, os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); CAP = 3; W = ("選舉", "物理", "影響", "生產")
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"))
def wr(p, rows, mode="w"):
    with open(p, mode, encoding="utf-8", newline="") as f: w = csv.DictWriter(f, list(rows[0]), delimiter="\t", lineterminator="\n"); w.writeheader(); w.writerows(rows)
pos = {r["cand_id"]: (r["file"], int(r["offset"])) for r in rd("../data/candidates/v3_search/candidates.tsv")}
R = [r for r in rd("../labels/labels_senses_v3_words_silver.tsv") if r["word"] in W and r["sense_era"] != "not_word"]
n, kept, use = collections.Counter(), collections.defaultdict(list), set()
for r in sorted(R, key=lambda r: hashlib.sha256(r["ctx_id"].encode()).hexdigest()):
    k = (r["block"], r["word"], r["sense_era"]); f, o = pos[r["ctx_id"]]
    if r["sense_era"] in ("old", "modern") and n[k] < CAP and all(abs(o - p) >= 130 for p in kept[r["word"], f]): n[k] += 1; kept[r["word"], f].append(o); use.add(r["ctx_id"])
if "--labels-only" not in sys.argv:
    wr("items.tsv", [dict(item_id=r["ctx_id"], word=r["word"], left=r["left"], right=r["right"]) for r in R] + [dict(item_id="NOCTX-" + w, word=w, left="……", right="……") for w in W], "x")
wr("labels.tsv", [dict(item_id=r["ctx_id"], word=r["word"], era=r["sense_era"], source="llm", place=r["block"], work=r["work"], use=int(r["ctx_id"] in use)) for r in R])
for w in W: x = [r for r in R if r["word"] == w and r["ctx_id"] in use]; print(w, {e: (sum(r["sense_era"] == e for r in x), len({r["block"] for r in x if r["sense_era"] == e})) for e in ("old", "modern")}, "of", sum(r["word"] == w for r in R))
