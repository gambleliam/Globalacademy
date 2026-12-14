#!/usr/bin/env python3
"""Build js/courses.js from the course workbooks in content/courses/.

    python3 tools/build_content.py           # check workbooks and build
    python3 tools/build_content.py --check   # check only, write nothing

Nothing is written if any workbook has errors. Each error names the file,
tab and row, so it can be passed back to the content author.
"""
import datetime as dt
import json
import re
import struct
import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent.parent
COURSES_DIR = ROOT / "content" / "courses"
OUT = ROOT / "js" / "courses.js"
ASSETS = ROOT / "assets" / "courses"

BRANDS = {"naf": "naf", "nvc": "nvc", "nutrilabs": "nutrilabs", "natural vetcare": "nvc", "naf equine": "naf"}
LEVELS = {"foundation", "intermediate", "professional"}
ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


class Problems:
    def __init__(self):
        self.errors, self.warnings = [], []

    def err(self, where, msg):
        self.errors.append(f"{where}: {msg}")

    def warn(self, where, msg):
        self.warnings.append(f"{where}: {msg}")


def text(v):
    """Cell value as clean text. Handles numbers and Excel's automatic time conversion."""
    if v is None:
        return ""
    if isinstance(v, float) and v.is_integer():
        v = int(v)
    if isinstance(v, (dt.time, dt.datetime)):
        # Excel reads "6:40" as 6 hours 40 minutes; treat it as m:ss.
        return f"{v.hour}:{v.minute:02d}" if not v.second else f"{v.hour * 60 + v.minute}:{v.second:02d}"
    return re.sub(r"\s+", " ", str(v)).strip()


IMG_RE = re.compile(r"\.(png|jpe?g|webp|svg)$", re.I)


def image_ratio(path):
    """Width / height of a PNG, JPEG, WebP or SVG file (no extra libraries needed).
    The site uses it to lay out slides: wide images such as charts go under the
    text, others sit beside it. Returns None if the size can't be read."""
    try:
        data = path.read_bytes()
        if data[:8] == b"\x89PNG\r\n\x1a\n":
            w, h = struct.unpack(">II", data[16:24])
        elif data[:2] == b"\xff\xd8":
            i = 2
            while i < len(data):
                if data[i] != 0xFF:
                    i += 1
                    continue
                marker = data[i + 1]
                if marker in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                    h, w = struct.unpack(">HH", data[i + 5:i + 9])
                    break
                i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
            else:
                return None
        elif data[:4] == b"RIFF" and data[8:12] == b"WEBP":
            kind = data[12:16]
            if kind == b"VP8X":
                w = 1 + int.from_bytes(data[24:27], "little")
                h = 1 + int.from_bytes(data[27:30], "little")
            elif kind == b"VP8L":
                b = int.from_bytes(data[21:25], "little")
                w, h = (b & 0x3FFF) + 1, ((b >> 14) & 0x3FFF) + 1
            else:
                w, h = struct.unpack("<HH", data[26:30])
                w, h = w & 0x3FFF, h & 0x3FFF
        else:
            m = re.search(rb'viewBox="\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)', data[:2000])
            if not m:
                return None
            w, h = float(m.group(1)), float(m.group(2))
        return round(w / h, 2) if h else None
    except (OSError, struct.error, IndexError, ValueError):
        return None


def rows(ws, ncols):
    """Yield (excel_row_number, [values]) for non-empty rows below the header."""
    for r in range(2, ws.max_row + 1):
        vals = [text(ws.cell(row=r, column=c).value) for c in range(1, ncols + 1)]
        if any(vals):
            yield r, vals


def as_int(s):
    try:
        return int(float(s))
    except (TypeError, ValueError):
        return None


