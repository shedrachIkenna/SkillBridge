import numpy as np
import pandas as pd
import logging
import pytest
from fastapi.testclient import TestClient
from fpdf import FPDF

import skillbridge.api as api
from skillbridge.embed_client import EndpointWarming
from skillbridge.match import JobIndex


def make_pdf(text: str) -> bytes:
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.multi_cell(0, 10, text)
    return bytes(pdf.output())


@pytest.fixture
def client(monkeypatch):
    jobs = pd.DataFrame({"id": ["a", "b"], "title": ["Data analyst", "Nurse"],
                         "company": ["X", "Y"], "location": ["Leeds", "York"],
                         "salary_min": [None, None], "salary_max": [None, None],
                         "salary_is_predicted": [None, None], "url": ["u1", "u2"]})
    index = JobIndex(jobs, np.array([[1.0, 0.0], [0.0, 1.0]], dtype=np.float32))
    monkeypatch.setattr(api, "load_index", lambda path: index)
    monkeypatch.setattr(api, "load_prompt", lambda: None)
    monkeypatch.setattr(api, "extract_skills", lambda text: ["Python", "Kubernetes"])
    monkeypatch.setattr(api, "embed_remote", lambda texts: [[1.0, 0.0]])
    with TestClient(api.app) as c:
        yield c


def upload(client, data: bytes):
    return client.post("/match", files={"file": ("cv.pdf", data, "application/pdf")})


def test_health(client):
    assert client.get("/health").json() == {"status": "ok", "jobs": 2}


def test_match_grounds_skills_and_ranks_jobs(client):
    body = upload(client, make_pdf("I use Python and SQL")).json()
    assert body["skills"] == ["Python"]          # Kubernetes is not in the CV
    assert [m["id"] for m in body["matches"]] == ["a", "b"]


def test_not_a_pdf_is_400(client):
    assert upload(client, b"not a pdf").status_code == 400


def test_no_skills_returns_message(client, monkeypatch):
    monkeypatch.setattr(api, "extract_skills", lambda text: [])
    body = upload(client, make_pdf("Hard working and friendly")).json()
    assert body["matches"] == [] and "No hard skills" in body["message"]


def test_warming_is_503_with_retry_after(client, monkeypatch):
    def warming(texts):
        raise EndpointWarming("waking up")
    monkeypatch.setattr(api, "embed_remote", warming)
    resp = upload(client, make_pdf("I use Python"))
    assert resp.status_code == 503 and resp.headers["Retry-After"] == "60"


def test_cv_text_never_logged_printed_or_returned(client, caplog, capsys):
    caplog.set_level(logging.DEBUG)
    marker = "Zyxquorbit Plimsoll, 12 Fake Street"   # stands in for personal details
    resp = upload(client, make_pdf(f"{marker}. I use Python"))
    out = capsys.readouterr()
    assert resp.status_code == 200
    for place in (caplog.text, out.out, out.err, resp.text):
        assert "Zyxquorbit" not in place