#!/usr/bin/env python3
"""Create the blank Academy course workbook (content/Course template.xlsx).

Also used by maintainers to write a course dict back out as a workbook
(write_course), so existing courses can be edited in Excel.

    python3 tools/make_template.py
"""
from pathlib import Path

from openpyxl import Workbook
from openpyxl.comments import Comment
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "content" / "Course template.xlsx"

BRANDS = {"naf": "NAF", "nvc": "NVC", "nutrilabs": "NutriLabs"}
LEVELS = ["Foundation", "Intermediate", "Professional"]

NAVY = "2B2F86"
HEAD_FONT = Font(bold=True, color="FFFFFF")
HEAD_FILL = PatternFill("solid", fgColor=NAVY)
LABEL_FILL = PatternFill("solid", fgColor="EEF1FB")
INPUT_FILL = PatternFill("solid", fgColor="FFFFFF")
THIN = Side(style="thin", color="D5D8EA")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")
TEXT = "@"  # Excel "Text" format: stops 6:40 turning into a time

# Sheet layouts: (header, width, help comment)
VIDEO_COLS = [
    ("Module no.", 11, "Position of this module in the course (1, 2, 3...). Numbers are shared across the Videos, Slides and Questions tabs."),
    ("Video title", 32, None),
    ("Duration (m:ss)", 14, "For example 6:40"),
    ("Video link", 40, "Paste the YouTube or Vimeo link (unlisted is fine), or a link to an .mp4 file. Leave blank to show the demo placeholder."),
    ("Summary", 50, "One or two sentences shown under the video."),
    ("Key point 1", 36, "Up to five short takeaways."),
    ("Key point 2", 36, None),
    ("Key point 3", 36, None),
    ("Key point 4", 36, None),
    ("Key point 5", 36, None),
    ("Captions file (.vtt)", 22, "Only needed for .mp4 links. For YouTube/Vimeo, upload captions there instead."),
]
SLIDE_COLS = [
    ("Module no.", 11, "Position of this presentation in the course. Every slide of the same presentation uses the same number."),
    ("Presentation title", 30, "Only needed on the first slide's row."),
    ("Slide no.", 9, "1, 2, 3... The title slide is added automatically, so start with your first content slide."),
    ("Heading", 34, "Required. Keep it short."),
    ("Main text", 50, "Optional paragraph. Around 40 words maximum."),
    ("Bullet 1", 30, "Optional. Up to six bullets, each a short line."),
    ("Bullet 2", 30, None),
    ("Bullet 3", 30, None),
    ("Bullet 4", 30, None),
    ("Bullet 5", 30, None),
    ("Bullet 6", 30, None),
    ("Key stat value", 14, "Optional large number, for example 60% or 16 hrs."),
    ("Key stat label", 34, "What the number means. Must be referenceable - include the source in your notes."),
    ("Slide image file", 24, "Optional. File name of an image saved in assets/courses/<course id>/ (PNG, JPG, WebP or SVG). With text, the image sits beside the text (or above it, if it's a wide image such as a feeding chart). On its own, it fills the slide."),
    ("Image description", 34, "Optional. Describes the image for screen readers, e.g. what a chart shows. If blank, the heading is used."),
]
QUESTION_COLS = [
    ("Module no.", 11, "Position of this quiz in the course. Every question in the same quiz uses the same number."),
    ("Quiz title", 30, "Only needed on the first question's row."),
    ("Question no.", 11, None),
    ("Question", 50, "Required."),
    ("Answer A", 28, "At least two answers (A and B). C and D are optional."),
    ("Answer B", 28, None),
    ("Answer C", 28, None),
    ("Answer D", 28, None),
    ("Correct answer", 10, "A, B, C or D."),
    ("Explanation", 50, "Shown after the learner answers. One sentence on why the answer is right."),
]
COURSE_FIELDS = [
    ("Course ID", "Short unique code using lower-case letters, numbers and hyphens, e.g. naf-joints. Don't change it once the course is live: learners' progress is linked to it."),
    ("Brand", "Choose NAF, NVC or NutriLabs."),
    ("Course title", "Shown on course cards and certificates."),
    ("Level", "Foundation, Intermediate or Professional."),
    ("Length (minutes)", "Approximate total time to complete, e.g. 25."),
    ("Audience", "Who the course is for, e.g. Retail staff, riders & yard managers."),
    ("Summary", "One or two sentences shown on the course card."),
    ("Pass mark (%)", "Quiz pass mark. Usually 80."),
    ("Display order", "Optional number. Lower numbers appear first within the brand."),
    ("Cover image", "Optional. File name of the picture for the course card, saved in assets/courses/<course id>/. Cut-outs with a transparent background, or wide photos, work best."),
    ("Content owner", "Name of the person responsible for this course. Not shown on the site."),
    ("Approved by / date", "Technical or regulatory sign-off. Not shown on the site."),
]

