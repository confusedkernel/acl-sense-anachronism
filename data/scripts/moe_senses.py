"""Build mc_test/moe_senses.tsv (refuses to overwrite it, because `era` may have been corrected by hand)
 from the moedict packs (教育部《重編國語辭典修訂本》, CC BY-ND 3.0 TW; definitions verbatim).
`era` is OUR assignment, not the dictionary's: old = attested in the entry's pre-1789 quotations and not a
modern concept; modern = concept from c. 1860 on; both = in use before and after."""
import glob, json, os, re, csv
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ERA = {"經濟": "old modern modern", "革命": "old modern modern", "民主": "modern", "自由": "both modern",
       "文化": "modern old", "發明": "modern old modern", "交通": "both old old old old modern",
       "階級": "old old modern", "社會": "modern both old", "科學": "modern modern"}
esc = lambda w: "".join("%%u%04X" % ord(c) for c in w)
cl = lambda x: re.sub("[`~]", "", x)
found = {}
for f in glob.glob(ROOT + "/external/moedict.tw/data/dictionary/pack/*.txt"):
    t = open(f, encoding="utf-8").read()
    if any(esc(w) in t for w in ERA):
        d = json.loads(t); found.update({w: d[esc(w)] for w in ERA if esc(w) in d})
with open(ROOT + "/mc_test/moe_senses.tsv", "x", encoding="utf-8", newline="") as o:
    w = csv.writer(o, delimiter="\t", lineterminator="\n")
    w.writerow(["sense_id", "word", "era", "source", "definition", "quotations_examples"])
    for k, eras in ERA.items():
        ds = [d for h in found[k]["h"] for d in h["d"]]; eras = eras.split(); assert len(ds) == len(eras), k
        for i, (d, e) in enumerate(zip(ds, eras), 1):
            w.writerow([f"{k}-{i}", k, e, "MOE", cl(d["f"]), " | ".join(map(cl, d.get("q", []) + d.get("e", [])))])
    for i, k, e, s in (("民主-P1", "民主", "old", "百姓的君主、統治者"), ("民主-P2", "民主", "modern", "民選的國家元首、總統（晚清用法）"),
                       ("科學-P1", "科學", "old", "科舉之學"), ("社會-P1", "社會", "modern", "公司、會社（晚清用法）"),
                       ("發明-P1", "發明", "old", "顯明、開悟（佛教：發明心地、心華發明）"), ("階級-P1", "階級", "old", "次第、層次（如修行階位）")):
        w.writerow([i, k, e, "project (not in MOE)", s, ""])
