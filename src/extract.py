import pandas as pd

FILES = ["leads", "activities", "opportunities", "orders", "tickets"]


def extract(folder="data/raw"):
    data = {}
    for name in FILES:
        data[name] = pd.read_csv(f"{folder}/{name}.csv", dtype=str).fillna("")
        print(f"extract {name}: {len(data[name])} rows")
    return data