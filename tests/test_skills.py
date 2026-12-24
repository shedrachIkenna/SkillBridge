import pytest

from skillbridge.skills import parse_skills, extract_skills, ground

from types import SimpleNamespace as NS

CV = "Data analyst. Python and SQL daily; built dashboards in Power\nBI. Some C++ and R."


def test_parse_valid_reply():
    assert parse_skills('{"skills": ["Python", "SQL"]}') == ["Python", "SQL"]


def test_parse_removes_duplicates_and_extra_spaces():
    reply = '{"skills": ["Python", " python ", "Power  BI", ""]}'
    assert parse_skills(reply) == ["Python", "Power BI"]


@pytest.mark.parametrize("reply", ["not json", '["Python"]', '{"skills": "Python"}', '{"skills": [1]}'])
def test_parse_rejects_bad_replies(reply):
    with pytest.raises(ValueError):
        parse_skills(reply)


class FakeMessages:
    def __init__(self, reply: str, stop: str = "end_turn"):
        self.reply, self.stop, self.sent = reply, stop, None

    def create(self, **kwargs):
        self.sent = kwargs
        return NS(stop_reason=self.stop, content=[NS(type="text", text=self.reply)])


class FakePrompt:
    def format(self, cv_text: str) -> str:
        return f"<cv>{cv_text}</cv>"


def test_extract_sends_cv_and_parses_reply():
    msgs = FakeMessages('{"skills": ["Python"]}')
    skills = extract_skills("I use Python", client=NS(beta=NS(messages=msgs)), prompt=FakePrompt())
    assert skills == ["Python"]
    assert msgs.sent["messages"][0]["content"] == "<cv>I use Python</cv>"


def test_extract_raises_when_cut_off():
    msgs = FakeMessages('{"skills": ["Py', stop="max_tokens")
    with pytest.raises(RuntimeError):
        extract_skills("x", client=NS(beta=NS(messages=msgs)), prompt=FakePrompt())


def test_ground_keeps_skills_in_cv_ignoring_case_and_line_breaks():
    kept, dropped = ground(["python", "Power BI", "C++", "R"], CV)
    assert kept == ["python", "Power BI", "C++", "R"] and dropped == []


def test_ground_drops_invented_skills():
    kept, dropped = ground(["SQL", "Kubernetes"], CV)
    assert kept == ["SQL"] and dropped == ["Kubernetes"]


def test_ground_needs_whole_words():
    kept, dropped = ground(["Go", "Excel"], "Good excellent career")
    assert kept == [] and dropped == ["Go", "Excel"]