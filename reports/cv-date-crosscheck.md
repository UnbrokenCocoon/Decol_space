# CV Date Cross-Check Report

Source checked: `src/components/CvPage.js` (`/cv`)

Reference sources:
- `C:\Users\Thoma\Documents\Jobs\job_adverts.db`
- `C:\Users\Thoma\Documents\Jobs\linkedin_summary_audit.csv`
- `C:\Users\Thoma\Documents\Jobs\personal_experience_extraction_preview.csv`
- `C:\Users\Thoma\Documents\Jobs\total_experience.md`

Focus: date ranges only.

## Summary

The `/cv` page is broadly aligned with several source files, but there are material date conflicts in three areas:

1. Graduate Teaching Assistant: `/cv` says `February 2023 - June 2025`; the strongest extracted evidence says `02/2025-06/2025`.
2. Research Assistant, CATE: `/cv` says `August 2023 - January 2024`; SQLite candidate metadata says `Aug 2023 -- Oct 2023`, while CSV/Markdown evidence supports `08/2023-01/2024`.
3. Refugee Council: `/cv` says `September 2024 - September 2025`; SQLite candidate metadata agrees, but other generated evidence still says `2024-Present`.

Several education dates are only partially represented in the DB/audit layer. The `/cv` page gives month-level dates, while most reference evidence gives year-only ranges.

## Experience Date Comparison

| CV item | Date on `/cv` | DB / evidence date(s) | Status | Notes |
|---|---:|---:|---|---|
| Teaching Assistant, Wykebeck Primary School | `September 2025 - Present` | SQLite candidate metadata: `Sep 2025 -- Present`; `linkedin_summary_audit.csv`: mixed `03/2025-11/2025`, `2025`, plus unrelated GTA/education dates | Needs review | SQLite matches the CV. The role-level CSV is polluted with Teaching Personnel/York-area evidence and should not be used alone for this public CV date. |
| Volunteer, Refugee Council (Yorkshire) | `September 2024 - September 2025` | SQLite candidate metadata: `Sep 2024 -- Sep 2025`; `linkedin_summary_audit.csv` and `total_experience.md`: `2024-Present`, `09/2024`, `2024 - Present` | Conflict | Choose whether this role ended in September 2025 or is ongoing. Current `/cv` matches SQLite but conflicts with other generated evidence. |
| Research Assistant, University of York | `August 2023 - August 2025` | SQLite candidate row `EDI Consultant & Research Assistant`: `Dates to verify`; CSV separate role `Research Assistant, Decolonial Collective`: `10/2023-08/2025`; CSV general RA row has no date | Conflict / insufficient DB support | The end date `08/2025` is supported for the Decolonial Collective role. The start date `08/2023` is not supported for that same role by the audit CSV, which says `10/2023`. |
| Research Assistant - CATE Project Support | `August 2023 - January 2024` | SQLite candidate metadata: `Aug 2023 -- Oct 2023`; `linkedin_summary_audit.csv`: `08/2023-01/2024`; `total_experience.md`: `08/2023-01/2024` | Conflict | CSV/Markdown support the `/cv` date. SQLite candidate metadata is shorter and should be corrected or deprioritised. |
| Graduate Teaching Assistant, School for Business and Society | `February 2023 - June 2025` | `linkedin_summary_audit.csv`: `02/2025-06/2025`; `total_experience.md`: `02/2025-06/2025`; SQLite candidate metadata: `Dates to verify in final CV` | Major conflict | Strongest extracted evidence supports `February 2025 - June 2025`, not `February 2023 - June 2025`. |

## Education Date Comparison

| CV item | Date on `/cv` | DB / evidence date(s) | Status | Notes |
|---|---:|---:|---|---|
| University of York, PhD Politics | `September 2020 - January 2026` | CSV/Markdown evidence: `2020-Present`; SQLite education candidate has no date in `meta` | Partial conflict | `/cv` is more precise and has a future/end date. Current evidence layer mostly says ongoing/present. Needs source confirmation before final use. |
| Waseda University, Visiting Research Student | `July 2022 - July 2023` | SQLite candidate metadata: `Jul 2022 -- Jul 2023`; other evidence: `2022` | Match in SQLite | This is the cleanest education match. |
| Beijing Foreign Studies University, Master's | `September 2017 - June 2020` | `total_experience.md`: `09/2017-06/2020`; other generated CV evidence: `2017-2020` | Match / more precise | Month-level date is supported by `total_experience.md`. |
| Niigata University, Academic Exchange | `April 2018 - March 2019` | Not found in inspected DB candidate rows or summary CSV snippets | Missing | Needs DB/evidence insertion or source citation if it should stay. |
| Yanshan University, Bachelor's | `September 2013 - June 2017` | CSV/Markdown evidence: `2013-2017` | Partial match | Year range agrees; month precision is not confirmed in the inspected evidence. |

## Recommended Fixes

1. Change GTA on `/cv` from `February 2023 - June 2025` to `February 2025 - June 2025`, unless there is another source proving February 2023.
2. Decide Refugee Council status:
   - If ended: keep `/cv` as `September 2024 - September 2025` and update generated evidence/audit rows that say `2024-Present`.
   - If ongoing: change `/cv` to `September 2024 - Present`.
3. Split or clarify University of York Research Assistant roles:
   - Decolonial Collective / chatbot / decolonisation project: evidence points to `October 2023 - August 2025`.
   - CATE project: evidence points to `August 2023 - January 2024`, despite SQLite candidate metadata saying October 2023.
4. Confirm PhD end date. If the public CV should avoid an unverified future completion date, use `September 2020 - Present` or `September 2020 - expected January 2026`.
5. Add or verify evidence for Niigata University month-level dates.

