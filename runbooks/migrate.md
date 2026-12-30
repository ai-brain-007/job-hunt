# Migrate selected jobs, study them, make the CV and cover letter, proofread

Trigger: only when the owner types "Migrate my selected jobs" (or names one job) in the chat, after
they have reviewed the picks by hand. Never start it on your own, as a test, or from a scheduled
task. If no row is `SELECTED`, say so and stop: never use a `TBC` or other row instead.

## 1. Find the jobs
Read `job_bulk!A2:H` and keep rows whose status is exactly `SELECTED` (not TBC). If none: say so and
stop. Read `job_apply!F2:F` for the ids already there and the last used row. A job whose id is
already in `job_apply` is not copied again (only step 2c).

## 2. Move each job to `job_apply` (next free row R; job_bulk row r)
a. Copy the row without retyping it: `update_spreadsheet` with one `copyPaste`, `PASTE_VALUES`,
   source = job_bulk row r columns D..W, destination = job_apply row R columns D..W
   (tab numbers `job_bulk_sheet_id` / `job_apply_sheet_id` are in `claude_config`; indexes are
   zero-based, D..W is startColumnIndex 3, endColumnIndex 23).
   Do not copy `ai_reason` (job_bulk AB) to `job_apply`: the owner wants it only in the archive.
b. `update_formulas` on `job_apply!A{R}:B{R}` and `job_apply!E{R}` with `F_ROWID`, `F_KEY`, `F_CAT`
   from `scripts/find_jobs.py`. Then plain values: D{R} = now (ISO), AB{R} = `SELECTED`.
b2. Keyword formulas, as every older row has them: read the formulas of the previous job row
   `job_apply!Y{R-1}:AB{R-1}` (`get_spreadsheet`, `includeGridData`, field
   `sheets.data.rowData.values.userEnteredValue.formulaValue`) and write the same four formulas,
   character for character, to `job_apply!Y{R}:AB{R}` with `update_formulas`. They only use
   `ROW()`, so they need no change. AB (`previous_status`) is one of these formulas: do not type a
   status into it.
c. In `job_bulk`, set C{r} to `MIGRATED TO APPLY`.
d. Now read `job_apply!G{R}:N{R}` (title, company, links, type, salary, description). If the
   description ends with "[...shortened", fetch nothing else: ask the owner to open the job link,
   or work from what is there and say so.

## 3. Study the job (fills `job_apply!AU{R}:BU{R}`)
Work only from the job description and what you can verify. Do not invent facts about the company:
if you cannot find the website, mission or a detail, write `NOT FOUND` and tell the owner.
Never mention any employer other than this job's company.

| Column | What to write |
|---|---|
| AU job_title_2 | a job title very close to this one |
| AV job_company_website | the company's website |
| AW / AX | a small UK competitor and its website |
| AY job_company_goal | the company's goal, starting with a verb in base form ("deliver ...") |
| AZ job_company_mission | the company's mission, starting with a verb in base form |
| BA job_company_core_value | four values: "a, b, c, and d" |
| BB job_company_specific_detail_shinned | one true, specific thing that makes the company stand out, as a clause starting with "the company" or its name, no quotes |
| BC job_core_competences | 3 or 4 competences from the description: "a, b, c, and d" |
| BD, BE, BF job_skill_1..3 | three different technical skills, 1 to 3 words each |
| BG, BH, BI job_tool_1..3 | the three most important tools named in the description, all different |
| BJ | minimum years of experience asked, or `NOT FOUND` |
| BK | the measurable result the employer expects from this role |
| BL job_reason_of_application | `I was thrilled to come across this opportunity because ...` (one sentence) |
| BN to BU | eight cells, each `{"job_subtitle":"...","job_subtitle_description":"..."}` |

For BN to BU: write 8 different sub-titles (under 25 characters, no jargon) that cover the duties
in the description; one each for responsibility 1 and 2, quantitative achievement 1 and 2,
qualitative contribution 1 and 2, leadership impact 1 and 2. Each description: under 100
characters, starts with a verb in base form (so it reads after "to"), realistic numbers for the
level of the job, names a tool from the description where natural, **no full stop at the end**.

## 4. Make the two documents
Copy the CV template and the cover letter template (ids in `claude_config`) with `copy_file`.
Titles: `CV-{owner name}-{first 10 letters of company}-{job title}` and
`COVER LETTER -{owner name}-{first 10 letters of company}-{job title}`.

Fill each copy with `replaceAllText` (`matchCase: true`). **Template words and layout are never
changed. Only the `{{ ... }}` slots are filled.** The same slot appears in different sentences, so
the filling must be shaped to its sentence. Do the context-specific replacements first (their
search text includes a few template words, repeated unchanged in the replacement), then the plain
ones. Read the copy as text first so you see every sentence a slot sits in.

Years of experience: whole years since `experience_start` in `claude_config`.

