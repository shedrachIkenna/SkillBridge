"""Turn the synthetic CV text files into PDFs in data/cvs (local, git ignored)."""
from pathlib import Path

from fpdf import FPDF

SRC = Path("tests/fixtures/cvs")
OUT = Path("data/cvs")


def plain(pdf: FPDF, lines: list[str]) -> None:
    pdf.multi_cell(0, 5, "\n".join(lines))


def two_columns(pdf: FPDF, lines: list[str]) -> None:
    for line in lines:
        left, _, right = line.partition(" | ")
        pdf.cell(95, 5, left.strip())
        pdf.cell(95, 5, right.strip(), new_x="LMARGIN", new_y="NEXT")


def scanned(pdf: FPDF, lines: list[str]) -> None:
    for y in range(20, 200, 8):
        pdf.line(20, y, 190, y)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for src in sorted(SRC.glob("cv_*.txt")):
        lines = [l for l in src.read_text().splitlines() if not l.startswith("#")]
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Helvetica", size=10)
        layout = two_columns if "two_column" in src.stem else scanned if "scanned" in src.stem else plain
        layout(pdf, lines)
        pdf.output(str(OUT / f"{src.stem}.pdf"))
        print("made", f"{src.stem}.pdf", f"({layout.__name__})")


if __name__ == "__main__":
    main()