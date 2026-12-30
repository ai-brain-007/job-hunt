# Find jobs + pick jobs

Goal: add the Indeed jobs posted in the last day that are **not yet** in `job_bulk`, and give each
new row a status and a one-line reason. Existing rows are never touched.

## Steps

1. **Keywords.** Read `indeed_url!A1:F60`. Keep rows where `to_be_run` is `YES`. Take the `q=` value
   of each link, with `+` turned into a space (for example `supply chain`). If a link does not have
   the standard shape (see `URL_TMPL` in `scripts/find_jobs.py`), pass the whole link with `--url`.
2. **What is already in the sheet.** Read `job_bulk!F2:F` (ids only). Note the last used row number
   (`last`; 1 if the tab is empty). Save the ids, one per line, to `/tmp/find_jobs_ids.txt`.
3. **Fetch.** One run for all keywords:
   `python3 scripts/find_jobs.py fetch --exclude /tmp/find_jobs_ids.txt --q admin assistant "supply chain" ...`
   It prints `scraped=`, `new=` and, for each new job: title, company, salary, type, skills, extract.
   If `new=0`: stop and report "no new jobs".
   If it fails with 401/403 or "no rule allows host": wait one minute, retry once. If it still
   fails, stop and report; do not change any setting.
4. **Pick.** Judge every new job with the `taste_*` rows of `claude_config`: `SELECTED`, `TBC` or
   `NOT SELECTED`, plus a reason of at most 12 words. Judge from what was printed; open nothing else.
4b. **Companies to skip.** Read `my_company!A1:B60` (company name, work status). A new job is
   blocked when its company is the same employer as a row whose status is `Current`, or whose
   status says the owner does not want to work there again (for example
   `Previously - Don't want to work there again`). A plain `Previously` row is **not** blocked.
   Compare without caring about capitals, spaces, `Ltd`/`Group`/`UK` endings, or a brand or
   division of the same employer; use your judgement job by job (the
   company name, plus what the printed extract says about the employer). If you are still unsure
   that it is the same employer, do not block, but end the reason with
   `(check: may be your employer)` so the owner sees it.
   A blocked job is always `NOT SELECTED`. If your pick in step 4 was `SELECTED` or `TBC`, the
   reason becomes, for `Current`: `currently working there - not applying to another job within
   the same company`; for the other case: `worked there before - do not want to work there again`.
   If your pick was already `NOT SELECTED`, keep your own reason.
5. **Shape.** `python3 scripts/find_jobs.py shape --full <ids you marked SELECTED or TBC>`
   (jobs that are not a match keep only a short extract of their description). It lists the
   `values_NN.json` files in `/tmp/find_jobs` with their row counts.
6. **Write, block by block**, starting at row `last + 1`. For each `values_NN.json` (rows r1..r2):
   `cat` it and send it as-is with `update_values` to `job_bulk!D{r1}:W{r2}` (20 columns; `null`
   cells are skipped on purpose).
   Then, for the whole new block (rows first..end), send with `update_formulas`:
   - `formulas_A_C.json` to `job_bulk!A{first}:C{end}`
   - `formulas_E.json` to `job_bulk!E{first}:E{end}`
   - `formulas_Y_AA.json` to `job_bulk!Y{first}:AA{end}`
   Copy file contents exactly; never retype a formula from memory.
7. **Check.** Read `job_bulk!A{first}:H{end}`: every row must show a row number, the id, a status,
   a category, a title and a company. Repair a wrong row before going on.
8. **Your decision.** Write to `job_bulk!AB{first}:AB{end}`:
   `SELECTED - reason` / `TBC - reason` / `NOT SELECTED - reason`.
   Where your decision differs from the status the sheet computed in column C, write your decision
   into C for that row (plain text). Where it is the same, leave C alone.
9. **Mark the end of the batch.** Give cell `job_bulk!A{end}` (the last row you added, only that
   cell) a red background: `update_spreadsheet` `repeatCell`, `backgroundColorStyle` red 1, green 0,
   blue 0, fields `userEnteredFormat.backgroundColorStyle`. Leave older red marks alone; the
   clean-up clears them.
9b. **Remember.** `python3 scripts/find_jobs.py commit` (only after the writes worked).
10. **Report** one small table: new jobs added; how many SELECTED / TBC / NOT SELECTED; titles and
    companies of the SELECTED and TBC ones; Apify cost of the run. Nothing else.

10b. **Review page** (only when the run added jobs). The owner reviews on one page with a status
    drop-down next to each job title and a Submit button. The page holds **every job the owner
    has not reviewed yet**, not only this run's: if they skipped a round, those jobs stay on the
    page with the new ones, so they can do all batches at once.
    - Read `review_last_row` from `claude_config` (missing or empty = 1). The jobs to review are
      the `job_bulk` rows after it, up to the last row.
    - Read those rows back: `job_bulk!A{first}:M{last}` and `job_bulk!AB{first}:AB{last}`. Write
      a JSON list in the scratchpad, one object per row: `row`, `id` (F), `title` (G),
      `company` (H), `link` (I), `pay` (M as it is), `status` (C as it is now, so the owner's own
      changes show), `reason` (AB).
    - `python3 scripts/review_page.py --jobs <that file> --out <scratchpad dir>` and publish the
      `index.html` over the owner's existing "New jobs to review" artifact (its slug is in your
      memory notes, never in this repository; read its live version first; if the artifact is
      gone, create it and declare the `comments` capability).
    - The report in the chat lists this run's new jobs (row, title, company, pay) in one table,
      gives the link to the page and says how many jobs are waiting there in total. Do not ask
      with choice buttons.

**Stop here.** Do not migrate anything until the owner submits the page.

**When the owner submits the page** (a comment on that artifact starting `JOB REVIEW`, or the
same text pasted in the chat): each line is `row id STATUS`. For each line, check that
`job_bulk!B{row}` holds that id and that the status is `NOT SELECTED`, `SELECTED` or `TBC`; skip
and report any line that fails. Leave rows that are already `MIGRATED TO APPLY` alone. Write the
status to `job_bulk!C{row}` where it differs. The submit is the owner's request to migrate: then
set `review_last_row` in `claude_config` to the highest row submitted, and run
`runbooks/migrate.md` for the rows that are `SELECTED`. If none is, say so and stop. Answer the
comment in one line and give the full report in the chat.

11. **Tidy up: never more than one temporary file.** If you upload a temporary spreadsheet to
    Drive to load the rows, create it inside the folder `temp_folder_id` from `claude_config`
    (`parentId`), never in the Drive root. Move it to the bin with `trash_file` as the very last
    action, after the report is written; delete only the file you created in this run (keep its
    id from the upload). If the delete is refused or waits for an approval nobody gives, leave the
    file, say so in the next report, and delete it at the start of the next run before uploading
    a new one. Never let it hold up steps 1 to 10.

## Never
- Never migrate, study a job or make documents in this runbook, even for a test.
- Never write to a row at or above `last`. Never re-add an id that is in column F.
- Never change the status or any cell of a job that was already in the sheet.
- Never read columns N, O or W of `job_bulk`.