def parse_video(url):
    """Return the player fields for a YouTube, Vimeo or .mp4 link (or {} if unrecognised)."""
    if not url:
        return {}
    u = urlparse(url if "://" in url else "https://" + url)
    host = (u.hostname or "").lower().removeprefix("www.").removeprefix("m.")
    parts = [p for p in u.path.split("/") if p]
    if host in ("youtube.com", "youtube-nocookie.com"):
        vid = parse_qs(u.query).get("v", [None])[0]
        if not vid and parts and parts[0] in ("embed", "shorts", "live", "v"):
            vid = parts[1] if len(parts) > 1 else None
        return {"youtubeId": vid} if vid else {}
    if host == "youtu.be" and parts:
        return {"youtubeId": parts[0]}
    if host in ("vimeo.com", "player.vimeo.com"):
        nums = [p for p in parts if p.isdigit()]
        if not nums:
            return {}
        out = {"vimeoId": nums[0]}
        h = parse_qs(u.query).get("h", [None])[0]
        after = parts[parts.index(nums[0]) + 1:] if nums[0] in parts else []
        if not h and after and re.fullmatch(r"[0-9a-f]{6,}", after[0]):
            h = after[0]  # unlisted link: vimeo.com/123456/abcdef1234
        if h:
            out["vimeoHash"] = h
        return out
    if u.scheme == "https" and u.path.lower().endswith(".mp4"):
        return {"src": url}
    return {}


