"""Step D1-D3: every occurrence of every word in words.tsv, with a 64-character window.

Reads kanripo source files (pre-modern) and CBETA 民國 XML, cleaned as in sources.py.
A window never crosses a gap (missing character, removed note, file boundary), so it can be
shorter than 64 on either side near a gap; left_len / right_len record that.

Usage (from exp-acl-anachronism-pilot/):  python3 scripts/find_occurrences.py [--jobs 24]
Writes occurrences.tsv.gz (one row per occurrence), works.tsv (every work seen, kept or
dropped with the reason) and results/counts.tsv (occurrences and cleaned characters per
word x period x genre).
"""
import argparse
import csv
import gzip
import os
from collections import Counter
from multiprocessing import Pool

import sources as S

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WIN = 64
WORDS = [r["word"] for r in csv.DictReader(open(f"{HERE}/words.tsv", encoding="utf-8"), delimiter="\t")]


def scan(run, stem):
    for word in WORDS:
        i = run.find(word)
        while i != -1:
            left = run[max(0, i - WIN):i]
            right = run[i + len(word):i + len(word) + WIN]
            yield word, stem, i, left, right
            i = run.find(word, i + 1)


def do_kanripo(w):
    hits, chars = [], 0
    for stem, run in S.kanripo_runs(w):
        chars += len(run)
        hits.extend(scan(run, stem))
    return w, hits, chars


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=24)
    args = ap.parse_args()

    works = list(S.kanripo_works())
    keep = [w for w in works if not w["drop"]]
    print(f"kanripo: {len(works)} works, {len(keep)} kept")

    cols = ["source", "work", "title", "author", "dynasty", "period", "group", "genre",
            "edition", "file", "offset", "word", "left_len", "right_len", "left", "right"]
    counts, chars = Counter(), Counter()
    work_rows = []
    with gzip.open(f"{HERE}/occurrences.tsv.gz", "wt", encoding="utf-8") as out:
        out.write("\t".join(cols) + "\n")

        def emit(w, hits, n_chars, period):
            chars[(period, w["genre"])] += n_chars
            for word, stem, off, left, right in hits:
                counts[(word, period, w["genre"])] += 1
                out.write("\t".join(map(str, [w["source"], w["work"], w["title"], w["author"],
                          w["dynasty"], period, S.GROUP[period], w["genre"], w["edition"], stem,
                          off, word, len(left), len(right), left, right])) + "\n")

        with Pool(args.jobs) as pool:
            for n, (w, hits, n_chars) in enumerate(pool.imap_unordered(do_kanripo, keep, chunksize=4), 1):
                emit(w, hits, n_chars, w["period"])
                work_rows.append([w["source"], w["work"], w["title"], w["dynasty"], w["period"],
                                  w["genre"], w["edition"], n_chars, len(hits), ""])
                if n % 500 == 0:
                    print(f"  {n}/{len(keep)}", flush=True)
        for w in works:
            if w["drop"]:
                work_rows.append([w["source"], w["work"], w["title"], w["dynasty"], w["period"],
                                  w["genre"], w["edition"], "", "", w["drop"]])

        n_files = 0
        for meta, text in S.cbeta_minguo():
            pid = meta["post_id"]
            w = {"source": "cbeta", "work": pid.rsplit("_", 1)[0], "title": meta.get("title", ""),
                 "author": meta.get("author", ""), "dynasty": "民國", "genre": "buddhist", "edition": "CBETA"}
            hits, n_chars = [], 0
            for run in text.split(S.GAP):
                n_chars += len(run)
                hits.extend(scan(run, pid))
            emit(w, hits, n_chars, "民國")
            work_rows.append(["cbeta", pid, w["title"], "民國", "民國", "buddhist", "CBETA",
                              n_chars, len(hits), ""])
            n_files += 1
        print(f"cbeta 民國: {n_files} files")

    with open(f"{HERE}/works.tsv", "w", encoding="utf-8") as o:
        o.write("source\twork\ttitle\tdynasty\tperiod\tgenre\tedition\tclean_chars\thits\tdropped\n")
        for r in sorted(work_rows, key=lambda r: (r[0], r[1])):
            o.write("\t".join(map(str, r)) + "\n")

    os.makedirs(f"{HERE}/results", exist_ok=True)
    with open(f"{HERE}/results/counts.tsv", "w", encoding="utf-8") as o:
        keys = [(p, g) for p in S.PERIODS for g in ("secular", "buddhist") if chars[(p, g)]]
        o.write("word\t" + "\t".join(f"{p}/{g}" for p, g in keys) + "\n")
        o.write("(characters)\t" + "\t".join(str(chars[k]) for k in keys) + "\n")
        for word in WORDS:
            o.write(word + "\t" + "\t".join(str(counts[(word,) + k]) for k in keys) + "\n")
    print("done")


if __name__ == "__main__":
    main()
