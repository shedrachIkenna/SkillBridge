import pytest

from skillbridge.skills import parse_skills


def test_parse_valid_reply():
    assert parse_skills('{"skills": ["Python", "SQL"]}') == ["Python", "SQL"]


def test_parse_removes_duplicates_and_extra_spaces():
    reply = '{"skills": ["Python", " python ", "Power  BI", ""]}'
    assert parse_skills(reply) == ["Python", "Power BI"]


@pytest.mark.parametrize("reply", ["not json", '["Python"]', '{"skills": "Python"}', '{"skills": [1]}'])
def test_parse_rejects_bad_replies(reply):
    with pytest.raises(ValueError):
        parse_skills(reply)