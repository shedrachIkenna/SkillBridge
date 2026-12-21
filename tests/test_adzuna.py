from skillbridge.adzuna import parse_ad
from skillbridge import adzuna 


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

def test_fetch_stops_on_short_page(monkeypatch):
    calls = []

    def fake_get_json(path, params):
        calls.append(path)
        n = 50 if path == "search/1" else 10
        return {"results": [{"id": i} for i in range(n)]}

    monkeypatch.setattr(adzuna, "get_json", fake_get_json)
    ads = adzuna.fetch_category("it-jobs", pages=5, pause=0)
    assert len(ads) == 60
    assert calls == ["search/1", "search/2"]