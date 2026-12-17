# CRM Lifecycle ETL
Cleans CRM extracts, assigns each lead a lifecycle stage and team, and creates team work queues. "Today" defaults to 2026-11-16.

## Run
Requires Python 3.9 or newer.

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
python run_queries.py
python -m pytest -q
```

To use another date (PowerShell): `$env:RUN_DATE="2026-12-01"` before running.

## Structure
- `config/`: rule values
- `src/`: extract, transform, rules, load
- `output/`: team queues, rejects, log, database
- `sql/`: analytics queries and results
- `docs/`: lifecycle design and decisions

## Nightly production run (plan, not built)
- Run `python main.py` automatically every night using Task Scheduler or cron.
- Send an alert if the program fails.
- Check the results before teams use them. Something may be wrong if:
  - an input file is empty
  - there are far fewer or more rows than usual
  - many more rows are rejected than usual
  - one team suddenly gets far more leads

## Rule changes
Rule values are in `config/rules.json`. Change a value (for example, `sql_score` from 60 to 70), raise `version` and rerun. Each routed lead records the version.

Proposed, not yet built: save a daily snapshot, so new rules apply only to new snapshots and history is not rewritten.