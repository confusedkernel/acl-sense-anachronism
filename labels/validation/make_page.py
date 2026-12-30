"""python make_page.py [SHEET.csv] [OUT.html]     Build the one-file annotation page from a sheet and the senses in 標註說明.md.
Never opens validation_key.tsv, so the page cannot give away the LLM labels."""
import csv, hashlib, json, os, re, sys
here = os.path.dirname(os.path.abspath(__file__)); sheet = sys.argv[1] if len(sys.argv) > 1 else here + "/validation_sheet.csv"; out = sys.argv[2] if len(sys.argv) > 2 else here + "/annotate.html"
senses, w = {}, None
for line in open(here + "/標註說明.md", encoding="utf-8"):
    if line.startswith("## "): w = line[3:].strip(); senses[w] = []
    m = re.match(r"\| (P?\d) \| (.+) \|$", line.strip())
    if m and w: senses[w].append([m[1], m[2]])
rows = []
for r in csv.DictReader(open(sheet, encoding="utf-8-sig")):
    l, t = r["原文"].split(f"【{r['詞']}】"); assert senses[r["詞"]]; rows.append(dict(no=r["編號"], w=r["詞"], l=l, r=t))
d = dict(id=hashlib.sha256(json.dumps(rows, ensure_ascii=False).encode()).hexdigest()[:12], rows=rows, senses={k: v for k, v in senses.items() if any(r["w"] == k for r in rows)})
open(out, "w", encoding="utf-8").write(open(here + "/page_template.html", encoding="utf-8").read().replace("__DATA__", json.dumps(d, ensure_ascii=False).replace("<", "\\u003c")))
print(len(rows), "passages ->", out)
