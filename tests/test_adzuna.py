from skillbridge.adzuna import parse_ad


def test_predicted_flag_is_real_bool():
    assert parse_ad({"id": 1, "salary_is_predicted": "0"})["salary_is_predicted"] is False
    assert parse_ad({"id": 1, "salary_is_predicted": "1"})["salary_is_predicted"] is True
    assert parse_ad({"id": 1, "salary_is_predicted": 0})["salary_is_predicted"] is False


def test_missing_flag_is_unknown_not_false():
    assert parse_ad({"id": 1})["salary_is_predicted"] is None


def test_missing_nested_fields_do_not_crash():
    row = parse_ad({"id": 7, "company": None})
    assert row["company"] is None and row["location"] is None
    assert row["id"] == "7"