START_HERE = [
    ("Global Supplements Academy - course workbook", "title"),
    ("One workbook = one course. Fill in the tabs, then send the workbook (and any slide images) to the site maintainer.", None),
    ("", None),
    ("1. Course tab", "h"),
    ("Basic details about the course. Hover over a cell's note for help.", None),
    ("2. Videos, Slides and Questions tabs", "h"),
    ("A course is a sequence of modules. Give each module a number (1, 2, 3...) in the 'Module no.' column. The number decides the order on the site, so the course can be e.g. 1 video, 2 presentation, 3 quiz, or any other mix.", None),
    ("- Videos: one row per video.", None),
    ("- Slides: one row per slide. All slides of one presentation share the same module number.", None),
    ("- Questions: one row per question. All questions of one quiz share the same module number.", None),
    ("A course needs at least one quiz to issue a certificate.", None),
    ("", None),
    ("Tips", "h"),
    ("- Leave tabs you don't need empty. Don't rename, reorder or delete tabs or column headings.", None),
    ("- Write in UK English. Keep slide text short - the slides are viewed on phones too.", None),
    ("- Every product claim and statistic must be approved before the course goes live. Record sign-off on the Course tab.", None),
    ("- Videos: upload to YouTube or Vimeo (unlisted) and paste the link. MP4, 1920x1080, ideally 2-8 minutes, with captions.", None),
    ("- Images: pack shots, illustrations and charts can go on any slide (Slide image file column), and the course card can have a cover picture (Course tab). Send the image files with the workbook. Whole PowerPoint slides can be exported as PNG (File > Export) and used on their own.", None),
    ("", None),
    ("The full guide is in docs/content-guide.md in the website repository.", None),
]


def _header(ws, cols):
    for i, (name, width, note) in enumerate(cols, start=1):
        c = ws.cell(row=1, column=i, value=name)
        c.font, c.fill, c.alignment, c.border = HEAD_FONT, HEAD_FILL, WRAP, BOX
        if note:
            c.comment = Comment(note, "Academy")
        ws.column_dimensions[c.column_letter].width = width
    ws.freeze_panes = "A2"
    ws.row_dimensions[1].height = 32


def _format_rows(ws, ncols, nrows):
    for r in range(2, nrows + 2):
        for col in range(1, ncols + 1):
            cell = ws.cell(row=r, column=col)
            cell.alignment, cell.border, cell.number_format = WRAP, BOX, TEXT


def _list_validation(ws, rng, values, prompt):
    dv = DataValidation(type="list", formula1='"' + ",".join(values) + '"', allow_blank=True,
                        showErrorMessage=True, errorTitle="Not allowed", error=prompt)
    dv.add(rng)
    ws.add_data_validation(dv)


