import pytest

from skillbridge.skills import parse_skills, extract_skills

from types import SimpleNamespace as NS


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