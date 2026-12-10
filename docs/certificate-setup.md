# Certificate requests: setup guide

This guide is for whoever sets up the Microsoft 365 side of the certificate process. Allow about two hours. You need a Microsoft 365 account that can use **Microsoft Forms**, **Power Automate**, **OneDrive for Business** and **Outlook**. A shared mailbox, such as academy@…, is recommended for sending.

## How it works

1. A learner completes a course on the Academy site and clicks **Request my certificate**.
2. The site opens a Microsoft Form in a new tab. The course, brand, score, date and reference are already filled in.
3. The learner adds their name and email address, then submits the form.
4. A Power Automate flow creates a PDF certificate and emails it to the learner.

The Academy website itself stores no personal data. Responses are kept only in your Microsoft 365, which also keeps the record of certificates issued.

> **Limitation:** the score is filled in by the site, but the learner could change it on the form. Treat certificates as a record of taking part, not as verified proof of passing.

---

## Step 1: Create the form

In Microsoft Forms, create a new form called **Global Supplements Academy – Certificate request**. Add the questions below in this order. All are **Text** questions unless marked otherwise.

| # | Question | Required | Notes |
|---|----------|----------|-------|
| 1 | Full name (as it should appear on your certificate) | Yes | |
| 2 | Email address | Yes | Your certificate is sent here |
| 3 | Organisation | No | Optional |
| 4 | Course | Yes | Filled in by the site |
| 5 | Brand | Yes | Filled in by the site |
| 6 | Score | Yes | Filled in by the site |
| 7 | Date completed | Yes | Filled in by the site |
| 8 | Certificate reference | Yes | Filled in by the site |
| 9 | Would you like to receive news about our products? | No | **Choice** question with "Yes, please" and "No, thanks". Leave it optional and unanswered by default. |

**Form description.** Paste this text and have your data protection officer check it:

> We'll use your name and email address to create and email your certificate, and to keep a record of certificates issued. Your answer to the optional news question doesn't affect your certificate. See our privacy notice: https://gambleliam.github.io/Globalacademy/#/privacy

**Settings** (the **…** menu, then **Settings**):
- **Who can fill out this form:** Anyone can respond
- **Customise thank you message:** "Thanks! Your certificate will arrive by email within a few minutes. Please check your junk folder if you can't see it."
- Leave the response receipt option turned off.

## Step 2: Create the pre-filled link

1. In the form, open the **…** menu and choose **Get pre-filled URL**. Microsoft sometimes moves this option. If you can't find it, search "Microsoft Forms pre-filled URL" in Microsoft's help pages.
2. Leave questions 1, 2, 3 and 9 blank. Type these placeholders, exactly as shown, into the others:

   | Question | Type this |
   |----------|-----------|
   | Course | `__COURSE__` |
   | Brand | `__BRAND__` |
   | Score | `__SCORE__` |
   | Date completed | `__DATE__` |
   | Certificate reference | `__CERTID__` |

3. Click **Get prefilled link**, then **Copy**.
4. Paste the link into `js/data.js` in the Academy site, as the value of `certificateFormUrl`:

   ```js
   settings: {
     certificateFormUrl: "https://forms.office.com/Pages/ResponsePage.aspx?id=...&r...=__COURSE__...",
   },
   ```

   Or send the link to whoever maintains the site. The site swaps each placeholder for the learner's real details.

## Step 3: Build the Power Automate flow

Create an **Automated cloud flow** called **Academy – Email certificate**. The trigger is **Microsoft Forms – When a new response is submitted**, set to your form.

Add these actions in order:

1. **Microsoft Forms – Get response details**
   - Form Id: your form
   - Response Id: *Response Id* from the trigger

