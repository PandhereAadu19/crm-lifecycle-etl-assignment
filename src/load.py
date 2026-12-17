import os
import sqlite3
from pathlib import Path

DB_PATH = "output/crm.db"
KEYS = {"leads": "lead_id", "activities": "activity_id", "opportunities": "opp_id",
        "orders": "order_id", "tickets": "ticket_id", "routed_leads": "lead_id"}


def format_dates(df):
    df = df.copy()
    for column in df.select_dtypes(include="datetime").columns:
        df[column] = df[column].dt.strftime("%Y-%m-%d")
    return df


def load(tables, db_path=DB_PATH):
    """Build a new database, then swap it in, so reruns never duplicate rows."""
    temp = db_path + ".tmp"
    Path(temp).unlink(missing_ok=True)
    con = sqlite3.connect(temp)
    try:
        for name, df in tables.items():
            format_dates(df).to_sql(name, con, index=False)
            if name in KEYS:
                con.execute(f"CREATE UNIQUE INDEX ux_{name} ON {name}({KEYS[name]})")
        con.commit()
    finally:
        con.close()
    os.replace(temp, db_path)


def export_queues(routed, folder="output/team_queues"):
    Path(folder).mkdir(parents=True, exist_ok=True)
    columns = ["lead_id", "first_name", "last_name", "email", "phone", "company",
               "stage", "priority", "score", "reason"]
    for team, group in routed.groupby("team"):
        queue = group.sort_values(["priority", "score", "lead_id"],
                                  ascending=[True, False, True])
        filename = team.lower().replace(" ", "_").replace("-", "_") + ".csv"
        queue[columns].to_csv(f"{folder}/{filename}", index=False)