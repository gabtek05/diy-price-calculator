"""Shopping-list PDF export, built with reportlab (pure Python, no system
graphics libraries required — unlike e.g. WeasyPrint) so it runs reliably
across dev/CI/deploy environments without extra native dependencies.
"""

from datetime import UTC, datetime
from io import BytesIO

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.db.models.project import Project

CATEGORY_LABELS = {
    "gros_oeuvre": "Gros œuvre",
    "second_oeuvre": "Second œuvre",
    "finitions": "Finitions",
    "outillage": "Outillage",
}

PROJECT_TYPE_LABELS = {
    "peinture": "Peinture",
    "carrelage": "Carrelage",
    "parquet": "Parquet",
    "isolation": "Isolation",
    "placo": "Placo",
}


def _group_by_category(project: Project) -> dict[str, list]:
    groups: dict[str, list] = {}
    for pm in sorted(project.materials, key=lambda m: m.material_template.name):
        groups.setdefault(pm.material_template.category, []).append(pm)
    return groups


def generate_shopping_list_pdf(project: Project) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        leftMargin=2 * cm,
        rightMargin=2 * cm,
    )
    styles = getSampleStyleSheet()
    note_style = ParagraphStyle(
        "Note", parent=styles["BodyText"], fontSize=8, textColor=colors.grey
    )

    story = [
        Paragraph(project.name, styles["Title"]),
        Paragraph(
            f"{PROJECT_TYPE_LABELS.get(project.type.value, project.type.value)}"
            + (f" · {project.location_postal_code}" if project.location_postal_code else ""),
            styles["Normal"],
        ),
        Paragraph(
            f"Généré le {datetime.now(UTC).strftime('%d/%m/%Y')}",
            styles["Normal"],
        ),
        Spacer(1, 1 * cm),
    ]

    groups = _group_by_category(project)
    if not groups:
        story.append(Paragraph("Aucun matériau calculé pour ce projet.", styles["Normal"]))
    for category, materials in groups.items():
        story.append(Paragraph(CATEGORY_LABELS.get(category, category), styles["Heading2"]))
        rows = [["", "Quantité", "Matériau"]]
        for pm in materials:
            # Standard PDF fonts (Helvetica/WinAnsi) don't cover Unicode
            # checkbox glyphs (☑/☐) reliably — use plain ASCII instead.
            checkbox = "[x]" if pm.is_purchased else "[ ]"
            name_cell = [Paragraph(pm.material_template.name, styles["BodyText"])]
            if pm.user_notes:
                name_cell.append(Paragraph(f"Note : {pm.user_notes}", note_style))
            rows.append([checkbox, f"{pm.quantity:g} {pm.unit}", name_cell])

        table = Table(rows, colWidths=[1 * cm, 3 * cm, 12 * cm])
        table.setStyle(
            TableStyle(
                [
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("LINEBELOW", (0, 0), (-1, 0), 0.5, colors.grey),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 6),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ]
            )
        )
        story.append(table)
        story.append(Spacer(1, 0.6 * cm))

    story.append(Spacer(1, 1 * cm))
    story.append(
        Paragraph(
            "Les prix et quantités sont des estimations basées sur des ratios standards du "
            "secteur ; vérifiez les besoins réels avant achat.",
            note_style,
        )
    )

    doc.build(story)
    return buffer.getvalue()
