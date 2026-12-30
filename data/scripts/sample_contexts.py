"""Steps D4-D5 and the labelling sheets (pilot plan §4, §5.3).

D5 deduplication. Key = 24 characters left + word + 24 characters right (the whole window
when a side is shorter than 24).
  - Pre-modern: when the key occurs in several works, keep the copy from the earliest
    period (then lowest work id), so that a passage quoted by later works keeps its
    original date. dup_works = number of works sharing the key.
  - 民國: duplicates inside 民國 are reduced the same way. A 民國 occurrence whose key also
    occurs pre-modern is a quotation: quotes_premodern = 1, and it is left out of the
    main 民國 sample (it is a candidate for the old-sense-in-民國 set, §5.2 step 4).
  - Windows with fewer than MIN_SIDE characters on either side are dropped, and so are
    rule-based false hits (FALSE_HIT, e.g. 宇文化及).
D4 sampling. Strata: word x period group x genre (pre-modern), word x 民國. Up to N per
stratum, at most PER_WORK per work, seeded by stratum.

Sheets (Group M words only):
  labels_minguo.tsv      20 per word from the 民國 sample; 5 per word marked double=1
                         for the second annotator. label: modern / classical / unclear / not_word
  spotcheck_premodern.tsv 30 per word from the secular pre-modern sample, 10 per group
                         where possible. is_word: y / n; modern_sense: y / n

Usage (from exp-acl-anachronism-pilot/):  python3 scripts/sample_contexts.py
Writes contexts.tsv and results/sample_summary.tsv in data/, and the two sheets in labels/.
Refuses to overwrite a sheet that already has labels in it.
"""
import csv
import gzip
import os
import random
import sys
from collections import Counter, defaultdict

import sources as S

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEED = 20261224
N, PER_WORK, MIN_SIDE, KEY_SIDE = 100, 5, 16, 24
N_LABEL, N_DOUBLE, N_SPOT = 20, 5, 30
GCODE = {"早期": "E", "中期": "M", "晚期": "L", "民國": "R"}
PRANK = {p: i for i, p in enumerate(S.PERIODS)}

# Rule-based false hits (D6): word -> list of (character before, characters after) regexes
FALSE_HIT = {"文化": [("宇$", "")]}   # 宇文化及, a person's name: ~39% of pre-modern 文化

csv.field_size_limit(sys.maxsize)


def false_hit(r):
    import re
    return any(re.search(a, r["left"]) and re.match(b, r["right"]) for a, b in FALSE_HIT.get(r["word"], []))


def key(r):
    l, rt = r["left"], r["right"]
    if len(l) >= KEY_SIDE and len(rt) >= KEY_SIDE:
        return l[-KEY_SIDE:] + r["word"] + rt[:KEY_SIDE]
    return l + r["word"] + rt


def dedup(rows):
    by = defaultdict(list)
    for r in rows:
        by[key(r)].append(r)
    out = {}
    for k, rs in by.items():
        rs.sort(key=lambda r: (PRANK[r["period"]], r["source"], r["work"], r["file"], int(r["offset"])))
        best = rs[0]
        best["dup_works"] = len({r["work"] for r in rs})
        out[k] = best
    return out


def sample(rows, rng):
    rows = sorted(rows, key=lambda r: (r["work"], r["file"], int(r["offset"])))
    rng.shuffle(rows)
    per, picked = Counter(), []
    for r in rows:
        if per[r["work"]] < PER_WORK:
            per[r["work"]] += 1
            picked.append(r)
            if len(picked) == N:
                break
    return sorted(picked, key=lambda r: (PRANK[r["period"]], r["work"], r["file"], int(r["offset"])))


def has_labels(path, cols):
    if not os.path.exists(path):
        return False
    for r in csv.DictReader(open(path, encoding="utf-8"), delimiter="\t"):
        if any(r.get(c, "").strip() for c in cols):
            return True
    return False


def write(path, cols, rows):
    with open(path, "w", encoding="utf-8") as o:
        o.write("\t".join(cols) + "\n")
        for r in rows:
            o.write("\t".join(str(r.get(c, "")) for c in cols) + "\n")


