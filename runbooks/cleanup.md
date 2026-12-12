# Weekly clean-up of job_bulk

Run only when the owner asks ("Run the clean-up") until they say it may run on its own.
Nothing is deleted before the archive is confirmed.

1. Read `job_bulk!A2:H`. Count rows by status; note the last used row.
2. **Archive.** With `update_spreadsheet`: `duplicateSheet` of `job_bulk` (new name
   `archive YYYY-MM-DD`), then one `copyPaste` of the duplicate onto itself with `PASTE_VALUES`
   (this freezes statuses and keyword results). Copy that duplicate to the log spreadsheet
   (`log_spreadsheet_id`) with `copy_sheet_to_another_spreadsheet`. Read a few rows of the copy in
   the log spreadsheet to confirm it is there with statuses. Then `deleteSheet` the duplicate.
   The archive is a copy of the whole tab, so column AB (`ai_reason`) is archived with each job;
   check that the copy in the log spreadsheet shows it.
   If any of this fails: stop, delete nothing in `job_bulk`, report.
3. **Remove** from `job_bulk` every row that is `NOT SELECTED`, `OBSELETE` or `MIGRATED TO APPLY`,
   or older than 30 days. **Keep** `SELECTED` and `TBC`. Use `deleteDimension` (ROWS) on runs of
   consecutive rows, **from the bottom of the tab upwards** so row numbers above stay valid.
   Never delete row 1. Then `appendDimension` the same number of rows back at the end.
4. Read `job_bulk!A2:H` again: only kept rows remain, row numbers in column A are consecutive.
5. **Reset the batch marks.** Set the background of the whole column A of `job_bulk` (below the
   header) to white: `repeatCell` on column 0 from row index 1, `backgroundColorStyle` red 1,
   green 1, blue 1, fields `userEnteredFormat.backgroundColorStyle`.
6. Report: rows archived, rows removed, rows kept, name of the archive tab.