2. **Compose**, renamed to **Safe name**. This step strips characters that could inject content into the certificate. Use this **expression**, selecting the *Full name* answer where shown:
   ```
   substring(replace(replace(replace(trim(<Full name>), '<', ''), '>', ''), '&', 'and'), 0, min(80, length(replace(replace(replace(trim(<Full name>), '<', ''), '>', ''), '&', 'and'))))
   ```
   If you find that too fiddly, use `replace(replace(<Full name>, '<', ''), '>', '')` at minimum. Apply the same `replace` to Course, Brand, Score, Date and Reference when you insert them in the next step.

3. **Compose**, renamed to **Certificate HTML**
   - Open `docs/certificate-template.html` from the repository, copy all of it and paste it into **Inputs**.
   - Replace each placeholder with dynamic content:
     - `{{NAME}}` → output of **Safe name**
     - `{{COURSE}}`, `{{BRAND}}`, `{{SCORE}}`, `{{DATE}}`, `{{CERTID}}` → the matching form answers, each wrapped in the `replace` expression from step 2

4. **OneDrive for Business – Create file**
   - Folder path: `/Academy certificates/working` (create this folder first)
   - File name: *Response Id* followed by `.html`
   - File content: output of **Certificate HTML**

5. **OneDrive for Business – Convert file**
   - File: *Id* from **Create file**
   - Target type: **PDF**

6. **Office 365 Outlook – Send an email from a shared mailbox (V2)**. Use **Send an email (V2)** if you don't have a shared mailbox.
   - To: the *Email address* answer
   - Subject: `Your Global Supplements Academy certificate`
   - Body: keep it fixed and don't include any learner-entered text. For example:
     > Hello,
     >
     > Thank you for completing a Global Supplements Academy course. Your certificate is attached.
     >
     > If you didn't request this certificate, you can ignore this email.
     >
     > Global Supplements Academy
   - Attachments name: `Certificate.pdf`
   - Attachments content: *File content* from **Convert file**

7. **OneDrive for Business – Delete file**
   - File: *Id* from **Create file**. This tidies up the working HTML file.

8. **Failure alert** (recommended). Add **Send an email (V2)** to an administrator, and set it to run only if **Send an email** fails or times out (on that action, open **…** and choose **Configure run after**).

## Step 4: Test

1. Set `certificateFormUrl` in the site, complete a course, and click **Request my certificate**.
2. Check that the form opens with the course details filled in.
3. Submit it using your own email address and confirm the PDF arrives and looks right.
4. Test a name with an apostrophe or accent, such as *Siân O'Neill*.
5. Test a name containing `<b>` and confirm the tags are stripped.

**If the logo or layout looks wrong in the PDF:** OneDrive's HTML-to-PDF conversion doesn't support every web feature. The template is kept simple to reduce problems. If the embedded logo doesn't show, change its `src` to the logo's public web address, for example `https://gambleliam.github.io/Globalacademy/assets/logos/gs-logo.png`. Microsoft also offers a Word-template option, but it is a premium connector and needs an additional licence.

---

## Security and data protection checklist

- [ ] Data protection officer has approved the form description and the site's privacy notice (`#/privacy`). Fill in the retention period and contact details marked "to be confirmed".
- [ ] Retention period set for form responses and the linked Excel file. Delete old responses on a schedule.
- [ ] Form owned by a **group or shared account**, not one person, so it survives staff changes.
- [ ] Flow owned by a service account or has a co-owner.
- [ ] Emails are sent from a shared mailbox with a recognisable name.
- [ ] Name sanitising in place (step 3, part 2), and the email body contains no learner-entered text. Without this, someone could use the form to send messages to any email address from your company's mailbox.
- [ ] Marketing question is optional and not pre-selected. Marketing lists are built only from "Yes, please" answers.

**Abuse note:** anyone can submit the form with any email address, so someone could send a certificate to a person who didn't ask for one. The fixed email wording, sanitised name and "If you didn't request this certificate" line keep the risk low. If it becomes a problem, add a step to the flow that stops after a set number of submissions from the same email address in one day.
