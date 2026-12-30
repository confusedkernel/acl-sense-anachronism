"""LLM silver labels for five candidate words (Claude Opus 5.6, one pass, 34 characters each side, title and source hidden), 2026-12-30.
Writes labels_senses_v3_words_silver.tsv and moe_senses_v3_words.tsv. Senses with a number: 教育部《重編國語辭典修訂本》via moedict.tw, CC BY-ND 3.0 TW; P = project.
`era` is OUR assignment. ? = unclear, 0 = not this word."""
import collections, csv, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
S = [("選舉", "1", "old", "擇善而推舉。"), ("選舉", "2", "modern", "政治組織或社會團體，依規定由全部或部分成員，抉擇一個或少數人，充任某種職位的一種程序。"),
     ("影響", "1", "modern", "如影之隨形，響之隨聲。即一方發生一種動作而引起他方發生變化或行動的作用。"), ("影響", "2", "old", "蹤跡、消息。"), ("影響", "3", "old", "根據、道理。"), ("影響", "4", "old", "空虛不實的事情。"), ("影響", "5", "old", "隱約的印象。"), ("影響", "P1", "old", "影子與回聲，比喻應驗極快（捷於影響）"),
     ("物理", "1", "old", "事物的道理。"), ("物理", "2", "modern", "研究物體的性質、狀態、運動等變化的學科。"),
     ("生產", "1", "old", "憑勞力工作，賺錢維持生活。"), ("生產", "2", "both", "生孩子。"), ("生產", "3", "modern", "經濟學上指能創造效用或增加效用的人類活動。如農民種植稻米、蔬果，工廠勞動者織布、煉鋼等。"),
     ("機關", "1", "both", "有機件可以操控活動的器械。"), ("機關", "2", "both", "控制器械的開關。"), ("機關", "3", "old", "計謀、陷阱。"), ("機關", "4", "modern", "有組織的團體。多指辦理事務的機構。"), ("機關", "P1", "modern", "輪機、蒸汽機（日本海軍職稱：機關士、機關手）")]
L = {("選舉", "1"): "336 321 531 340 45 343 30 525 497 341 320 1294 500 961 503 322 1282 44 527 1292 966 488 502 509 53 1252 1172 600 493 59 492 54 55 1293 535 524 529 58 501 533 43 528 1057 490 960 494 338 526 31 337 323 601 1210 532 1291 324 32 496 42 342 504 1307 530 536 56 344 523 505 599 1059 1295 489 57 1303 1058 962 495 1173",
     ("選舉", "?"): "506 1060 1296 593 534 543 1174 544 47 1063 339", ("選舉", "2"): "*",
     ("影響", "P1"): "216 214 223 220 222 215 217 394 810 218 1225 1224 392 391", ("影響", "4"): "1213 807 1250 1191", ("影響", "5"): "393 1298 1192 812 219 1039 390 225 389 213 221", ("影響", "?"): "1330 224 1315", ("影響", "1"): "815 802 809 804 806 805 813 808 814 1190 803 811 801",
     ("物理", "2"): "611 613 615 85 368 968 969 612 365 620 366 971 76 1178 70 605 970 610 618 1094 67 1319 1179 614 604", ("物理", "0"): "1247 1297", ("物理", "?"): "86 1318 352 74 1177 68 355 361 60 356 353 354 359 77", ("物理", "1"): "*",
     ("生產", "1"): "1139 1193 229 1040 395 1140 1195 1194 396 1196 235 830 230 827", ("生產", "0"): "1041 1042 818", ("生產", "?"): "825 826 228 397 816", ("生產", "3"): "822 828 817 231 821 233 829 226 823 824 232 819 820 234 227",
     ("機關", "0"): "973", ("機關", "?"): "630 93", ("機關", "4"): "631 629 95 92 625 1101 1099 94 1097 623 627 628 632 624", ("機關", "1"): "371 1004 88 1096 372 1100 90 1103 1102 993 1098 89 1007 626 369 1008 1006 96 91 87 370 1005", ("機關", "P1"): "*"}
C = [r for r in csv.DictReader(open("../data/candidates/v3_search/candidates.tsv", encoding="utf-8"), delimiter="\t") if r["src"] == "core" and r["word"] in {s[0] for s in S}]
lab = {}
for (w, s), v in L.items():
    if v != "*":
        for i in v.split(): k = (w, f"S{int(i):04d}"); assert k not in lab, k; lab[k] = s
ids = {(r["word"], r["cand_id"]) for r in C}; assert set(lab) <= ids, set(lab) - ids
rest = {w: s for (w, s), v in L.items() if v == "*"}; left = [k for k in ids if k not in lab and k[0] not in rest]; assert not left, left
era = {(w, s): e for w, s, e, _ in S} | {(w, "?"): "unclear" for w in "選舉 影響 物理 生產 機關".split()} | {(w, "0"): "not_word" for w in "選舉 影響 物理 生產 機關".split()}
C.sort(key=lambda r: (r["word"], r["file"], int(r["offset"]))); block = 0; prev = None; out = []
for r in C:       # block = run of hits less than 2,000 characters apart in one source file
    k = (r["word"], r["file"])
    if prev is None or prev[0] != k or int(r["offset"]) - prev[1] >= 2000: block += 1
    prev = (k, int(r["offset"])); s = lab.get((r["word"], r["cand_id"])) or rest[r["word"]]
    out.append(dict(ctx_id=r["cand_id"], set="late_qing", word=r["word"], sense_id=f"{r['word']}-{s}" if s not in "?0" else era[r["word"], s], sense_era=era[r["word"], s], work=r["work"], block=f"B{block:03d}", left=r["left"], right=r["right"], note="LLM silver (Claude Opus 5.6, single pass, title/source hidden) 2026-12-30"))
def wr(p, rows): w = csv.DictWriter(open(p, "w", encoding="utf-8", newline=""), list(rows[0]), delimiter="\t", lineterminator="\n"); w.writeheader(); w.writerows(rows)
wr("labels_senses_v3_words_silver.tsv", out); wr("moe_senses_v3_words.tsv", [dict(sense_id=f"{w}-{s}", word=w, era=e, source="project" if s[0] == "P" else "MOE", definition=d) for w, s, e, d in S])
print("word\trows old/modern/both/unclear/not\tseparate places old/modern\tlargest place\tworks with both")
for w in rest.keys() | {r["word"] for r in out}:
    x = [r for r in out if r["word"] == w]; c = collections.Counter(r["sense_era"] for r in x); b = {e: {r["block"] for r in x if r["sense_era"] == e} for e in ("old", "modern")}; q = collections.Counter((r["block"], r["work"]) for r in x if r["sense_era"] in b)
    wk = {e: {r["work"] for r in x if r["sense_era"] == e} for e in b}; print(w, "/".join(str(c[k]) for k in ("old", "modern", "both", "unclear", "not_word")), f"{len(b['old'])}/{len(b['modern'])}", q.most_common(1)[0], len(wk["old"] & wk["modern"]), collections.Counter(r["sense_id"] for r in x).most_common(6), sep="\t")
