# Clean-up of job_bulk

Run only when the owner asks ("Run the clean-up") until they say it may run on its own.
Nothing is removed before the archive is confirmed. Tested once end to end.

Ids and names come from `claude_config`: `job_bulk_sheet_id`, `log_spreadsheet_id`, `log_tab_name`.

1. **Count.** Read `job_bulk!C2:C` (statuses only). Note the last used row `last` and which rows are
   `SELECTED` or `TBC` (those are kept). If the tab is empty: say so and stop.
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
   from row `L + 1`. Rows that are kept in `job_bulk` (`SELECTED`, `TBC`) are archived too; that
   is fine. If the log tab's AB1 is empty, write `ai_reason` there.
5. **Confirm.** Read the first and last appended rows (A:H and Y:AB) in the log tab, and AD1 again
   (it must now be `L + rows`). If anything is wrong: stop, remove nothing, report.
6. **Remove** (main sheet). `deleteSheet` the frozen copy. In `job_bulk`, `deleteDimension` (ROWS)
   every row that is `NOT SELECTED`, `OBSELETE` or `MIGRATED TO APPLY`, in runs of consecutive
   rows **from the bottom upwards**; never row 1; keep `SELECTED` and `TBC`. `appendDimension`
   the same number of rows, then `copyPaste` (`PASTE_NORMAL`) one empty row above onto the new
   rows so they keep the drop-downs and formats.
7. **Reset the batch marks.** Background of column A of `job_bulk` below the header to white:
   `repeatCell`, `backgroundColorStyle` red 1, green 1, blue 1, fields
   `userEnteredFormat.backgroundColorStyle`.
8. In the log spreadsheet, `deleteSheet` the copied tab.
9. **Check and report.** Read `job_bulk!A1:H6` and the tab's row count (unchanged). Report: jobs
   archived, jobs removed, jobs kept, where they are in the log tab.

The scraper's own "seen" list is not touched, so removed jobs are not added again.
