"""Build items.tsv (texts the models read) and labels.tsv (used only for scoring) from ../labels/.
  python make_items.py                                   both files; refuses to overwrite items.tsv
  python make_items.py --labels-only [--human SHEET.csv] rebuild labels.tsv, e.g. after the human check.
    With --human, the person's answer replaces the LLM label on every row they answered."""
import argparse, collections, csv, os, re
ap = argparse.ArgumentParser(); ap.add_argument("--labels-only", action="store_true"); ap.add_argument("--human"); a = ap.parse_args()
if a.human: a.human = os.path.abspath(a.human)
os.chdir(os.path.dirname(os.path.abspath(__file__)))
rd = lambda p, d="\t": list(csv.DictReader(open(p, encoding="utf-8-sig"), delimiter=d))
def wr(p, rows, mode="w"):
    with open(p, mode, encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), delimiter="\t", lineterminator="\n"); w.writeheader(); w.writerows(rows)
VER = re.compile("的|了|們|這|那|麼|是|在|就|都|很|沒|呢|嗎"); CLA = re.compile("之|也|矣|焉|乎|者|其|於|而|以|則|曰|耳|哉|乃")
TOPIC = re.compile("鐵路|鐵道|輪船|汽船|汽車|火車|電報|電線|電信|航|郵|運輸|貿易|通商|商埠")
USE = {("late_qing", "經濟"), ("late_qing", "交通"), ("minguo", "發明")}
rows, seen = [], set()
for r in rd("../labels/labels_senses_v2_silver.tsv"):
    if r["set"] != "premodern" and (r["set"], r["word"]) not in USE: continue
    if r["set"] == "premodern":
        if (r["word"], r["passage"]) in seen: continue      # overlapping pre-modern passages count once
        seen.add((r["word"], r["passage"]))
    rows.append(r)
era = {r["sense_id"]: r["era"] for r in rd("../mc_test/moe_senses.tsv")}; human = {}
if a.human:
    key = {r["no"]: r for r in rd("../labels/validation/validation_key.tsv")}
    for r in rd(a.human, ","):
        x = r["答案"].strip().upper().replace("？", "?"); k = key[r["編號"]]
        if x: human[k["ctx_id"]] = {"0": "not_word", "?": "unclear"}.get(x) or era[f"{k['word']}-{x}"]
lab = []
for r in rows:
    e = human.get(r["ctx_id"], r["sense_era"])
    if e == "both" and r["set"] == "premodern": e = "old"   # still-current senses are old by date here
    t = r["left"] + r["right"]
    lab.append(dict(item_id=r["ctx_id"], set=r["set"], word=r["word"], era=e, source="human" if r["ctx_id"] in human else "llm",
        seen_in_v1=r["seen_in_v1"], style="vernacular" if len(VER.findall(t)) > len(CLA.findall(t)) else "classical",
        topic_word=int(r["word"] == "交通" and bool(TOPIC.search(t))), work=r["work"]))
if not a.labels_only:
    it = [dict(item_id=r["ctx_id"], word=r["word"], left=r["left"], right=r["right"]) for r in rows]
    it += [dict(item_id="NOCTX-" + r["word"], word=r["word"], left="……", right="……") for r in rd("options.tsv")]
    wr("items.tsv", it, "x"); print(len(it), "items")
wr("labels.tsv", lab)
print(collections.Counter((r["set"], r["word"], r["era"]) for r in lab if r["era"] in ("old", "modern"))); print("human labels used:", len(human))
