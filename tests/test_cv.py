import pytest
from fpdf import FPDF

from skillbridge.cv import clean_text, pdf_to_text


def make_pdf(text: str = "") -> bytes:
    pdf = FPDF()
    pdf.add_page()
    if text:
        pdf.set_font("Helvetica", size=12)
        pdf.multi_cell(0, 10, text)
    return bytes(pdf.output())


def test_pdf_to_text_reads_words():
    text = pdf_to_text(make_pdf("Skills: Python, SQL and Power BI"))
    assert "Python" in text and "Power BI" in text


def test_not_a_pdf_raises():
    with pytest.raises(ValueError):
        pdf_to_text(b"hello, I am not a PDF")


def test_pdf_without_text_raises():
    with pytest.raises(ValueError):
        pdf_to_text(make_pdf())


def test_clean_text_squeezes_spaces_and_blank_lines():
    assert clean_text("a   b\n\n\n\nc\x00") == "a b\n\nc"