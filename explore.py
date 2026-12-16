import pandas as pd

for name in ["leads", "activities", "opportunities", "orders", "tickets"]:
    df = pd.read_csv(f"data/raw/{name}.csv", dtype=str)
    print(f"\n=== {name} {df.shape}")
    print(df.head())
    print("Blank values:\n", df.isna().sum())
    print("Duplicate rows:", df.duplicated().sum())

leads = pd.read_csv("data/raw/leads.csv", dtype=str)
print("\nDuplicate emails:", leads["email"].str.strip().str.lower().dropna().duplicated().sum())
print(leads["country"].value_counts())
print(leads["lead_status"].value_counts())