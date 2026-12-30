"""Compare a filled sheet with the LLM labels: python score.py validation_sheet.csv
Compares old / modern / other. Rules (fixed 2026-12-30, before any human label): see README.md."""
import collections, csv, math, os, sys
sheet = os.path.abspath(sys.argv[1]); os.chdir(os.path.dirname(os.path.abspath(__file__)))
rd = lambda p, **k: list(csv.DictReader(open(p, encoding="utf-8-sig"), **k))
key = {r["no"]: r for r in rd("validation_key.tsv", delimiter="\t")}
era = {r["sense_id"]: r["era"] for r in rd("../../mc_test/moe_senses.tsv", delimiter="\t")}
def group(e, k):
    if e == "both" and k["set"] == "premodern": return "old"   # still-current senses are old by date here
    return e if e in ("old", "modern") else "other"
rows, blank = [], 0
for r in rd(sheet):
    a = r["答案"].strip().upper().replace("？", "?"); k = key[r["編號"]]
    if not a: blank += 1; continue
    sid = f"{k['word']}-{a}"
    if a not in ("0", "?") and sid not in era: sys.exit(f"{r['編號']}: unknown answer {a!r}")
    rows.append((k, group(k["llm_era"], k), group(era.get(sid, "other"), k), sid, r["原文"]))
if blank: print(f"WARNING: {blank} rows are still blank; the result below is not final\n")
def report(name, x):
    n = len(x)
    if not n: return None
    p = sum(a == b for _, a, b, *_ in x) / n; z = 1.96
    c = (p + z*z/2/n) / (1 + z*z/n); h = z * math.sqrt(p*(1-p)/n + z*z/4/n/n) / (1 + z*z/n)
    A, B = (collections.Counter(r[i] for r in x) for i in (1, 2)); e = sum(A[c_] * B[c_] for c_ in A) / n / n
    print(f"{name}\t{n}\t{p:.0%} [{c-h:.0%}, {c+h:.0%}]\t" + ("-" if e == 1 else f"{(p-e)/(1-e):.2f}")); return p
print("rows\tn\tagreement [95%]\tkappa")
rand = [r for r in rows if r[0]["sample"] == "random"]; main = [r for r in rows if r[0]["set"] != "premodern"]
report("all random", rand); ok = []
ok.append(report("main words, random", [r for r in rand if r[0]["set"] != "premodern"]))
report("pre-modern, random", [r for r in rand if r[0]["set"] == "premodern"])
print("\nmain words, random + top-up, by LLM label")
for w in ("經濟", "交通", "發明"):
    for e in ("old", "modern"): ok.append(report(f"{w} {e}", [r for r in main if r[0]["word"] == w and r[1] == e]))
if None not in ok: print("\nRESULT:", "PASS" if ok[0] >= .85 and min(ok[1:]) >= .8 else "NOT PASSED", "" if not blank else "(incomplete)")
print("\nDisagreements")
for k, a, b, sid, t in rows:
    if a != b: print(k["no"], k["ctx_id"], f"LLM {k['llm_sense_id']} ({a})", f"human {sid} ({b})", t[44:88], sep="\t")
