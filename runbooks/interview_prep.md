# Interview prep

Trigger: only when the owner types "Prep me for the [company] interview" in the chat, or when the
owner's own "Interview prep (webhook)" task is called with the company name. Never start it on
your own, from a status in the sheet, or from any task that runs on a timer.

1. Read `job_apply!A2:H` to find the row R (match the company; ask if two rows match, or, when
   nobody is there to answer, take the most recent matching row whose status is
   `Prepare Interview`).
1b. **Gate: all three must be true, otherwise do nothing.** Read `job_apply!C{R}` and
   `job_apply!AR{R}:AS{R}`:
   - status (C) is exactly `Prepare Interview`;
   - `ai_presentation_folder` (AR) is empty;
   - `ai_interview_data` (AS) is empty.
   If one is false, stop: write nothing, create nothing, and report which condition failed (for
   example "already prepared: the folder and interview data exist"). Never overwrite an
   existing prep.
1c. Read `job_apply!G{R}:N{R}` (title, company, links, description), `AF{R}` (CV link) and `AV{R}`
   (company website). Read the CV document as text.
2. Research the company (web search if you have it; say so if you could not).
3. Write to `job_apply!AP{R}` one plain-text cell, easy to read, no `**`, no comments about your
   own process, never naming the client companies the owner has worked for:
   - what the company does, its values, and why work for them (bullets);
   - a day in the life of this role there (morning, mid-day, afternoon, late afternoon);
   - one STAR story about an obstacle with a customer or stakeholder;
   - one STAR story about a technical obstacle (systems, migration, data or tools);
   - questions to ask at the end.
   Aim it at the interviewer: the line manager of this role. Keep stories consistent with the CV.
4. Write to `AQ{R}` a brief for a slide deck, "a day in my work as [job title]", slide by slide,
   showing the techniques the job description asks for.
5. Create a Drive folder named after the company inside `interview_folder_id` (from
   `claude_config`); write its link to `AR{R}`.
5b. **STAR sheet (a document in that folder).** The owner's own examples are the model:
   `star_example_doc_id_1` and `star_example_doc_id_2` in `claude_config` (read both as text), and
   `star_extra_story` (extra real examples the owner wants used).
   a. **Analyse the examples first**: the order of sections, how each question is labelled, the
      "Say first" one-liners, how S / T / A / R lines open, the prep notes, the length of answers,
      and the voice (first person, spoken, plain, short sentences, concrete, honest about gaps).
   b. **Research hard** (web search if you have it; say so if you could not): the company (what
      it does, size, recent news and results, values, how it uses data and technology), the tools
      and methods the job description names, what this job title really does day to day, and what
      a line manager of this role cares about and is likely to ask. Assume the interviewer is the
      line manager unless the owner named someone else.
   c. **Write the new sheet** for this job, from the job row (G:N and AU:BU), the new CV (`AF`)
      and your research. Same structure and same style as the examples:
      - title `{COMPANY} INTERVIEW CRIB SHEET`; a line with job title, date and time, channel; a
        line with the panel and format. Take these from what the owner or the webhook gave; where unknown write `[to fill]`, never invent a name, date or link;
      - numbered sections like the examples: warm-up questions (intro yourself, why this company,
        why this role, what the company does), then the themes that matter most for this job in
        order of priority, the tools the job description names, ways of working, the role's gaps
        (bridge them honestly), questions to ask matched to the interviewer, final reminders;
      - keep the owner's real stories and numbers from the examples and the CV, and re-angle them
        so they speak to this company, its sector, its tools and its line manager (sector
        vocabulary, a parallel with their data or process, why it matters to them). Drop sections
        that do not fit this job and add the ones this job needs.
      - use `star_extra_story` as one full answer **only if it relates to this job** (for example
        AI, knowledge sharing, SharePoint, Microsoft 365, Copilot); otherwise leave it out.
      - never invent experience, employers, tools or numbers the CV and examples do not support.
        Where you had to assume something, add a `Prep note:` saying what to check or adjust, and
        give the source of company figures in a prep note.
      - follow the examples on what is named (they name the owner's employers as the owner does).
   d. **Create it** in the company folder with Drive `create_file`: title
      `{Company}_Interview_Prep_STAR`, `contentMimeType` `text/html`, the sheet as simple HTML
      (it becomes a Google Doc, which the owner can download as Word). Formatting as the examples:
      font Calibri 11pt, text colour `#222222`; title 22pt bold `#1B2A4A`; second line 12pt bold
      `#0E8A6D`; section titles `<h1>` 15pt bold `#1B2A4A`; questions `<h2>` 12pt bold `#0E8A6D`;
      `Say first:` and the `S:` `T:` `A:` `R:` letters bold `#0E8A6D` with the rest of that line
      bold `#1B2A4A`; prep notes bold italic `#666666`; final reminders italic.
   e. Read the new document back once: no `[to fill]` left except date, time, panel and link,
      no leftover name of the example companies, no `**`.
6. Write to `AS{R}`, exactly this layout (keep the empty lines; `HOUR DATE MONTH`, `With` and
   `Meeting:` are filled only if the owner or the webhook gave them, otherwise left as shown for
   the owner to complete; nothing else is added below):
   ```
   HOUR DATE MONTH with {company}

   {job title}

   With
   Meeting:

   STAR: {link of the STAR document from step 5b}
   FOLDER: {link of the folder from step 5, same as AR}

   JD INDEED: {url}
   JD WEBSITE: {externalApplyLink}
   CV: {cv_link}


   COMPANY WEBSITE: {job_company_website}
   ```
7. **Check all four cells.** Read back `job_apply!AP{R}:AS{R}` (only these four columns):
   `ai_activity_value_why_d2d_stars` (AP), `ai_presentation_prompt` (AQ), `ai_presentation_folder`
   (AR) and `ai_interview_data` (AS) must all be filled, AR must be a working folder link, and AS
   must follow the layout of step 6 with working `STAR:` and `FOLDER:` links, and the STAR document
   must exist in the folder. If one is empty or wrong, redo that step once. The prep is not
   finished while one of the four is missing; if it still fails, say which one and why.
7b. **Status.** Only when step 7 passed and the STAR document exists: write `Had Interview` in
   `job_apply!C{R}` (the owner asked for this; it marks the prep as done). If anything is missing,
   leave the status as it is.
8. Report: the row, the new status, the folder link, the STAR document link, a five-line summary of the prep, a
   small table with the four cells and filled / not filled, and the prep notes the owner must check.
