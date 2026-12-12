# Interview prep

Trigger: only when the owner types "Prep me for the [company] interview" in the chat, or when the
owner's own "Interview prep (webhook)" task is called with the company name. Never start it on
your own, from a status in the sheet, or from any task that runs on a timer.

1. Read `job_apply!A2:H` to find the row R (match the company; ask if two rows match). Read
   `job_apply!G{R}:N{R}` (title, company, links, description), `AF{R}` (CV link) and `AV{R}`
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
6. Write to `AS{R}`:
   ```
   HOUR DATE MONTH with {company}

   {job title}

   With
   Meeting:

   JD INDEED: {url}
   JD WEBSITE: {externalApplyLink}
   CV: {cv_link}
   PRESENTATION: {folder link}

   COMPANY WEBSITE: {job_company_website}

   {the text from AP}
   ```
7. **Check all four cells.** Read back `job_apply!AP{R}:AS{R}` (only these four columns):
   `ai_activity_value_why_d2d_stars` (AP), `ai_presentation_prompt` (AQ), `ai_presentation_folder`
   (AR) and `ai_interview_data` (AS) must all be filled, AR must be a working folder link, and AS
   must contain the text of AP. If one is empty or wrong, redo that step once. The prep is not
   finished while one of the four is missing; if it still fails, say which one and why.
8. Report: the row, the folder link, a five-line summary of the prep, and a small table with the
   four cells and filled / not filled.
