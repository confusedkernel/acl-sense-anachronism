"""Shared corpus access for the anachronism pilot.

Pre-modern text: kanripo source files (not corpus/xml, which merges the 四庫 提要 and the
interlinear notes into the main text). Cleaning is the TTE pilot step 3 code
(exp-tte-pilot/scripts/make_segments.py), copied here so this pilot stands alone:
front/back-matter files are skipped, (...) notes and non-Han characters removed, and
□ / &KR....; become gaps that no context crosses.

Work selection (README, "Data rules"):
  - KR1-KR4 from both kanripo source trees, KR6 (佛部) from the full-corpora tree
  - catalogue dynasty must map to a period below; blank, 日本, 新羅, 高麗, 民國 are dropped
  - 清 only from the 文淵閣本 (BASEEDITION WYG), finished by 1789; KR6 清 dropped
  - KR1 (經部) only up to 漢, since later 經部 works are commentaries that quote
    earlier text; also without titles with 注/疏/註/纂圖/解詁 (dated by the classic but
    carrying later commentary inline) and two later attributions (KR1_LATE)
Modern-period text: corpus/xml/cbeta files with dynasty 民國 (almost all 太虛, 印順, 呂澂).
"""
import glob
import os
import re

ROOT = "/mnt/md0/projects/sindia"
ARCH = "/mnt/md0/archives/sindia"
SRC_DIRS = [f"{ARCH}/exp-collecting-corpora/kanseki/source",      # kanripo-after-suitang
            f"{ARCH}/exp-kanripo-full-corpora/source"]            # the rest of kanripo
CAT = f"{ARCH}/exp-kanripo-full-corpora/catalog/KR-Catalog/KR"
CBETA = f"{ROOT}/corpus/xml/cbeta"

HAN = r"㐀-鿿豈-﫿\U00020000-\U0003ffff"
GAP = "\x00"

PERIOD = {}
for names, p in [("周 秦", "先秦"), ("漢 後漢 東漢", "漢"),
                 ("魏 曹魏 晉 西晉 東晉 前晉 吳 梁 陳 南齊 蕭齊 劉宋 南朝宋 北魏 後魏 元魏 東魏 "
                  "北齊 高齊 北周 姚秦 後秦 符秦 乞伏秦 西秦 北涼 南北朝", "魏晉南北朝"),
                 ("隋 唐 五代 南唐 後唐 後蜀 蜀 後周 後晉", "隋唐五代"),
                 ("宋 北宋 金 遼 元", "宋元"), ("明", "明"), ("清 淸", "清")]:
    for n in names.split():
        PERIOD[n] = p
PERIODS = ["先秦", "漢", "魏晉南北朝", "隋唐五代", "宋元", "明", "清", "民國"]
GROUP = {"先秦": "早期", "漢": "早期", "魏晉南北朝": "早期", "隋唐五代": "中期", "宋元": "中期",
         "明": "晚期", "清": "晚期", "民國": "民國"}
GROUPS = ["早期", "中期", "晚期", "民國"]

# 正文 editions of the classics have no dynasty in the catalogue
DYNASTY_FIX = {"KR1a0001": "周", "KR1b0001": "周", "KR1c0001": "周", "KR1d0001": "周",
               "KR1d0052": "漢", "KR1e0001": "周", "KR1e0008": "漢", "KR1f0001": "周",
               "KR1h0001": "周", "KR1h0004": "周"}

# 經部 works the catalogue dates by the classic, not by the commentary in them
KR1_COMMENTARY = re.compile(r"注|疏|註|纂圖|解詁")
KR1_LATE = {"KR1a0002", "KR1f0003"}   # 子夏易傳, 古文孝經孔氏傳: later attributions

FRONT_BACK = re.compile(r"提要|目録|目錄|御製|御題|序|跋|識語|題詞|附録|附錄")


def catalogue():
    """kanripo id -> (title, dynasty, author)."""
    out = {}
    for f in glob.glob(f"{CAT}/KR[1-6][a-z].txt"):
        for line in open(f, encoding="utf-8"):
            m = re.match(r"^\*\*\* (KR\w+) (.*)$", line.rstrip())
            if m:
                p = m.group(2).split("-")
                out[m.group(1)] = (p[0], p[1] if len(p) > 1 else "", p[2] if len(p) > 2 else "")
    return out


def edition(path):
    m = re.search(r"#\+PROPERTY: BASEEDITION\s+(\S+)", open(path, encoding="utf-8",
                                                            errors="replace").read(3000))
    return m.group(1) if m else ""


