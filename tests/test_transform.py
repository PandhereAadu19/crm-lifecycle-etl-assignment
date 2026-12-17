import pandas as pd

from src.extract import extract
from src.transform import clean_amount, clean_date, clean_email, clean_phone, transform


def test_field_cleaning():
    assert clean_email("  A@B.COM ") == "a@b.com"
    assert clean_email("not-an-email") == ""
    assert clean_phone("12345") == ""
    assert clean_amount("$24,000") == 24000
    assert clean_date("27/10/2026") == pd.Timestamp("2026-10-27")
    assert clean_date("25-Dec-2026") == pd.Timestamp("2026-12-25")


def test_duplicates_are_merged_and_nothing_is_lost():
    data = extract()
    clean, rejects = transform(data)
    emails = clean["leads"]["email"]
    assert not emails[emails != ""].duplicated().any()
    for name, raw in data.items():
        assert len(raw) == len(clean[name]) + (rejects["table"] == name).sum()


def test_children_belong_to_a_clean_lead():
    clean, _ = transform(extract())
    for name in ["activities", "opportunities", "orders", "tickets"]:
        assert clean[name]["lead_id"].isin(clean["leads"]["lead_id"]).all()