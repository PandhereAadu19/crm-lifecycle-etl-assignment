import pandas as pd

from src.rules import CONFIG, decide
from src.transform import TODAY

LEAD = {"company_size": 50, "lead_status": "New", "created_date": TODAY}


def day(offset):
    return TODAY + pd.Timedelta(days=offset)


def run(score=0, lead=LEAD, opps=(), orders=(), tickets=()):
    return decide(
        lead, score,
        pd.DataFrame(columns=["activity_date"]),
        pd.DataFrame(list(opps), columns=["stage", "amount"]),
        pd.DataFrame(list(orders), columns=["order_date", "contract_end_date"]),
        pd.DataFrame(list(tickets), columns=["status", "severity"]))


def test_support_risk_beats_renewal():
    result = run(orders=[(day(-300), day(30))], tickets=[("Open", "High")])
    assert result[:2] == ("Support Risk", "Service")


def test_renewal_and_churn():
    assert run(orders=[(day(-300), day(30))])[0] == "Renewal Due"
    assert run(orders=[(day(-400), day(-1))])[0] == "Churned"


def test_large_opportunity_goes_to_enterprise():
    assert run(opps=[("Proposal", 60000)])[1] == "Enterprise Sales"
    assert run(opps=[("Proposal", 8000)])[1] == "Inside Sales"


def test_score_thresholds():
    assert run(score=60)[0] == "SQL"
    assert run(score=59)[0] == "MQL"
    assert run(score=29)[0] == "Subscriber"


def test_old_silent_lead_is_dormant():
    old = {**LEAD, "created_date": day(-200)}
    assert run(lead=old)[0] == "Dormant"
    
def test_sql_threshold_comes_from_config(monkeypatch):
    monkeypatch.setitem(CONFIG, "sql_score", 70)
    assert run(score=65)[0] == "MQL"