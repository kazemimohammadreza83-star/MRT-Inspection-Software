
from pathlib import Path

import arabic_reshaper
from bidi.algorithm import get_display

from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT, TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


from io import BytesIO
from datetime import date
from xml.sax.saxutils import escape

from sqlalchemy import select, or_

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_RIGHT, TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from database.connection import SessionLocal
from database.models import (
    OperatorDB,
    CablewayLineDB,
    CableDB,
    LineCableAssignmentDB,
    InspectionDB,
    AnalysisResultDB,
)

from utils.date_utils import to_jalali


# ==========================================
# Font Configuration
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
FONT_DIR = PROJECT_ROOT / "assets" / "fonts"

REGULAR_FONT = FONT_DIR / "Vazirmatn-Regular.ttf"
BOLD_FONT = FONT_DIR / "Vazirmatn-Bold.ttf"




def register_pdf_fonts():
    """Register Persian fonts for PDF generation."""

    if not REGULAR_FONT.exists():
        raise FileNotFoundError(
            f"Regular font not found: {REGULAR_FONT}"
        )

    if not BOLD_FONT.exists():
        raise FileNotFoundError(
            f"Bold font not found: {BOLD_FONT}"
        )

    registered_fonts = pdfmetrics.getRegisteredFontNames()

    if "Vazirmatn" not in registered_fonts:
        pdfmetrics.registerFont(
            TTFont("Vazirmatn", str(REGULAR_FONT))
        )

    if "Vazirmatn-Bold" not in registered_fonts:
        pdfmetrics.registerFont(
            TTFont("Vazirmatn-Bold", str(BOLD_FONT))
        )

    # Register regular font family.
    pdfmetrics.registerFontFamily(
        "Vazirmatn",
        normal="Vazirmatn",
        bold="Vazirmatn-Bold",
        italic="Vazirmatn",
        boldItalic="Vazirmatn-Bold",
    )

    # Register bold font family.
    pdfmetrics.registerFontFamily(
        "Vazirmatn-Bold",
        normal="Vazirmatn-Bold",
        bold="Vazirmatn-Bold",
        italic="Vazirmatn-Bold",
        boldItalic="Vazirmatn-Bold",
    )




def prepare_persian_text(text: str) -> str:
    """Shape Persian characters and apply right-to-left ordering."""

    reshaped_text = arabic_reshaper.reshape(str(text))
    return get_display(reshaped_text)





def _make_pdf_paragraph(value, style):
    """Convert a value into a Persian-compatible PDF paragraph."""

    safe_text = escape(str(value))
    return Paragraph(prepare_persian_text(safe_text), style)