def main():
    words = list(csv.DictReader(open(f"{HERE}/words.tsv", encoding="utf-8"), delimiter="\t"))
    wgroup = {w["word"]: w["group"] for w in words}
    for sheet, cols in [("labels_minguo.tsv", ["label", "label2"]),
                        ("spotcheck_premodern.tsv", ["is_word", "modern_sense"])]:
        if has_labels(f"{HERE}/../labels/{sheet}", cols):
            sys.exit(f"{sheet} already has labels; move it away before re-sampling")

    pre, mg = defaultdict(list), defaultdict(list)
    n_short, n_false = Counter(), Counter()
    with gzip.open(f"{HERE}/occurrences.tsv.gz", "rt", encoding="utf-8") as f:
        for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            if int(r["left_len"]) < MIN_SIDE or int(r["right_len"]) < MIN_SIDE:
                n_short[r["word"]] += 1
                continue
            if false_hit(r):
                n_false[r["word"]] += 1
                continue
            (mg if r["period"] == "民國" else pre)[r["word"]].append(r)

    contexts, summary = [], []
    for w in words:
        word = w["word"]
        p = dedup(pre[word])
        m = dedup(mg[word])
        for k, r in m.items():
            r["quotes_premodern"] = int(k in p)
        strata = defaultdict(list)
        for r in p.values():
            strata[(r["group"], r["genre"])].append(r)
        strata[("民國", "buddhist")] = [r for r in m.values() if not r["quotes_premodern"]]
        for (g, genre) in [(g, ge) for g in S.GROUPS for ge in ("secular", "buddhist")]:
            pool = strata.get((g, genre), [])
            if g == "民國" and genre == "secular":
                continue
            picked = sample(pool, random.Random(f"{SEED}-{word}-{g}-{genre}"))
            for n, r in enumerate(picked, 1):
                r["ctx_id"] = f"{word}-{GCODE[g]}{genre[0]}{n:03d}"
                r["wgroup"] = wgroup[word]
                r.setdefault("quotes_premodern", 0)
                contexts.append(r)
            summary.append([word, g, genre, len(pool), len({r["work"] for r in pool}),
                            len(picked), len({r["work"] for r in picked})])
        summary.append([word, "民國", "quotes_premodern", sum(r["quotes_premodern"] for r in m.values()),
                        "", "", ""])
        summary.append([word, "all", "dropped_short_window", n_short[word], "", "", ""])
        summary.append([word, "all", "dropped_false_hit_rule", n_false[word], "", "", ""])
        summary.append([word, "all", "raw_occurrences", len(pre[word]) + len(mg[word]), "", "", ""])

    cols = ["ctx_id", "word", "wgroup", "period", "group", "genre", "source", "work", "title",
            "author", "dynasty", "edition", "file", "offset", "dup_works", "quotes_premodern",
            "left", "right"]
    write(f"{HERE}/contexts.tsv", cols, contexts)
    write(f"{HERE}/results/sample_summary.tsv",
          ["word", "group", "genre", "pool", "pool_works", "sampled", "sampled_works"],
          [dict(zip(["word", "group", "genre", "pool", "pool_works", "sampled", "sampled_works"], s))
           for s in summary])

    # labelling sheets, Group M only
    lab, spot = [], []
    for w in words:
        if w["group"] != "M":
            continue
        word = w["word"]
        mine = [r for r in contexts if r["word"] == word]
        rng = random.Random(f"{SEED}-label-{word}")
        mg_s = [r for r in mine if r["group"] == "民國"]
        chosen = rng.sample(mg_s, min(N_LABEL, len(mg_s)))
        dbl = set(id(r) for r in chosen[:N_DOUBLE])
        for r in sorted(chosen, key=lambda r: r["ctx_id"]):
            lab.append({**r, "context": f"{r['left']}【{word}】{r['right']}",
                        "double": int(id(r) in dbl)})
        sec = {g: [r for r in mine if r["group"] == g and r["genre"] == "secular"] for g in S.GROUPS[:3]}
        take, rest = [], []
        for g in S.GROUPS[:3]:
            pool = sec[g][:]
            rng.shuffle(pool)
            take += pool[:N_SPOT // 3]
            rest += pool[N_SPOT // 3:]
        rng.shuffle(rest)
        take += rest[:N_SPOT - len(take)]
        for r in sorted(take, key=lambda r: r["ctx_id"]):
            spot.append({**r, "context": f"{r['left']}【{word}】{r['right']}"})
    write(f"{HERE}/../labels/labels_minguo.tsv",
          ["ctx_id", "word", "title", "author", "double", "context", "label", "label2", "note"], lab)
    write(f"{HERE}/../labels/spotcheck_premodern.tsv",
          ["ctx_id", "word", "period", "title", "author", "context", "is_word", "modern_sense", "note"], spot)
    print(f"{len(contexts)} contexts, {len(lab)} 民國 label rows, {len(spot)} spot-check rows")


if __name__ == "__main__":
    main()
