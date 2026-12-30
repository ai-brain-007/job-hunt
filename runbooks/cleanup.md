# Clean-up of job_bulk

Runs when the owner asks ("Run the clean-up" / `step 0`) and from the owner's weekly scheduled task
(Sunday evening). It does what the old n8n "step0" workflow did: every job row goes to the log, then
`job_bulk` is emptied. Nothing is removed before the archive is confirmed.

Ids and names come from `claude_config`: `job_bulk_sheet_id`, `log_spreadsheet_id`, `log_tab_name`.

1. **Count.** Read `job_bulk!C2:C` (statuses only). Note the last used row `last`. If rows are still
   `SELECTED` or `TBC`, name them in the report: they are archived and cleared like the rest. If the tab is empty: say so and stop.
1b. **Learn from the owner's choices** (before anything is archived). Read `job_bulk!AB2:AB{last}`
   and compare, row by row, your pick (the first words of `ai_reason`: `SELECTED`, `TBC` or
   `NOT SELECTED`) with the owner's final status in column C (`MIGRATED TO APPLY` counts as
   `SELECTED`; skip rows with no `ai_reason` and rows that are `OBSELETE`). For each row that does
   not match, read its title, company and salary (`G`, `H`, `M`; the description only if the
   title does not explain it) and work out why the owner decided differently. Then adjust the
   `taste_*` rows of `claude_config` in plain words: small edits that would have made your pick
   match, never a rewrite, and nothing based on a single odd job. Set `taste_learned_on` to today
   with the number of mismatches. Report every change in the final table: job, your pick, the
   owner's status, what you learned. If nothing mismatched, change nothing and say so.
2. **Freeze a copy** (main sheet, one `update_spreadsheet`): `duplicateSheet` of `job_bulk` with a
   `newSheetId` you choose and the name `archive tmp YYYY-MM-DD`; `copyPaste` of rows 1..last,
   columns A..AD of that copy onto itself with `PASTE_VALUES` (statuses and keyword results become
   plain values); `deleteDimension` of its rows below `last`. Read a few rows of the copy to check
   the statuses are there.
3. **Send it to the log spreadsheet:** `copy_sheet_to_another_spreadsheet` (it returns the new tab's
   id). In that new tab write the formula `=MAX(FILTER(ROW('<log tab>'!F:F),'<log tab>'!F:F<>""))`
   into AD1 and read it: that is the last used row `L` of the log tab. Get the log tab's id and
   row count with `get_spreadsheet`; `appendDimension` if `L + rows` does not fit.
4. **Append to the log tab** (log spreadsheet): one `copyPaste`, `PASTE_VALUES`, source = the new
   tab rows 2..last, columns A..AB (so `ai_reason` goes with each job), destination = the log tab
   from row `L + 1`. If the log tab's AB1 is empty, write `ai_reason` there.
5. **Confirm.** Read the first and last appended rows (A:H and Y:AB) in the log tab, and AD1 again
   (it must now be `L + rows`). If anything is wrong: stop, remove nothing, report.
6. **Empty `job_bulk`** (main sheet, one `update_spreadsheet`), as the old workflow did. Every job
   row goes, whatever its status (they are all in the log now):
   - `deleteSheet` the frozen copy;
   - `updateCells` on rows 2..last, columns A..AD, with `fields: userEnteredValue` and no rows
     (clears values and formulas, keeps formats and drop-downs; no row is deleted);
   - `repeatCell` on column C from row 2 down (no end row) with the status formula, fields
     `userEnteredValue`: `=IF(INDIRECT("D"&ROW())="", , IF(NOW() - (DATEVALUE(MID(INDIRECT("D"&ROW()), 1, 10)) + TIMEVALUE(MID(INDIRECT("D"&ROW()), 12, 8))) >= 30, "OBSELETE", IF(INDIRECT("AA"&ROW())=0, "NOT SELECTED", IF(INDIRECT("AA"&ROW())=10, "SELECTED", "TBC"))))`
   - `setDataValidation` on the same column C range: `ONE_OF_LIST` with `NOT SELECTED`,
     `SELECTED`, `TBC`, `OBSELETE`, `MIGRATED TO APPLY`, `showCustomUi` true, `strict` false.
   Do not add the conditional-format colour rules again: they are already on the tab.
7. **Reset the batch marks** (same request). Background of the whole of column A of `job_bulk`
   below the header to white: `repeatCell`, no end row, `backgroundColorStyle` red 1, green 1,
   blue 1, fields `userEnteredFormat.backgroundColorStyle`.
7b. Set `review_last_row` in `claude_config` to `1`: the review page starts again from row 2.
8. In the log spreadsheet, `deleteSheet` the copied tab.
9. **Check and report.** Read `job_bulk!A1:H6` (only the header row must come back). Report: jobs
   archived, where they are in the log tab, what was learned in step 1b.

The scraper's own "seen" list is not touched, so removed jobs are not added again.
