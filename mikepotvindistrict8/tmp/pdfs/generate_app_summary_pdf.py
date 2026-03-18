from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.platypus import Paragraph


ROOT = Path(__file__).resolve().parents[2]
OUTPUT = ROOT / "output" / "pdf" / "mikepotvin-app-summary.pdf"


TITLE = "Mike Potvin District 8 App Summary"
SUBTITLE = "One-page repo-backed summary"

WHAT_IT_IS = (
    "A static bilingual councillor website for Mike Potvin, District 8, built to publish "
    "priorities, services, updates, events, documents, and contact information. The repo "
    "packages a single front end with HTML, CSS, JavaScript, and campaign asset files."
)

WHO_ITS_FOR = (
    "Primary persona: Pointe-Claire District 8 residents, families, businesses, and community "
    "members who need local updates, service links, public documents, and a direct contact path "
    "to the councillor."
)

FEATURES = [
    "Bilingual EN/FR interface with language state saved in localStorage.",
    "Sectioned landing page for priorities, about, services, events, updates, gallery, documents, maps, and contact.",
    "Data-driven cards and copy rendered from assets/js/content.js.",
    "Upcoming events list plus a monthly calendar that highlights event dates.",
    "Public document cards with image previews and linked PDF downloads.",
    "Contact form with client-side validation and a mailto email handoff.",
    "Responsive navigation, skip link, and scroll-triggered reveal animations.",
]

HOW_IT_WORKS = [
    "UI shell: index.html defines all visible sections, placeholders, and script/style includes.",
    "Content source: assets/js/content.js exposes window.SITE_CONTENT with English and French strings plus arrays for cards, events, gallery, and materials.",
    "Client logic: assets/js/app.js reads SITE_CONTENT, applies data-i18n labels, renders lists/cards/calendar, stores language choice, and handles the form and reveal effects.",
    "Presentation: assets/css/styles.css supplies the visual system and responsive layout.",
    "Static assets: assets/imports/ contains the portrait, brochure/sign previews, and downloadable PDFs used by the page.",
    "External dependencies: Google Fonts is loaded from fonts.googleapis.com; outbound links point to Pointe-Claire, STM, and Google Maps.",
    "Data flow: browser loads HTML -> CSS/fonts -> content.js seeds data -> app.js renders DOM and binds interactions.",
    "Backend/API: Not found in repo. Build tool/dev server/deployment config: Not found in repo.",
]

HOW_TO_RUN = [
    "1. Open index.html in a browser. No package manifest, build command, or install step was found in repo.",
    "2. Edit assets/js/content.js to update English/French copy, cards, events, gallery, or materials, then refresh.",
    "3. Contact submission backend: Not found in repo. Current behavior opens the user's email app via mailto.",
]


def fit_text(c, text, max_width, font_name="Helvetica-Bold", max_size=22, min_size=16):
    size = max_size
    while size >= min_size:
        if stringWidth(text, font_name, size) <= max_width:
            return size
        size -= 0.5
    return min_size


def draw_paragraph(c, text, style, x, y, width):
    paragraph = Paragraph(text, style)
    _, height = paragraph.wrap(width, 1000)
    paragraph.drawOn(c, x, y - height)
    return y - height


def draw_box(c, x, top_y, width, height, fill):
    c.saveState()
    c.setFillColor(fill)
    c.setStrokeColor(fill)
    c.roundRect(x, top_y - height, width, height, 12, fill=1, stroke=0)
    c.restoreState()