def kanripo_works():
    """Yield dicts for every work that passes the selection rules, plus the dropped ones."""
    cat = catalogue()
    for d in SRC_DIRS:
        for kid in sorted(os.listdir(d)):
            if not re.fullmatch(r"KR[1-46]\w+", kid):
                continue
            files = sorted(glob.glob(f"{d}/{kid}/{kid}_*.txt"))
            title, dyn, author = cat.get(kid, ("", "", ""))
            dyn = DYNASTY_FIX.get(kid, dyn)
            ed = edition(files[0]) if files else ""
            period = PERIOD.get(dyn, "")
            part = kid[:3]
            why = ""
            if not files:
                why = "no files"
            elif not period:
                why = f"dynasty '{dyn}' not mapped"
            elif period == "清" and (part == "KR6" or ed != "WYG"):
                why = "清 not 文淵閣本" if part != "KR6" else "KR6 清"
            elif part == "KR1" and period not in ("先秦", "漢"):
                why = "經部 after 漢"
            elif part == "KR1" and (KR1_COMMENTARY.search(title) or kid in KR1_LATE):
                why = "經部 commentary or later forgery"
            yield {"source": "kanripo", "work": kid, "title": title, "author": author,
                   "dynasty": dyn, "period": period, "genre": "buddhist" if part == "KR6" else "secular",
                   "edition": ed, "dir": d, "files": files, "drop": why}


def is_front_back(juan, head_lines):
    if FRONT_BACK.search(juan) and not re.fullmatch(r"卷.*目[録錄]", juan):
        return True
    if any("提要" in line for line in head_lines):
        return True
    first = head_lines[0] if head_lines else ""
    return len(first) <= 20 and FRONT_BACK.search(first) is not None and "卷" not in first


def clean_file(txt, title):
    lines = [l for l in txt.split("\n") if not l.startswith("#")]
    out = []
    for raw in lines:
        l = re.sub(r"<pb:[^>]*>|¶", "", raw).rstrip()
        l = re.sub(r"\([^)]*\)", "", l)              # interlinear notes
        han_only = re.sub(f"[^{HAN}]", "", re.sub(r"&KR\d+;", "", l))
        if not han_only:
            continue
        if "欽定四庫全書" in han_only:
            continue
        if title[:2] and han_only.startswith(title[:2]) and "卷" in han_only[:len(title) + 6] \
                and len(han_only) <= 30:
            continue                                  # "<title>卷N" (+ byline)
        body = l.lstrip("　 ")
        if re.search(f"[{HAN}]　{{2,}}[{HAN}]", body) or re.search(f"[{HAN}] {{2,}}[{HAN}]", body):
            continue                                  # lists, tables of contents, bylines
        if l.startswith("　") and len(han_only) <= 12:
            continue                                  # indented headings
        l = re.sub(r"&KR\d+;|□", GAP, l)
        out.append(re.sub(f"[^{HAN}{GAP}]", "", l))
    return "".join(out)


def kanripo_runs(w):
    """Yield (file stem, gap-free run of cleaned text) for one work."""
    for f in w["files"]:
        stem = os.path.basename(f)[:-4]
        txt = open(f, encoding="utf-8", errors="replace").read()
        m = re.search(r"#\+PROPERTY: JUAN\s*(.*)", txt)
        juan = m.group(1).strip() if m else ""
        head = [re.sub(f"[^{HAN}]", "", re.sub(r"<pb:[^>]*>|\([^)]*\)", "", l))
                for l in txt.split("\n") if not l.startswith("#")]
        head = [h for h in head if h and "欽定四庫全書" not in h][:3]
        if is_front_back(juan, head):
            continue
        tm = re.search(r"#\+TITLE:\s*(.*)", txt)
        for run in clean_file(txt, (tm.group(1).strip() if tm else w["title"])).split(GAP):
            if run:
                yield stem, run


def cbeta_minguo():
    """Yield (meta dict, text) for every CBETA file labelled 民國."""
    meta_re = re.compile(r'<metadata name="(\w+)">([^<]*)</metadata>')
    for f in sorted(glob.glob(f"{CBETA}/*.xml")):
        txt = open(f, encoding="utf-8").read()
        head = txt[:txt.find("</teiHeader>")]
        meta = dict(meta_re.findall(head))
        if meta.get("dynasty") != "民國":
            continue
        body = "".join(re.findall(r"<w>([^<]*)</w>", txt[len(head):]))
        yield meta, re.sub(f"[^{HAN}]", GAP, body)
