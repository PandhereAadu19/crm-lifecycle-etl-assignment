import re
from datetime import datetime

import os

import pandas as pd

from src.extract import extract

TODAY = pd.Timestamp(os.getenv("RUN_DATE", "2026-11-16"))
COUNTRIES = {"in": "India", "india": "India", "us": "United States",
             "usa": "United States", "united states": "United States",
             "uk": "United Kingdom", "united kingdom": "United Kingdom",
             "germany": "Germany", "uae": "UAE"}


def clean_email(value):
    value = value.strip().lower()
    return value if re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value) else ""


def clean_phone(value):
    digits = re.sub(r"\D", "", value)
    return digits if len(digits) >= 10 else ""


def clean_date(value):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%d-%b-%Y"):
        try:
            return pd.Timestamp(datetime.strptime(value.strip(), fmt))
        except ValueError:
            pass
    return pd.NaT


def clean_amount(value):
    return pd.to_numeric(re.sub(r"[$,\s]", "", value), errors="coerce")


def transform(data):
    rejects = []

    def reject(table, df, mask, reason):
        for row in df[mask].to_dict("records"):
            rejects.append({"table": table, "reason": reason, "record": str(row)})
        return df[~mask].copy()

    leads = data["leads"].copy()
    leads["email"] = leads["email"].map(clean_email)
    leads["phone"] = leads["phone"].map(clean_phone)
    for column in ["first_name", "last_name"]:
        leads[column] = leads[column].str.strip().str.title()
    leads["country"] = leads["country"].map(
        lambda v: COUNTRIES.get(v.strip().lower(), "Unknown"))
    leads["lead_status"] = leads["lead_status"].str.strip().str.title()
    leads["company_size"] = pd.to_numeric(leads["company_size"], errors="coerce")
    leads["created_date"] = leads["created_date"].map(clean_date)
    leads = reject("leads", leads, leads["created_date"].isna(), "invalid created_date")
    leads = reject("leads", leads, (leads["email"] == "") & (leads["phone"] == ""),
                   "no valid email or phone")

    # De-duplicate by email: keep the earliest lead
    leads = leads.sort_values(["created_date", "lead_id"])
    has_email = leads["email"] != ""
    keeper = leads[has_email].groupby("email")["lead_id"].transform("first")
    id_map = dict(zip(leads.loc[has_email, "lead_id"], keeper))
    duplicate = leads["lead_id"].map(lambda i: id_map.get(i, i) != i)
    leads = reject("leads", leads, duplicate, "duplicate email (merged)")

    clean = {"leads": leads}
    date_columns = {"activities": ["activity_date"], "opportunities": ["close_date"],
                    "orders": ["order_date", "contract_end_date"],
                    "tickets": ["opened_date"]}
    for name, columns in date_columns.items():
        df = data[name].copy()
        df = reject(name, df, df.duplicated(), "repeated row")
        df["lead_id"] = df["lead_id"].replace(id_map)
        df = reject(name, df, ~df["lead_id"].isin(leads["lead_id"]),
                    "lead missing or rejected")
        for column in columns:
            df[column] = df[column].map(clean_date)
            df = reject(name, df, df[column].isna(), f"invalid {column}")
        if "amount" in df:
            df["amount"] = df["amount"].map(clean_amount)
            df = reject(name, df, df["amount"].isna(), "invalid amount")
        if name == "activities":
            df = reject(name, df, df["activity_date"] > TODAY, "future activity date")
        clean[name] = df

    for name, df in clean.items():
        print(f"transform {name}: {len(df)} clean rows")
    return clean, pd.DataFrame(rejects)


if __name__ == "__main__":
    _, rejected = transform(extract())
    rejected.to_csv("output/rejects.csv", index=False)
    print(f"rejected: {len(rejected)} rows")
    print(rejected.groupby(["table", "reason"]).size())