def read_course(path, P):
    name = path.name
    try:
        wb = load_workbook(path, data_only=True)
    except Exception as e:  # noqa: BLE001
        P.err(name, f"could not open workbook ({e})")
        return None
    for tab in ("Course", "Videos", "Slides", "Questions"):
        if tab not in wb.sheetnames:
            P.err(name, f"missing the '{tab}' tab - start from the course template")
            return None

    # --- Course tab
    fields = {}
    for r in range(2, wb["Course"].max_row + 1):
        k = text(wb["Course"].cell(row=r, column=1).value)
        if k:
            fields[k] = text(wb["Course"].cell(row=r, column=2).value)
    where = f"{name} > Course"
    cid = fields.get("Course ID", "")
    if not ID_RE.match(cid):
        P.err(where, f"Course ID '{cid}' must be lower-case letters, numbers and hyphens, e.g. naf-joints")
    brand = BRANDS.get(fields.get("Brand", "").lower())
    if not brand:
        P.err(where, f"Brand '{fields.get('Brand', '')}' must be NAF, NVC or NutriLabs")
    for f in ("Course title", "Summary", "Audience"):
        if not fields.get(f):
            P.err(where, f"'{f}' is required")
    level = fields.get("Level", "")
    if level.lower() not in LEVELS:
        P.err(where, f"Level '{level}' must be Foundation, Intermediate or Professional")
    minutes = as_int(fields.get("Length (minutes)"))
    if not minutes or minutes <= 0:
        P.err(where, "'Length (minutes)' must be a whole number, e.g. 25")
    pm_raw = fields.get("Pass mark (%)", "80").replace("%", "") or "80"
    try:
        pm = float(pm_raw)
        pm = pm / 100 if pm > 1 else pm  # accepts 80, 80% or 0.8
        if not 0 < pm <= 1:
            raise ValueError
    except ValueError:
        P.err(where, f"'Pass mark (%)' '{pm_raw}' must be a number between 1 and 100")
        pm = 0.8
    order = as_int(fields.get("Display order")) or 999
    cover = fields.get("Cover image", "")
    if cover:
        if not IMG_RE.search(cover):
            P.err(where, f"cover image '{cover}' must be a .png, .jpg, .webp or .svg file")
        elif not (ASSETS / cid / cover).is_file():
            P.err(where, f"cover image '{cover}' not found in assets/courses/{cid}/")
    if not fields.get("Approved by / date"):
        P.warn(where, "no sign-off recorded in 'Approved by / date'")

    modules = {}  # module no. -> (type, data, first row ref)

    def claim(n, mtype, ref):
        if n is None or n < 1:
            P.err(ref, "'Module no.' must be a whole number from 1")
            return None
        if n in modules and modules[n][0] != mtype:
            P.err(ref, f"module {n} is already used by a {modules[n][0]} ({modules[n][2]}). Each module number is one video, presentation or quiz")
            return None
        return n

    # --- Videos
    for r, v in rows(wb["Videos"], 11):
        ref = f"{name} > Videos row {r}"
        n = claim(as_int(v[0]), "video", ref)
        if n is None:
            continue
        if n in modules:
            P.err(ref, f"module {n} has more than one video row. Give each video its own module number")
            continue
        if not v[1]:
            P.err(ref, "'Video title' is required")
        dur = v[2]
        if dur and not re.fullmatch(r"\d{1,3}:[0-5]\d", dur):
            P.err(ref, f"Duration '{dur}' must look like 6:40")
        player = parse_video(v[3])
        if v[3] and not player:
            P.err(ref, f"Video link '{v[3]}' isn't a YouTube, Vimeo or https .mp4 link")
        if not v[3]:
            P.warn(ref, "no video link yet - the demo placeholder will be shown")
        m = {"type": "video", "title": v[1], "duration": dur or "0:00", "url": v[3], "summary": v[4],
             "keyPoints": [k for k in v[5:10] if k]}
        m.update(player)
        if v[10]:
            if "src" not in player:
                P.warn(ref, "captions file is only used with .mp4 links - upload captions to YouTube/Vimeo instead")
            else:
                m["captions"] = f"assets/courses/{cid}/{v[10]}"
                if not (ASSETS / cid / v[10]).is_file():
                    P.err(ref, f"captions file '{v[10]}' not found in assets/courses/{cid}/")
        modules[n] = ("video", m, ref)

    # --- Slides
    decks = {}
    for r, v in rows(wb["Slides"], 15):
        ref = f"{name} > Slides row {r}"
        n = claim(as_int(v[0]), "presentation", ref)
        if n is None:
            continue
        d = decks.setdefault(n, {"type": "presentation", "title": "", "slides": [], "ref": ref})
        modules[n] = ("presentation", d, d["ref"])
        if v[1] and not d["title"]:
            d["title"] = v[1]
        s = {"no": as_int(v[2]) or len(d["slides"]) + 1, "heading": v[3]}
        if not v[3]:
            P.err(ref, "'Heading' is required")
        if v[4]:
            s["body"] = v[4]
            if len(v[4].split()) > 60:
                P.warn(ref, "main text is over 60 words - consider shortening for phone screens")
        bullets = [b for b in v[5:11] if b]
        if bullets:
            s["bullets"] = bullets
        if v[11] or v[12]:
            if not (v[11] and v[12]):
                P.err(ref, "'Key stat value' and 'Key stat label' must be used together")
            s["stat"] = {"value": v[11], "label": v[12]}
        if v[13]:
            s["image"] = f"assets/courses/{cid}/{v[13]}"
            if v[14]:
                s["alt"] = v[14]
            if not IMG_RE.search(v[13]):
                P.err(ref, f"slide image '{v[13]}' must be a .png, .jpg, .webp or .svg file")
            elif not (ASSETS / cid / v[13]).is_file():
                P.err(ref, f"slide image '{v[13]}' not found in assets/courses/{cid}/")
            else:
                ratio = image_ratio(ASSETS / cid / v[13])
                if ratio:
                    s["ratio"] = ratio
        if not (v[4] or bullets or v[13]):
            P.warn(ref, "slide has a heading only")
        d["slides"].append(s)
    for n, d in decks.items():
        if not d["title"]:
            P.err(d["ref"], f"presentation {n} has no 'Presentation title'")
        nos = [s["no"] for s in d["slides"]]
        if len(set(nos)) != len(nos):
            P.err(d["ref"], f"presentation {n} has duplicate slide numbers")
        d["slides"].sort(key=lambda s: s["no"])
        for s in d["slides"]:
            del s["no"]
        del d["ref"]

    # --- Questions
    quizzes = {}
    for r, v in rows(wb["Questions"], 10):
        ref = f"{name} > Questions row {r}"
        n = claim(as_int(v[0]), "quiz", ref)
        if n is None:
            continue
        qz = quizzes.setdefault(n, {"type": "quiz", "title": "", "passMark": pm, "questions": [], "ref": ref})
        modules[n] = ("quiz", qz, qz["ref"])
        if v[1] and not qz["title"]:
            qz["title"] = v[1]
        opts = v[4:8]
        if not v[3]:
            P.err(ref, "'Question' is required")
        if not (opts[0] and opts[1]):
            P.err(ref, "answers A and B are required")
        if "" in opts and any(opts[opts.index(""):]):
            P.err(ref, "answers must be filled in order (don't skip from B to D)")
        letter = v[8].upper()
        if letter not in ("A", "B", "C", "D"):
            P.err(ref, f"'Correct answer' '{v[8]}' must be A, B, C or D")
        elif not opts["ABCD".index(letter)]:
            P.err(ref, f"the correct answer is {letter} but answer {letter} is empty")
        if not v[9]:
            P.warn(ref, "no explanation - learners won't see why the answer is right")
        qz["questions"].append({"no": as_int(v[2]) or len(qz["questions"]) + 1, "q": v[3],
                                "options": [o for o in opts if o],
                                "answer": "ABCD".index(letter) if letter in ("A", "B", "C", "D") else 0,
                                "explain": v[9]})
    for n, qz in quizzes.items():
        if not qz["title"]:
            P.err(qz["ref"], f"quiz {n} has no 'Quiz title'")
        if len(qz["questions"]) < 3:
            P.warn(qz["ref"], f"quiz {n} has only {len(qz['questions'])} question(s)")
        qz["questions"].sort(key=lambda q: q["no"])
        for q in qz["questions"]:
            del q["no"]
        del qz["ref"]

    # --- Assemble
    if not modules:
        P.err(name, "no modules - add at least one row to Videos, Slides or Questions")
        return None
    nums = sorted(modules)
    if nums != list(range(1, len(nums) + 1)):
        P.err(name, f"module numbers must run 1, 2, 3... without gaps (found {', '.join(map(str, nums))})")
    if not quizzes:
        P.warn(name, "no quiz - learners won't be able to request a certificate for this course")

    return {
        "id": cid, "brand": brand, "title": fields.get("Course title", ""), "level": level.title(),
        "minutes": minutes, "audience": fields.get("Audience", ""), "summary": fields.get("Summary", ""),
        "order": order,
        **({"cover": f"assets/courses/{cid}/{cover}"} if cover else {}),
        "modules": [dict(modules[n][1], id=f"m{n}") for n in nums],
    }


