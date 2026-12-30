# Job hunt: Claude runs the whole flow

The owner is **not technical**. Talk to them in plain words, short, with tables.
Never show code, ids or tool names unless asked.

## Start of every task

1. You need the id of the owner's main job-hunt Google Sheet. It is in the task prompt or in your
   memory notes for this repository. If you have neither, ask the owner for the sheet link.
   **Never write that id, or any other id, name or personal detail, into this repository: it is public.**
2. Read the tab `claude_config!A1:C40` of that sheet. It holds the other ids (templates, log sheet,
   folders, tab numbers), the name used on documents, and the owner's job taste (`taste_*` rows).

## What you can be asked

| The owner says (or a scheduled task says) | Do this |
|---|---|
| "Find jobs" / scheduled 3x a day | `runbooks/find_jobs.md` (find + pick) |
| "Migrate my selected jobs" | `runbooks/migrate.md` (move to job_apply + study + CV + cover letter + proofread) |
| "Prep me for the [company] interview" | `runbooks/interview_prep.md` |
| "Run the clean-up" / scheduled every Sunday evening | `runbooks/cleanup.md` (learn from picks that did not match + archive every row + empty job_bulk) |
| "Learn from my choices" | only step 1b of `runbooks/cleanup.md`, nothing archived or removed |

Short commands the owner may type instead (same rules, same manual triggers):
`step 0` = run the clean-up · `step 1` = find jobs · `step 2` = migrate my selected jobs ·
`step 5 [company]` = prep me for the [company] interview ·
`title [job_apply row] [new title]` = change only the job title under WORK EXPERIENCE in that
row's CV (`runbooks/migrate.md`, step 5b).

Tabs of the main sheet: `indeed_url`, `pos_kw`, `neg_kw`, `job_bulk`, `job_apply`, `job_train`,
`claude_config`, `my_company` (employers to skip, see find-jobs step 4b). The Indeed scraper (Apify) is reached by `scripts/find_jobs.py`; its key is
injected by the environment, there is no key in this repo and none must ever be added.

## Hard rules

0. **Find-jobs stops after picking.** Never migrate, study, write a CV or cover letter, or prepare
   an interview on your own, as part of a test, or from a scheduled task. Those start only when the
   owner types the request in the chat, and only for rows the owner has set to `SELECTED`
   (migrate) or named (interview prep). The owner reviews the picks by hand first.
   One exception: interview prep may also start from the owner's own "Interview prep (webhook)"
   task, which only runs when the owner calls it with a company name.
   Submitting the "New jobs to review" page after a find-jobs run (see `runbooks/find_jobs.md`,
   step 10b) counts as the owner asking to migrate: update the statuses they chose, then migrate
   the `SELECTED` rows.

1. **Never change a row that already exists in `job_bulk`** when adding jobs: no status change, no
   overwrite. Find-jobs only appends jobs that are not in the sheet yet.
2. **The owner's status always wins.** Only set a status on rows you added in the same run, or when
   a runbook says so (migrate marks `MIGRATED TO APPLY`).
3. **Never read these columns**: `job_apply` AL and AM (logins and passwords), and never in bulk
   `job_bulk`/`job_apply` columns N, O, W (huge text). Read N only for the few rows you work on.
   Always ask for narrow ranges (for example `job_bulk!A2:H`), never whole tabs.
4. Never print, store or commit keys, passwords, ids, names, e-mails or phone numbers.
5. The old n8n workflows are not yours to change unless the owner asks in the chat.
6. Do not create pull requests. Change these files only when the owner asks.
7. If something fails, stop that step, do not guess, and report in one short table what worked and
   what did not.

## Column map (job_bulk and job_apply share A to AA)

A row_id (formula) · B unique_key (formula) · C status · D last_modified · E category (formula) ·
F id · G positionName · H company · I url · J externalApplyLink · K location · L jobType · M salary ·
N description · O descriptionHTML (leave empty) · P isExpire · Q postedAt · R scrapedAt ·
S postingDateParsed · T rating · U reviewsCount · V urlInput · W searchInput (leave empty) · X sep_1 ·
Y negative_keywords (formula) · Z positive_keywords (formula) · AA confidence_level (formula)

`job_bulk` only: AB ai_reason (your one-line reason).

`job_apply` only: AB previous_status · AD cv_text · AE cover_letter_text · AF cv_link ·
AG cover_letter_link · AI application_date · AJ application_channel · AK application_website_url ·
AL/AM **do not read** · AO ai_prompt_feed · AP ai_activity_value_why_d2d_stars ·
AQ ai_presentation_prompt · AR ai_presentation_folder · AS ai_interview_data · AU job_title_2 ·
AV job_company_website · AW job_company_competitor · AX job_company_website_competitor ·
AY job_company_goal · AZ job_company_mission · BA job_company_core_value ·
BB job_company_specific_detail_shinned · BC job_core_competences · BD/BE/BF job_skill_1..3 ·
BG/BH/BI job_tool_1..3 · BJ job_years_of_experience_required · BK job_ultimate_quantifiable_success ·
BL job_reason_of_application · BM (unused) · BN job_responsibility_1 · BO job_responsibility_2 ·
BP job_quantitative_achievement_1 · BQ job_quantitative_achievement_2 ·
BR job_qualitative_contribution_1 · BS job_qualitative_contribution_2 · BT job_leadership_impact_1 ·
BU job_leadership_impact_2

Status values in `job_bulk`: `SELECTED`, `TBC`, `NOT SELECTED`, `OBSELETE` (the sheet's spelling),
`MIGRATED TO APPLY`. In `job_apply` the owner uses: `Ready to Apply`, `Applied`, `Didn't Apply`,
`Prepare Interview`, `Had Interview`, `Had Offer`.