### CV
| Find | Filling |
|---|---|
| `ability to {{ job_quantitative_achievement_2 }}` | `ability to ` + description, lower-case first letter |
| `{{ job_subtitle_1_header_1 }}` to `_4`, `{{ job_subtitle_2_header_1 }}` to `_3` | the sub-titles (1_1 responsibility 1, 1_2 quantitative 1, 1_3 qualitative 1, 1_4 leadership 1, 2_1 responsibility 2, 2_2 quantitative 2, 2_3 qualitative 2) |
| bullets `{{ job_responsibility_1 }}` etc. | the description, capital first letter, no full stop |
| `{{ job_title }}`, `{{ job_company }}`, `{{ job_core_competences }}`, `{{ job_tool_N }}`, `{{ job_skill_N }}`, `{{ job_years_of_experience_required }}` | as is |

### Cover letter (lower-case first letter inside sentences; never a full stop inside a filling)
| Find (context) | Shape of the filling |
|---|---|
| `because {{ job_reason_of_application }}` | the reason only (without the "I was thrilled ... because" lead-in), no final full stop |
| `contribute to {{ job_company_goal }}` | -ing form ("contribute to delivering ...") |
| `to {{ job_company_goal }}.` | base verb ("to deliver ...") |
| `commitment to {{ job_company_mission }}`, `contribute to {{ job_company_mission }}` | -ing form |
| `team to {{ job_company_mission }}` | base verb |
| `managed to {{ job_responsibility_2 }}`, `able to {{ job_qualitative_contribution_2 }}`, `able to {{ job_leadership_impact_2 }}`, `help to {{ job_responsibility_1 }}` | base verb |
| `includes {{ job_quantitative_achievement_2 }}` | -ing form |
| `contributed to {{ job_qualitative_contribution_1 }}` | -ing form |
| `led to {{ job_quantitative_achievement_1 }}` | noun phrase or -ing form |
| `ability to {{ job_skill_1 }}` | a base-verb phrase built on skill 1 ("write DAX measures") |
| `how {{ job_company_specific_detail_shinned }}` | the clause, lower-case start unless it is a name |
| everything else | as is |

Then write to `job_apply` row R: AD `CV UPDATED WITH AI METADATA`, AE
`COVER LETTER UPDATED WITH AI METADATA`, AF and AG the two document links.

Then fill `ai_prompt_feed` (`job_apply!AO{R}`), used later for interview prep. It is one formula,
written with `update_formulas`, of this shape (real line breaks inside the quoted text; double any
`"` found in the CV text):
`=IF(INDIRECT("B"&ROW())<>"", "- job title: "&INDIRECT("G"&ROW())&" ⏎- company name: "&INDIRECT("H"&ROW())&" ⏎- company website: "&INDIRECT("AV"&ROW())&" ⏎- job description: "&INDIRECT("N"&ROW())&" ⏎- CV: <the finished CV as plain text, one line per paragraph, no markdown marks>⏎⏎- interviewer job position: Line Manager of a <job title>⏎", "")`
(⏎ = a line break). Take the CV text from the finished CV document, never from memory. Check that
AO{R} shows no error and starts with `- job title:`.

## 5. Proofread both documents (typos and grammar only)
Read each finished document as text. Check:
- no `{{` left anywhere;
- no `..`, `.,`, `,,`, `, .`, double spaces, space before a comma or full stop;
- capital letter after a full stop, lower-case in the middle of a sentence;
- a / an, singular / plural, verb form inside the slots you filled.
Fix each problem with one `replaceAllText` whose search text is long enough to match only that
place. **Do not rephrase, shorten, improve or reorder anything, and do not touch the template's
own wording**, even where it sounds odd; list such oddities for the owner instead.
Read the document once more to confirm it is clean.

## 5b. Job title under WORK EXPERIENCE (the owner chooses, per job)
The CV shows the job title twice: in the summary sentence ("Result-driven {title} with ...") and
as the heading under WORK EXPERIENCE. The owner often wants a different title in the heading only.

**Ask after the documents are proofread**, with choice buttons (`AskUserQuestion`), one question
per migrated job: "Row R, {company}: which job title under WORK EXPERIENCE?" Options: the
advert's title first ("keep"), then `job_title_2` (AU) and, if the owner used a custom title on a
recent similar job, that one. The owner can type their own with "Other". If the run was not
started by the owner in the chat, do not ask: keep the advert's title and say so.

**The short command** `title [row] [new title]` does the same at any time for `job_apply` row R
(CV link in AF).

**To change it** (heading only, never the summary or the cover letter):
1. In the CV, one `update_doc` with three `replaceAllText` (`matchCase: true`), in this order:
   `Result-driven {current heading title}` -> `Result-driven @@KEEP_TITLE@@`; then
   `{current heading title}` -> `{new title}`; then `@@KEEP_TITLE@@` -> `{current heading
   title}`. Each must change exactly 1 place; if not, stop and report. When the heading was
   already changed once, the first and third steps are not needed: replace the old heading text
   directly and check it changed 1 place.
2. In `job_apply!AO{R}` (`ai_prompt_feed`), rewrite the formula so the line right after
   `WORK EXPERIENCE` is the new title. Leave the summary line and the last line
   ("interviewer job position: ...") as they are.
3. Tell the owner in one line what the heading now says.

## 6. Finish
Set `job_apply!C{R}` to `Ready to Apply`. Report one table: job, company, CV link, cover letter
link, anything marked `NOT FOUND`, anything odd you saw in the template wording.
