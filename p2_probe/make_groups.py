"""Build groups.tsv: passages that may come from the same article share a group, and a group is never split between training and test.
The corpus has no article boundaries, so two passages are linked when any copies of them lie within GAP characters
of each other in the same source file. Runs on rainbow only (needs corpus/xml). Does not read the labels."""
import collections, csv, glob, os, re
os.chdir(os.path.dirname(os.path.abspath(__file__)))
GAP = 2000; X = "/mnt/md0/projects/sindia/corpus/xml/"
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t"))
meta = {r["ctx_id"]: r for r in rd("../labels/labels_senses_v2_silver.tsv")}
items = [r for r in rd("../mc_test_v2/items.tsv") if r["item_id"] in meta and meta[r["item_id"]]["set"] != "premodern"]
han = lambda t: re.sub("[^㐀-鿿豈-﫿]", "", t)
text = {}
def load(f):
    t = open(f, encoding="utf-8").read(); text[f] = han(re.sub("<[^>]*>", "", t[t.find("</teiHeader>") + 12:]))
titles = {meta[r["item_id"]]["work"] for r in items if meta[r["item_id"]]["set"] == "late_qing"}
for f in glob.glob(X + "ctext/*/*.xml"):
    m = re.search(r'<metadata name="title">([^<]*)<', open(f, encoding="utf-8").read(3000))
    if m and m[1] in titles: load(f)
if any(meta[r["item_id"]]["set"] == "minguo" for r in items):
    for f in glob.glob(X + "cbeta/*.xml"):
        if re.search(r'<metadata name="dynasty">民國<', open(f, encoding="utf-8").read(3000)): load(f)
pos, lost = [], []
for r in items:
    k = han(r["left"])[-20:] + r["word"] + han(r["right"])[:20]; n = 0
    for f, t in text.items():
        i = t.find(k)
        while i >= 0: pos.append((f, i, r["item_id"])); n += 1; i = t.find(k, i + 1)
    if not n: lost.append(r["item_id"])
par = {r["item_id"]: r["item_id"] for r in items}
def root(x):
    while par[x] != x: x = par[x]
    return x
pos.sort()
for a, b in zip(pos, pos[1:]):
    if a[0] == b[0] and b[1] - a[1] < GAP: par[root(a[2])] = root(b[2])
names = {}
with open("groups.tsv", "w", encoding="utf-8") as f:
    f.write("item_id\tgroup\n")
    for r in items: g = names.setdefault(root(r["item_id"]), f"G{len(names)+1:03d}"); f.write(f"{r['item_id']}\t{g}\n")
print(len(text), "source files;", len(items), "passages;", len(names), "groups; not found:", lost)
for w in dict.fromkeys(r["word"] for r in items):
    c = collections.Counter(names[root(r["item_id"])] for r in items if r["word"] == w); print(w, sum(c.values()), "passages,", len(c), "groups, largest", max(c.values()))
