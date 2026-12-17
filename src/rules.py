import json
from pathlib import Path

import pandas as pd

from src.extract import extract
from src.transform import TODAY, transform

CONFIG = json.loads(Path("config/rules.json").read_text())


def days_ago(n):
    return TODAY - pd.Timedelta(days=n)


def decide(lead, score, activities, opps, orders, tickets):
    """Return (stage, team, priority, reason). First match wins."""
    unresolved = tickets[tickets["status"] != "Closed"]
    if ((unresolved["severity"] == "High") | (unresolved["status"] == "Escalated")).any():
        return "Support Risk", "Service", "P1", "Unresolved high or escalated ticket"

    if len(orders):
        end = orders["contract_end_date"].max()
        if end < TODAY:
            return "Churned", "Win-back", "P2", f"Contract ended {end.date()}"
        if end <= TODAY + pd.Timedelta(days=CONFIG["renewal_window_days"]):
            return "Renewal Due", "Renewals", "P1", f"Contract ends {end.date()}"
        if orders["order_date"].min() >= days_ago(CONFIG["onboarding_days"]):
            return "Onboarding", "Customer Success", "P2", "Recent first order"
        return "Active Customer", "Account Management", "P3", "Existing customer"

    big = lead["company_size"] >= CONFIG["enterprise_company_size"]
    open_opps = opps[~opps["stage"].isin(["Closed Won", "Closed Lost"])]
    if len(open_opps):
        if big or open_opps["amount"].max() >= CONFIG["enterprise_deal_amount"]:
            return "Opportunity", "Enterprise Sales", "P1", "Large open opportunity"
        return "Opportunity", "Inside Sales", "P2", "Open opportunity"

    if lead["lead_status"] in ("Lost", "Disqualified") or (opps["stage"] == "Closed Lost").any():
        return "Lost", "Reactivation", "P4", "Lost or disqualified"

    if score >= CONFIG["sql_score"]:
        team = "Enterprise Sales" if big else "Inside Sales"
        return "SQL", team, "P2", f"Score {score}"

    recent = (activities["activity_date"] >= days_ago(CONFIG["dormant_days"])).any()
    if lead["created_date"] < days_ago(CONFIG["dormant_days"]) and not recent:
        return "Dormant", "Reactivation", "P4", "Old lead with no recent activity"
    if score >= CONFIG["mql_score"]:
        return "MQL", "Marketing Nurture", "P3", f"Score {score}"
    return "Subscriber", "Marketing Nurture", "P4", f"Score {score}"


def route(clean):
    results = []
    for lead in clean["leads"].to_dict("records"):
        related = {name: clean[name][clean[name]["lead_id"] == lead["lead_id"]]
                   for name in ["activities", "opportunities", "orders", "tickets"]}
        acts = related["activities"]
        recent = acts[acts["activity_date"] >= days_ago(CONFIG["score_window_days"])]
        score = min(100, int(recent["activity_type"].map(CONFIG["points"]).fillna(0).sum()))
        stage, team, priority, reason = decide(
            lead, score, acts, related["opportunities"],
            related["orders"], related["tickets"])
        results.append({**lead, "score": score, "stage": stage, "team": team,
                        "priority": priority, "reason": reason,
                        "rules_version": CONFIG["version"]})
    return pd.DataFrame(results)


if __name__ == "__main__":
    clean, _ = transform(extract())
    routed = route(clean)
    print(routed["stage"].value_counts())
    print(routed["team"].value_counts())