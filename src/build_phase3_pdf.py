"""Render the Phase 3 report from its English sections and generated figures."""

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

import build_phase1_pdf as common
from build_phase2_pdf import phase2_inline


ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "reports" / "phase3"
OUTPUT = ROOT / "reports" / "phase3.pdf"


def footer(canvas, doc) -> None:
    canvas.saveState()
    canvas.setFont("Arial", 8)
    canvas.setFillColor(colors.HexColor("#47596b"))
    canvas.drawString(0.7 * inch, 0.45 * inch, "NHANES Sleep and Supplement Project  /  Phase 3")
    canvas.drawRightString(7.8 * inch, 0.45 * inch, str(doc.page))
    canvas.restoreState()


def main() -> None:
    sections = sorted(SOURCE.glob("[0-9][0-9]_*.md"))
    if len(sections) != 6:
        raise ValueError(f"Expected six Phase 3 source sections, found {len(sections)}")
    common.inline = phase2_inline
    common.styles["TitleA"].fontSize = 17
    common.styles["TitleA"].leading = 20
    common.styles["H1A"].fontSize = 12
    common.styles["H1A"].leading = 15
    common.styles["BodyA"].leading = 11
    common.styles["BodyA"].spaceAfter = 5
    for heading in ("TitleA", "H1A", "H2A", "H3A"):
        common.styles[heading].keepWithNext = True
    story = [
        Paragraph("Phase 3 | Sampling, Estimation, and Inference", common.styles["TitleA"]),
        Paragraph("Dietary supplement use and usual sleep in NHANES August 2021-August 2023",
                  common.styles["CaptionA"]),
        Paragraph("The two primary duration comparisons were inconclusive after accounting for "
                  "multiple testing. The secondary analysis estimated a lower prevalence of weekday "
                  "short sleep among supplement users. The analyses incorporate the NHANES survey "
                  "weights, masked strata, and masked primary sampling units.", common.styles["BodyA"]),
    ]
    for index, path in enumerate(sections):
        story.append(PageBreak() if index else Spacer(1, 0.13 * inch))
        common.render_md(path, story)
        if path.name.startswith("04_"):
            story.extend([
                Paragraph("Reproducibility", common.styles["H1A"]),
                Paragraph(phase2_inline("From the project directory, run `python src/phase3_analysis.py` "
                                        "and `python src/build_phase3_pdf.py`. Use the original local XPT "
                                        "files documented in `data/README.md`. Aggregate results are in "
                                        "`reports/phase3/tables/`. The executed notebook is "
                                        "`notebooks/03_phase3_inference.ipynb`."), common.styles["BodyA"]),
            ])
    doc = SimpleDocTemplate(str(OUTPUT), pagesize=letter, leftMargin=0.68*inch,
                            rightMargin=0.68*inch, topMargin=0.65*inch, bottomMargin=0.7*inch,
                            title="NHANES Phase 3 Report", author="Statistics Course Project")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    print(f"Created {OUTPUT}")


if __name__ == "__main__":
    main()
