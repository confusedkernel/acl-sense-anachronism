"""Build groups.tsv for all six words together: passages closer than 2,000 characters in any source file share a group. Rainbow only. Does not read the labels."""
import csv, glob, os, re
from multiprocessing import Pool
os.chdir(os.path.dirname(os.path.abspath(__file__))); rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8"), delimiter="\t")); han = lambda t: re.sub("[^㐀-鿿豈-﫿]", "", t)
M = {r["ctx_id"]: r for r in rd("../labels/labels_senses_v2_silver.tsv")}
I = [r for r in rd("../mc_test_v2/items.tsv") if r["item_id"] in M and M[r["item_id"]]["set"] == "late_qing"] + [r for r in rd("../mc_test_v3/items.tsv") if not r["item_id"].startswith("NOCTX")]
K = {r["item_id"]: han(r["left"])[-20:] + r["word"] + han(r["right"])[:20] for r in I}; T = {r["work"] for r in rd("../data/candidates/v3_search/candidates.tsv")} | {M[r["item_id"]]["work"] for r in I if r["item_id"] in M}
def scan(f):
    t = open(f, encoding="utf-8").read(); m = re.search(r'<metadata name="title">([^<]*)<', t[:3000])
    if not m or m[1] not in T: return []
    b = han(re.sub("<[^>]*>", "", t[t.find("</teiHeader>") + 12:])); return [(f, x.start(), i) for i, k in K.items() for x in re.finditer(k, b)]
if __name__ == "__main__":
    with Pool(12) as p: pos = sorted(x for r in p.map(scan, glob.glob("/mnt/md0/projects/sindia/corpus/xml/ctext/*/*.xml"), chunksize=8) for x in r)
    lost = set(K) - {x[2] for x in pos}; par = {i: i for i in K}
    def root(x):
        while par[x] != x: x = par[x]
        return x
    for a, b in zip(pos, pos[1:]):
        if a[0] == b[0] and b[1] - a[1] < 2000: par[root(a[2])] = root(b[2])
    n = {}
    with open("groups.tsv", "w", encoding="utf-8") as o: o.write("item_id\tgroup\n"); [o.write(f"{i}\t{n.setdefault(root(i), f'H{len(n)+1:03d}')}\n") for i in K]
    print(len(K), "passages", len(n), "groups; not found:", sorted(lost))
