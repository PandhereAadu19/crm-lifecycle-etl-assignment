# Decisions

## Data problems and how I handle them
| Problem | Handling |
|---|---|
| 5 blank and 4 invalid emails | Blank them; reject the lead only if it also has no valid phone |
| 10 repeated emails | Keep the earliest lead and move child records to it |
| 82 blank phones, 66 are `12345` | Treat `12345` as blank |
| Mixed country spellings | Map to one name (IN, india → India) |
| Mixed status casing | Convert to one casing |
| Three date formats | Convert to YYYY-MM-DD; slash dates are DD/MM/YYYY |
| Amounts like `$24,000` | Remove `$` and commas |
| 6 repeated activity rows | Keep one; log the others |
| 4 future activity dates | Reject with reason |
| Unknown lead_id: 6 activities, 2 orders, 1 ticket | Reject with reason |
| Blank company, industry, size, owner | Keep as blank or "Unknown" |

Future close dates and contract end dates are expected, so they are kept.

## Trade-offs
- Full reload on each run: simple and safe for small data, but slow for large data.
- Rules are written in code: easy to test, but a change needs a developer.

## With more time
- Incremental loading
- Rules in a config file
- Daily stage history
- Stop the run automatically when quality checks fail

## Other assumptions
- Duplicates are matched by email only. The earliest record's details are kept, even if a later one is more complete.
- "Open ticket" includes Open, Pending and Escalated.
- "SQL or better" means SQL, Opportunity or any customer.