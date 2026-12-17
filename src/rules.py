import pandas as pd

from src.extract import extract
from src.transform import TODAY, transform

POINTS = {"demo_request": 30, "meeting": 20, "form_submit": 15,
          "call": 10, "web_visit": 3, "email_open": 2}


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
        if end <= TODAY + pd.Timedelta(days=90):
            return "Renewal Due", "Renewals", "P1", f"Contract ends {end.date()}"
        if orders["order_date"].min() >= days_ago(90):
            return "Onboarding", "Customer Success", "P2", "First order in last 90 days"
        return "Active Customer", "Account Management", "P3", "Existing customer"

    big = lead["company_size"] >= 500
    open_opps = opps[~opps["stage"].isin(["Closed Won", "Closed Lost"])]
    if len(open_opps):
        if big or open_opps["amount"].max() >= 50000:
            return "Opportunity", "Enterprise Sales", "P1", "Large open opportunity"
        return "Opportunity", "Inside Sales", "P2", "Open opportunity"

    if lead["lead_status"] in ("Lost", "Disqualified") or (opps["stage"] == "Closed Lost").any():
        return "Lost", "Reactivation", "P4", "Lost or disqualified"

    if score >= 60:
        team = "Enterprise Sales" if big else "Inside Sales"
        return "SQL", team, "P2", f"Score {score}"

    recent = (activities["activity_date"] >= days_ago(180)).any()
    if lead["created_date"] < days_ago(180) and not recent:
        return "Dormant", "Reactivation", "P4", "No activity in 180 days"
    if score >= 30:
        return "MQL", "Marketing Nurture", "P3", f"Score {score}"
    return "Subscriber", "Marketing Nurture", "P4", f"Score {score}"


def route(clean):
    results = []
    for lead in clean["leads"].to_dict("records"):
        related = {name: clean[name][clean[name]["lead_id"] == lead["lead_id"]]
                   for name in ["activities", "opportunities", "orders", "tickets"]}
        acts = related["activities"]
        recent = acts[acts["activity_date"] >= days_ago(90)]
        score = min(100, int(recent["activity_type"].map(POINTS).fillna(0).sum()))
        stage, team, priority, reason = decide(
            lead, score, acts, related["opportunities"],
            related["orders"], related["tickets"])
        results.append({**lead, "score": score, "stage": stage, "team": team,
                        "priority": priority, "reason": reason})
    return pd.DataFrame(results)


if __name__ == "__main__":
    clean, _ = transform(extract())
    routed = route(clean)
    print(routed["stage"].value_counts())
    print(routed["team"].value_counts())