def draw_section(c, title, items, x, top_y, width, styles, box_fill):
    gap = 6
    inner = 12

    probe_height = 0
    for item in items:
        paragraph = Paragraph(item, styles["body"])
        _, h = paragraph.wrap(width - (inner * 2), 1000)
        probe_height += h + gap
    title_p = Paragraph(title, styles["section"])
    _, title_h = title_p.wrap(width - (inner * 2), 1000)
    total_h = inner + title_h + 8 + probe_height + inner - gap

    draw_box(c, x, top_y, width, total_h, box_fill)
    title_p.drawOn(c, x + inner, top_y - inner - title_h)

    cursor = top_y - inner - title_h - 8
    for item in items:
      paragraph = Paragraph(item, styles["body"])
      _, h = paragraph.wrap(width - (inner * 2), 1000)
      paragraph.drawOn(c, x + inner, cursor - h)
      cursor -= h + gap

    return top_y - total_h


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    from reportlab.pdfgen import canvas

    c = canvas.Canvas(str(OUTPUT), pagesize=letter)
    width, height = letter

    margin = 0.45 * inch
    gap = 0.22 * inch
    header_h = 1.08 * inch
    col_w = (width - (margin * 2) - gap) / 2
    left_x = margin
    right_x = margin + col_w + gap
    top_y = height - margin

    styles = getSampleStyleSheet()
    styles.add(
        ParagraphStyle(
            name="SummaryBody",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=8.45,
            leading=10.1,
            textColor=colors.HexColor("#20262d"),
            spaceAfter=0,
        )
    )
    styles.add(
        ParagraphStyle(
            name="SummarySection",
            parent=styles["Heading2"],
            fontName="Helvetica-Bold",
            fontSize=10.25,
            leading=11.8,
            textColor=colors.HexColor("#8f2a2c"),
            spaceAfter=0,
        )
    )
    styles.add(
        ParagraphStyle(
            name="SummaryLead",
            parent=styles["BodyText"],
            fontName="Helvetica",
            fontSize=9.2,
            leading=11.0,
            textColor=colors.HexColor("#33404d"),
            spaceAfter=0,
        )
    )

    palette = {
        "bg": colors.HexColor("#f4f5f7"),
        "text": colors.HexColor("#20262d"),
        "muted": colors.HexColor("#5c6670"),
        "accent": colors.HexColor("#b6383a"),
        "left": colors.HexColor("#ffffff"),
        "right": colors.HexColor("#f9f1f1"),
    }

    c.setFillColor(palette["bg"])
    c.rect(0, 0, width, height, fill=1, stroke=0)

    c.setFillColor(colors.white)
    c.roundRect(margin, top_y - header_h, width - (margin * 2), header_h, 16, fill=1, stroke=0)
    c.setFillColor(palette["accent"])
    c.rect(margin, top_y - 0.22 * inch, width - (margin * 2), 0.06 * inch, fill=1, stroke=0)

    title_size = fit_text(c, TITLE, width - (margin * 2) - 20)
    c.setFillColor(palette["text"])
    c.setFont("Helvetica-Bold", title_size)
    c.drawString(margin + 12, top_y - 0.47 * inch, TITLE)

    c.setFont("Helvetica", 9)
    c.setFillColor(palette["muted"])
    c.drawString(margin + 12, top_y - 0.71 * inch, SUBTITLE)

    lead_y = top_y - header_h - 0.12 * inch
    lead_style = styles["SummaryLead"]
    body_style = styles["SummaryBody"]
    section_style = styles["SummarySection"]

    left_cursor = lead_y
    right_cursor = lead_y

    left_cursor = draw_section(
        c,
        "What It Is",
        [WHAT_IT_IS],
        left_x,
        left_cursor,
        col_w,
        {"body": lead_style, "section": section_style},
        palette["left"],
    ) - 10
    left_cursor = draw_section(
        c,
        "Who It's For",
        [WHO_ITS_FOR],
        left_x,
        left_cursor,
        col_w,
        {"body": body_style, "section": section_style},
        palette["left"],
    ) - 10
    draw_section(
        c,
        "What It Does",
        [f"- {item}" for item in FEATURES],
        left_x,
        left_cursor,
        col_w,
        {"body": body_style, "section": section_style},
        palette["left"],
    )

    right_cursor = draw_section(
        c,
        "How It Works",
        [f"- {item}" for item in HOW_IT_WORKS],
        right_x,
        right_cursor,
        col_w,
        {"body": body_style, "section": section_style},
        palette["right"],
    ) - 10
    draw_section(
        c,
        "How To Run",
        HOW_TO_RUN,
        right_x,
        right_cursor,
        col_w,
        {"body": body_style, "section": section_style},
        palette["right"],
    )

    footer = "Source basis: README.md, index.html, assets/js/content.js, assets/js/app.js, assets/css/styles.css"
    c.setFont("Helvetica", 7.6)
    c.setFillColor(palette["muted"])
    c.drawString(margin, 0.24 * inch, footer)

    c.showPage()
    c.save()
    print(OUTPUT)


if __name__ == "__main__":
    main()
