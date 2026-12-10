# Global Supplements Academy — proof of concept

A static demo site for product learning across the Global Supplements brands: **NAF**, **Natural VetCare (NVC)** and **NutriLabs**.

## Features
- Home page and a themed learning hub for each brand, styled after that brand's own website
- Courses made of **video lessons**, **click-through presentations** and **multiple-choice quizzes** (instant feedback, explanations, 80% pass mark)
- Progress tracking and a "My learning" dashboard, with no logins. Progress is saved only in the visitor's browser.
- **Certificates by email:** after finishing a course, the learner fills in a Microsoft Form, and a Power Automate flow emails them a PDF certificate. The website itself stores no personal data. See [docs/certificate-setup.md](docs/certificate-setup.md).
- Works on mobile and desktop; no build step and no server code

## Run it locally
```bash
python3 -m http.server 8000
```
Then open http://localhost:8000.

## Edit content
Course content is written in Excel, with one workbook per course, in `content/courses/`. Start from `content/Course template.xlsx`. The guide for content authors and the steps for the site maintainer are in [docs/content-guide.md](docs/content-guide.md).

```bash
python3 tools/build_content.py --check   # check every workbook
python3 tools/build_content.py           # rebuild js/courses.js
```

Don't edit `js/courses.js` by hand. The build regenerates it from the workbooks. Brand details and site settings are in `js/data.js`.

## Certificate requests
Set `settings.certificateFormUrl` in `js/data.js` to the Microsoft Forms pre-filled link. Until it is set, the **Request my certificate** button shows a demo message. The full setup guide for the form and flow is in [docs/certificate-setup.md](docs/certificate-setup.md), and the certificate template is [docs/certificate-template.html](docs/certificate-template.html).

## Notes for the proof of concept
- The privacy notice at `#/privacy` is a draft. It has placeholders for the retention period and contact details, which need data protection officer sign-off.
- The course copy is illustrative and needs a technical and regulatory review before real use.
- To host it, any static host works, such as GitHub Pages, Netlify or Azure Static Web Apps.
