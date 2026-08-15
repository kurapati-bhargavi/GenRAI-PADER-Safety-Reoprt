import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak
)
from reportlab.lib.units import mm


BASE_DIR = os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))
)

MD_PATH = os.path.join(
    BASE_DIR,
    "output",
    "final_pader.md"
)

PDF_PATH = os.path.join(
    BASE_DIR,
    "output",
    "final_padder.pdf"
)


def markdown_to_pdf():

    if not os.path.exists(MD_PATH):
        raise FileNotFoundError(
            f"Markdown file not found: {MD_PATH}"
        )

    print("Reading:", MD_PATH)

    with open(
        MD_PATH,
        "r",
        encoding="utf-8"
    ) as f:
        text = f.read()

    if not text.strip():
        raise ValueError(
            "final_pader.md is empty!"
        )

    print(
        f"Markdown characters: {len(text)}"
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "TitleCustom",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=18,
        leading=22,
        spaceAfter=15
    )

    h1_style = ParagraphStyle(
        "H1Custom",
        parent=styles["Heading1"],
        fontSize=15,
        leading=19,
        spaceBefore=12,
        spaceAfter=8
    )

    h2_style = ParagraphStyle(
        "H2Custom",
        parent=styles["Heading2"],
        fontSize=12,
        leading=16,
        spaceBefore=10,
        spaceAfter=6
    )

    body_style = ParagraphStyle(
        "BodyCustom",
        parent=styles["BodyText"],
        fontSize=9.5,
        leading=14,
        spaceAfter=6
    )

    bullet_style = ParagraphStyle(
        "BulletCustom",
        parent=body_style,
        leftIndent=15,
        firstLineIndent=-8
    )

    document = SimpleDocTemplate(
        PDF_PATH,
        pagesize=A4,
        rightMargin=18 * mm,
        leftMargin=18 * mm,
        topMargin=18 * mm,
        bottomMargin=18 * mm
    )

    story = []

    lines = text.splitlines()

    first_heading = True

    for line in lines:

        line = line.strip()

        if not line:
            story.append(Spacer(1, 5))
            continue

        # Markdown headings
        if line.startswith("# "):

            content = line[2:].strip()

            if first_heading:
                story.append(
                    Paragraph(
                        content,
                        title_style
                    )
                )
                first_heading = False
            else:
                story.append(
                    Paragraph(
                        content,
                        h1_style
                    )
                )

        elif line.startswith("## "):

            content = line[3:].strip()

            story.append(
                Paragraph(
                    content,
                    h1_style
                )
            )

        elif line.startswith("### "):

            content = line[4:].strip()

            story.append(
                Paragraph(
                    content,
                    h2_style
                )
            )

        elif line.startswith("- "):

            content = line[2:].strip()

            # Basic bold Markdown support
            content = content.replace(
                "**",
                "<b>",
                1
            )

            if "<b>" in content:
                content = content.replace(
                    "**",
                    "</b>",
                    1
                )

            story.append(
                Paragraph(
                    "• " + content,
                    bullet_style
                )
            )

        elif line == "---":

            story.append(
                Spacer(1, 10)
            )

        else:

            # Basic bold Markdown
            content = line.replace(
                "**",
                "<b>",
                1
            )

            if "<b>" in content:
                content = content.replace(
                    "**",
                    "</b>",
                    1
                )

            story.append(
                Paragraph(
                    content,
                    body_style
                )
            )

    print("Creating PDF...")

    document.build(story)

    print()
    print("====================================")
    print("PDF GENERATED SUCCESSFULLY")
    print("====================================")
    print()
    print("Saved to:")
    print(PDF_PATH)


if __name__ == "__main__":
    markdown_to_pdf()