def main():
    check_only = "--check" in sys.argv
    P = Problems()
    files = sorted(p for p in COURSES_DIR.glob("*.xlsx") if not p.name.startswith("~$"))
    if not files:
        print(f"No workbooks found in {COURSES_DIR.relative_to(ROOT)}/")
        return 1
    courses = [c for c in (read_course(f, P) for f in files) if c]

    seen = {}
    for c in courses:
        if c["id"] in seen:
            P.err(c["id"], f"Course ID used by more than one workbook ({seen[c['id']]})")
        seen[c["id"]] = c["title"]

    for w in P.warnings:
        print("  warning:", w)
    for e in P.errors:
        print("  ERROR:  ", e)
    if P.errors:
        print(f"\n{len(P.errors)} error(s). Nothing was written. Fix the workbook(s) and run again.")
        return 1

    order = {"naf": 0, "nvc": 1, "nutrilabs": 2}
    courses.sort(key=lambda c: (order[c["brand"]], c["order"], c["title"]))
    for c in courses:
        del c["order"]
        mods = c["modules"]
        print(f"  ok  {c['id']:<16} {len(mods)} modules "
              f"({', '.join(m['type'] for m in mods)}), "
              f"{sum(len(m.get('questions', [])) for m in mods)} questions")
    if check_only:
        print(f"\nChecked {len(courses)} course(s). No errors. (--check: nothing written)")
        return 0

    body = json.dumps(courses, ensure_ascii=False, indent=2)
    OUT.write_text(
        "/* Generated by tools/build_content.py from content/courses/*.xlsx.\n"
        "   Do not edit by hand: change the workbook and run the build again. */\n"
        f"window.ACADEMY.courses = {body};\n",
        encoding="utf-8",
    )
    print(f"\nWrote {OUT.relative_to(ROOT)} with {len(courses)} course(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