def build_workbook(course=None):
    """Return a Workbook. With course=None it is blank; otherwise it is filled in."""
    wb = Workbook()

    ws = wb.active
    ws.title = "Start here"
    ws.column_dimensions["A"].width = 110
    for i, (text, style) in enumerate(START_HERE, start=1):
        c = ws.cell(row=i, column=1, value=text)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        if style == "title":
            c.font = Font(bold=True, size=16, color=NAVY)
        elif style == "h":
            c.font = Font(bold=True, size=12, color=NAVY)

    # Course tab
    wc = wb.create_sheet("Course")
    for i, (h, w) in enumerate([("Field", 22), ("Value", 60), ("Help", 70)], start=1):
        c = wc.cell(row=1, column=i, value=h)
        c.font, c.fill, c.border = HEAD_FONT, HEAD_FILL, BOX
        wc.column_dimensions[c.column_letter].width = w
    for r, (field, help_text) in enumerate(COURSE_FIELDS, start=2):
        a = wc.cell(row=r, column=1, value=field)
        a.font, a.fill, a.border, a.alignment = Font(bold=True), LABEL_FILL, BOX, WRAP
        b = wc.cell(row=r, column=2)
        b.fill, b.border, b.alignment, b.number_format = INPUT_FILL, BOX, WRAP, TEXT
        h = wc.cell(row=r, column=3, value=help_text)
        h.font, h.alignment = Font(italic=True, color="5D6275"), WRAP
    wc.freeze_panes = "A2"
    _list_validation(wc, "B3", list(BRANDS.values()), "Choose NAF, NVC or NutriLabs.")
    _list_validation(wc, "B5", LEVELS, "Choose Foundation, Intermediate or Professional.")

    # Module tabs
    wv = wb.create_sheet("Videos")
    _header(wv, VIDEO_COLS)
    _format_rows(wv, len(VIDEO_COLS), 20)
    ws_ = wb.create_sheet("Slides")
    _header(ws_, SLIDE_COLS)
    _format_rows(ws_, len(SLIDE_COLS), 60)
    wq = wb.create_sheet("Questions")
    _header(wq, QUESTION_COLS)
    _format_rows(wq, len(QUESTION_COLS), 60)
    _list_validation(wq, "I2:I500", ["A", "B", "C", "D"], "Enter A, B, C or D.")

    if course:
        _fill(wb, course)
    wb.active = 0
    return wb


def _fill(wb, c):
    vals = {
        "Course ID": c["id"],
        "Brand": BRANDS[c["brand"]],
        "Course title": c["title"],
        "Level": c.get("level", ""),
        "Length (minutes)": str(c.get("minutes", "")),
        "Audience": c.get("audience", ""),
        "Summary": c.get("summary", ""),
        "Pass mark (%)": str(round(next((m["passMark"] for m in c["modules"] if m["type"] == "quiz"), 0.8) * 100)),
        "Display order": str(c.get("order", "")),
        "Cover image": c.get("cover", "").split("/")[-1],
    }
    wc = wb["Course"]
    for r in range(2, wc.max_row + 1):
        key = wc.cell(row=r, column=1).value
        if key in vals:
            wc.cell(row=r, column=2, value=vals[key])

    vr = sr = qr = 2
    for n, m in enumerate(c["modules"], start=1):
        if m["type"] == "video":
            kp = (m.get("keyPoints") or []) + [""] * 5
            row = [str(n), m["title"], m.get("duration", ""), m.get("url", ""), m.get("summary", "")] + kp[:5] + [m.get("captions", "")]
            for col, v in enumerate(row, start=1):
                wb["Videos"].cell(row=vr, column=col, value=v or None)
            vr += 1
        elif m["type"] == "presentation":
            for s_i, s in enumerate(m["slides"], start=1):
                bl = (s.get("bullets") or []) + [""] * 6
                st = s.get("stat") or {}
                row = [str(n), m["title"] if s_i == 1 else "", str(s_i), s.get("heading", ""), s.get("body", "")] + bl[:6] + [st.get("value", ""), st.get("label", ""), s.get("image", "").split("/")[-1], s.get("alt", "")]
                for col, v in enumerate(row, start=1):
                    wb["Slides"].cell(row=sr, column=col, value=v or None)
                sr += 1
        elif m["type"] == "quiz":
            for q_i, q in enumerate(m["questions"], start=1):
                opts = q["options"] + [""] * 4
                row = [str(n), m["title"] if q_i == 1 else "", str(q_i), q["q"]] + opts[:4] + ["ABCD"[q["answer"]], q.get("explain", "")]
                for col, v in enumerate(row, start=1):
                    wb["Questions"].cell(row=qr, column=col, value=v or None)
                qr += 1


def write_course(course, path):
    build_workbook(course).save(path)


if __name__ == "__main__":
    TEMPLATE.parent.mkdir(parents=True, exist_ok=True)
    build_workbook().save(TEMPLATE)
    print(f"Wrote {TEMPLATE.relative_to(ROOT)}")
