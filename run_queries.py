import sqlite3
from pathlib import Path

from src.transform import TODAY

from src.rules import CONFIG

import pandas as pd

sql = Path("sql/analytics.sql").read_text().replace("2026-11-16", str(TODAY.date()))
sql = sql.replace("+90 days", f"+{CONFIG['renewal_window_days']} days")
queries = [q.strip() for q in sql.split(";") if q.strip()]
output = ["# Query results"]

con = sqlite3.connect("output/crm.db")
for query in queries:
    title = query.splitlines()[0].lstrip("- ")
    table = pd.read_sql(query, con).to_string(index=False)
    print(f"\n{title}\n{table}")
    output.append(f"## {title}\n```\n{table}\n```")
con.close()

Path("sql/results.md").write_text("\n\n".join(output) + "\n")