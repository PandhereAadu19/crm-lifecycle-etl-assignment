# CRM Lifecycle ETL
Cleans CRM extracts, assigns each lead a lifecycle stage and team, and creates team work queues. "Today" is fixed at 2026-11-16.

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

## Nightly production run
- Schedule `python main.py` with cron or Task Scheduler and alert on failure.
- Flag a bad run if an input is empty, row counts change sharply, rejects rise above the usual level or one team's queue suddenly grows.

## Rule changes
Rule values are in `config/rules.json`. Change a value (for example, `sql_score` from 60 to 70), raise `version` and rerun. Each routed lead records the version.

Proposed, not yet built: save a daily snapshot, so new rules apply only to new snapshots and history is not rewritten.