def generate_inspection_report(
    line_id: str,
    start_date: date,
    end_date: date,
) -> bytes:
    """Generate a PDF report for inspections of a cableway line."""
    register_pdf_fonts()

    if start_date > end_date:
        raise ValueError("تاریخ پایان باید بعد از تاریخ شروع باشد.")

    if end_date > date.today():
        raise ValueError("تاریخ پایان نمی‌تواند در آینده باشد.")

    with SessionLocal() as session:

        line = session.get(CablewayLineDB, line_id)

        if line is None:
            raise ValueError("خط کابل موردنظر پیدا نشد.")

        operator = session.get(OperatorDB, line.operator_id)

        assignments = session.scalars(
            select(LineCableAssignmentDB).where(
                LineCableAssignmentDB.line_id == line_id
            )
        ).all()

        cable_ids = list({
            assignment.cable_id for assignment in assignments
        })

        if not cable_ids:
            raise ValueError("برای این خط هیچ کابلی ثبت نشده است.")

        from sqlalchemy import and_, or_

        # Get inspections only during the cable assignment period.
        inspections = session.scalars(
            select(InspectionDB)
            .join(
                LineCableAssignmentDB,
                InspectionDB.cable_id == LineCableAssignmentDB.cable_id,
            )
            .where(
                LineCableAssignmentDB.line_id == line_id,
                InspectionDB.inspection_date.is_not(None),
                InspectionDB.inspection_date >= start_date,
                InspectionDB.inspection_date <= end_date,
                or_(
                    LineCableAssignmentDB.installed_at.is_(None),
                    LineCableAssignmentDB.installed_at <= InspectionDB.inspection_date,
                ),
                or_(
                    LineCableAssignmentDB.removed_at.is_(None),
                    LineCableAssignmentDB.removed_at >= InspectionDB.inspection_date,
                ),
            )
            .distinct()
            .order_by(InspectionDB.inspection_date)
        ).all()

        if not inspections:
            raise ValueError(
                "در بازه زمانی انتخاب‌شده هیچ بازرسی ثبت نشده است."
            )

        inspection_ids = [item.id for item in inspections]

        results = session.scalars(
            select(AnalysisResultDB).where(
                AnalysisResultDB.inspection_id.in_(inspection_ids)
            )
        ).all()

        cables = {
            cable.id: cable
            for cable in session.scalars(
                select(CableDB).where(CableDB.id.in_(cable_ids))
            ).all()
        }

        results_by_inspection = {}

        for result in results:
            results_by_inspection.setdefault(
                result.inspection_id, []
            ).append(result)

        # Build report content while database objects are available.
        report_operator = operator.name if operator else "—"
        report_line = line.name

        report_rows = []

        for inspection in inspections:

            cable = cables.get(inspection.cable_id)
            cable_name = (
                cable.designation
                if cable and cable.designation
                else "—"
            )

            inspection_results = results_by_inspection.get(
                inspection.id, []
            )

            if not inspection_results:
                report_rows.append([
                    inspection.id,
                    cable_name,
                    to_jalali(inspection.inspection_date),
                    "—",
                    "—",
                ])
                continue

            for result in inspection_results:
                max_lma = (
                    f"{result.max_lma:.2f}%"
                    if result.max_lma is not None
                    else "—"
                )

                cable_status = result.cable_status or "—"

                report_rows.append([
                    inspection.id,
                    cable_name,
                    to_jalali(inspection.inspection_date),
                    max_lma,
                    cable_status,
                ])

    # Create PDF after extracting all required database information.
    output = BytesIO()

    document = SimpleDocTemplate(
        output,
        pagesize=A4,
        rightMargin=35,
        leftMargin=35,
        topMargin=40,
        bottomMargin=40,
    )

    title_style = ParagraphStyle(
        "ReportTitle",
        fontName="Vazirmatn-Bold",
        fontSize=17,
        leading=28,
        alignment=TA_CENTER,
        textColor=colors.HexColor("#17365D"),
    )

    normal_style = ParagraphStyle(
        "ReportNormal",
        fontName="Vazirmatn",
        fontSize=10,
        leading=19,
        alignment=TA_RIGHT,
    )

    header_style = ParagraphStyle(
        "TableHeader",
        fontName="Vazirmatn-Bold",
        fontSize=8,
        leading=13,
        alignment=TA_CENTER,
        textColor=colors.white,
    )

    cell_style = ParagraphStyle(
        "TableCell",
        fontName="Vazirmatn",
        fontSize=8,
        leading=13,
        alignment=TA_CENTER,
    )

    content = [
        _make_pdf_paragraph("گزارش بازرسی کابل", title_style),
        Spacer(1, 20),
        _make_pdf_paragraph(
            f"بهره‌بردار: {report_operator}", normal_style
        ),
        _make_pdf_paragraph(
            f"خط کابل: {report_line}", normal_style
        ),
        _make_pdf_paragraph(
            f"از تاریخ {to_jalali(start_date)} تا "
            f"{to_jalali(end_date)}",
            normal_style,
        ),
        Spacer(1, 18),
    ]

    headers = [
        "شناسه بازرسی",
        "مشخصات کابل",
        "تاریخ",
        "Max(LMA)",
        "وضعیت کابل",
    ]

    table_data = [
        [_make_pdf_paragraph(item, header_style) for item in headers]
    ]

    for row in report_rows:
        table_data.append([
            _make_pdf_paragraph(item, cell_style)
            for item in row
        ])

    report_table = Table(
        table_data,
        colWidths=[115, 90, 75, 65, 95],
        repeatRows=1,
    )

    report_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#17365D")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#DCE2EA")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [
            colors.white,
            colors.HexColor("#F4F6F9"),
        ]),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
    ]))

    content.append(report_table)

    content.extend([
        Spacer(1, 15),
        _make_pdf_paragraph(
            f"تعداد بازرسی‌ها: {len(inspections)}",
            normal_style,
        ),
        _make_pdf_paragraph(
            f"تعداد نتایج تحلیل: {len(results)}",
            normal_style,
        ),
    ])

    document.build(content)

    return output.getvalue()
