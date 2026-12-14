# Writing courses for the Global Supplements Academy

A short guide for the technical team. You don't need any technical or website skills, just Excel.

## What you'll need

- **`content/Course template.xlsx`**: a blank workbook. Use one per course.
- **`content/courses/`**: the six existing demo courses as filled-in examples. Open one alongside the template to see how it's done.

## How a course is built

A course is a sequence of **modules**. Each module is one of:

| Module | What the learner sees | Where you write it |
|---|---|---|
| **Video** | A video with a short summary and key points | **Videos** tab, one row per video |
| **Presentation** | Click-through slides in the brand's style | **Slides** tab, one row per slide |
| **Quiz** | Multiple-choice questions with instant feedback | **Questions** tab, one row per question |

Number your modules **1, 2, 3...** in the **Module no.** column. The numbers set the order on the site. A typical course is *1 video, 2 presentation, 3 quiz*, but any mix works, such as two videos before a quiz. A course needs **at least one quiz** to issue certificates.

## Filling in the workbook

1. **Save a copy** of the template and name it after the course, for example `naf-hoof-care.xlsx`.
2. **Course tab:** fill in the details. Hover over cells for help. Two fields need care:
   - **Course ID**: a short code such as `naf-hoof-care`. Never change it once the course is live, because learners' progress is linked to it.
   - **Approved by / date**: record who signed off the content.
3. **Videos tab:** one row per video. Paste the video link (see *Videos* below). Add up to five short key points.
4. **Slides tab:** one row per slide.
   - Put the **presentation title** on the first slide's row only.
   - Every slide needs a **heading**. Add main text, up to six bullets, and optionally one big **key stat**, such as *60%* with a short label.
   - Don't add a title slide; the site creates one automatically.
5. **Questions tab:** one row per question.
   - Put the **quiz title** on the first question's row only.
   - Give 2–4 answers (A–D), the **correct letter** and a one-line **explanation**. Learners see the explanation after answering, so make it teach something.
   - Aim for 5–10 questions. The pass mark, usually 80%, is on the Course tab.

**Don't** rename, delete or reorder the tabs or column headings, or the site can't read the workbook.

## Writing tips

- **Keep it short.** Slides are read on phones. Aim for a heading plus 3–5 short bullets, or around 40 words of text.
- **One idea per slide** and **one fact per quiz question.**
- **Make wrong answers plausible**, so the quiz actually tests understanding.
- **Every product claim and statistic must be approved** before the course goes live, and you should be able to name the source for every statistic.
- Use **UK English**, and write as the brand would speak: NAF is expert and refined, NVC is warm and playful, NutriLabs is clinical and professional.

## Videos

- **Format:** MP4, 1920×1080 (landscape 16:9), ideally **2–8 minutes**.
- **Captions:** always add them, for accessibility and for people watching with the sound off.
- **Where to put them:** upload to **Vimeo** (recommended: no ads, and you can restrict playback to the Academy site) or **YouTube** (set to *Unlisted*). Paste the video's link into the workbook. Upload captions to Vimeo or YouTube too.
- **Don't** email large video files, or use SharePoint or Stream links. Learners outside the company can't play those.
- **No video ready yet?** Leave the link blank. The site shows a placeholder until you add one.

## Pictures: pack shots, illustrations and charts

Pictures make courses much easier to follow. You can add them in two places.

**On a slide.** Put the picture's file name in the **Slide image file** column of the Slides tab, for example `mobility.jpg`. The site lays it out for you:

- **Picture plus text:** the picture sits beside the text. Pack shots, illustrations and diagrams work well like this.
- **Wide picture plus text**, such as a feeding chart: the picture goes underneath the text.
- **Picture with no text:** the picture fills the slide. Use this for a whole slide exported from PowerPoint (**File → Export → PNG**, 16:9) or for a large product line-up.

Fill in **Image description** to say what the picture shows, for people using screen readers. For a chart, give the information in it, for example "Feeding chart: up to 10kg, 1 chew; 11–20kg, 2 chews…". If you leave it blank, the slide heading is used.

**On the course card.** Put a file name in **Cover image** on the Course tab. Cut-outs on a transparent background (PNG or WebP) sit on the brand colour. Wide photos (JPG) fill the card.

Picture tips:

- Use PNG, JPG, WebP or SVG. Keep each file under about 300KB. Photos around 1200 pixels wide are plenty.
- Pack shots, feeding charts and illustrations from approved brand materials are ideal. Make sure anything on a pack or chart is approved wording.
- Send the picture files with the workbook.

## Sending it in

Email the workbook, plus any pictures, to the site maintainer. They run an automatic check that catches common mistakes, such as a missing correct answer or a gap in module numbers. If anything needs fixing, you'll get a list pointing to the exact tab and row, for example:

> *Questions row 4: the correct answer is D but answer D is empty*

You'll see a preview of the course before it goes live. To change a live course, edit the same workbook and send it again.

---

## For the site maintainer

1. Save the workbook in `content/courses/`. Put any pictures or caption files in `assets/courses/<course-id>/`.
2. Run the check, then the build:
   ```bash
   python3 tools/build_content.py --check
   python3 tools/build_content.py
   ```
   The build writes `js/courses.js` and writes nothing if any workbook has errors. Warnings, such as no sign-off recorded or no video link yet, don't block it. Pass them back to the author.
3. Preview locally (`python3 -m http.server 8000`), commit the workbook and `js/courses.js` together, and open a pull request for approval. Merging publishes the change.
4. To regenerate the blank template, run `python3 tools/make_template.py`.

**Privacy:** YouTube and Vimeo players can set their own cookies. The site uses YouTube's privacy-enhanced player and Vimeo's "do not track" setting. Make sure the privacy notice (`#/privacy`) names whichever service you use.
