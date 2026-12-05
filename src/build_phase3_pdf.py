"""Render the Phase 3 report from its English sections and generated figures."""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.platypus import PageBreak, SimpleDocTemplate

import build_phase1_pdf as common
from build_phase2_pdf import phase2_inline


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reports" / "phase3"
OUTPUT = ROOT / "reports" / "phase3.pdf"


def footer(canvas, doc) -> None:
    canvas.saveState()
    canvas.setStrokeColor(colors.HexColor("#dce6f1"))
    canvas.setLineWidth(0.65)
    canvas.line(0.7 * inch, 0.61 * inch, 7.8 * inch, 0.61 * inch)
    canvas.setFont("Arial", 8)
    canvas.setFillColor(colors.HexColor("#47596b"))
    canvas.drawString(0.7 * inch, 0.45 * inch, "NHANES Sleep and Supplement Project  /  Phase 3")
    canvas.drawRightString(7.8 * inch, 0.45 * inch, str(doc.page))
    canvas.restoreState()


def main() -> None:
    sections = sorted(SOURCE.glob("[0-9][0-9]_*.md"))
    if len(sections) != 8:
        raise ValueError(f"Expected eight Phase 3 report sections, found {len(sections)}")
    common.inline = phase2_inline
    common.styles["TitleA"].fontSize = 17
    common.styles["TitleA"].leading = 20
    common.styles["H1A"].fontSize = 12
    common.styles["H1A"].leading = 15
    common.styles["BodyA"].leading = 11
    common.styles["BodyA"].spaceAfter = 5
    for heading in ("TitleA", "H1A", "H2A", "H3A"):
        common.styles[heading].keepWithNext = True
    story = []
    for index, path in enumerate(sections):
        if index:
            story.append(PageBreak())
        common.render_md(path, story)
    doc = SimpleDocTemplate(str(OUTPUT), pagesize=letter, leftMargin=0.68*inch,
                            rightMargin=0.68*inch, topMargin=0.65*inch, bottomMargin=0.7*inch,
                            title="NHANES Phase 3 Report", author="Statistics Course Project")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    main()
