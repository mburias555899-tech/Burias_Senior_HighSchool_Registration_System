from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from datetime import datetime
import os


def _safe_text(value):
    if value is None:
        return ""
    return str(value)


def _format_description(row):
    raw_desc = _safe_text((row or {}).get("description")).strip()
    action = _safe_text((row or {}).get("transaction_type") or (row or {}).get("status") or (row or {}).get("registration_status")).strip()
    if not raw_desc:
        return f"{action} registration" if action else "Registration update"

    try:
        import json

        parsed = json.loads(raw_desc)
        if isinstance(parsed, dict):
            payload_type = _safe_text(parsed.get("type")).strip().lower()
            receipt_no = _safe_text(parsed.get("receipt_number")).strip()
            if payload_type == "registration_receipt" or receipt_no:
                return f"Receipt generated ({receipt_no})" if receipt_no else "Receipt generated"

            reason = ""
            meta = parsed.get("metadata")
            if isinstance(meta, dict):
                reason = _safe_text(meta.get("reason")).strip()
            if reason:
                return f"{action} registration. Reason: {reason}" if action else f"Registration update. Reason: {reason}"
            return f"{action} registration" if action else "Registration update"
    except Exception:
        pass

    return raw_desc


def _safe_count(summary, key):
    try:
        return int((summary or {}).get(key, 0) or 0)
    except Exception:
        return 0


def _format_dt(value):
    if value is None:
        return ""
    try:
        if hasattr(value, "strftime"):
            return value.strftime("%Y-%m-%d %H:%M")
    except Exception:
        pass
    return str(value)


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.black)
    canvas.drawString(30, 20, "EduReg System")
    canvas.drawRightString(770, 20, f"Page {doc.page}")
    canvas.restoreState()


def generate_registrar_pdf(filename, summary, transactions, strands, prepared_by="", school_year=""):
    del strands

    primary_color = colors.HexColor("#d1d5db")

    soft_bg = colors.HexColor("#f8fafc")
    grid_color = colors.HexColor("#d1d5db")

    styles = getSampleStyleSheet()
    elements = []

    doc = SimpleDocTemplate(
        filename,
        pagesize=landscape(letter),
        leftMargin=28,
        rightMargin=28,
        topMargin=28,
        bottomMargin=32,
    )

    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=24,
        textColor=colors.black,
        leading=28,
        spaceAfter=2,
        alignment=1,
    )

    sub_style = ParagraphStyle(
        "ReportSub",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=18,
        textColor=colors.black,
        leading=22,
        alignment=1,
    )

    meta_style = ParagraphStyle(
        "MetaText",
        parent=styles["Normal"],
        fontName="Helvetica-Oblique",
        fontSize=10,
        textColor=colors.black,
        leading=13,
        alignment=1,
    )

    section_style = ParagraphStyle(
        "SectionTitle",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=13,
        textColor=colors.black,
        spaceAfter=8,
        alignment=1,
    )

    logo = None
    for path in (
        "EduReg logo.png",
        "assets/logo.png",
        "assets/EduReg logo.png",
    ):
        if os.path.exists(path):
            try:
                logo = Image(path, width=0.75 * inch, height=0.75 * inch)
                logo.hAlign = "CENTER"
                break
            except Exception:
                logo = None

    generated_on = datetime.now().strftime("%B %d, %Y at %I:%M %p")
    prepared_by_text = (_safe_text(prepared_by).strip() or "Unknown Registrar")
    school_year_text = (_safe_text(school_year).strip() or "All")

    title_block = [
        Paragraph("EduReg System", title_style),
        Paragraph("Registrar Inventory Report", sub_style),
        Paragraph(f"Generated on: {generated_on}", meta_style),
        Paragraph(f"Prepared by: {prepared_by_text}", meta_style),
        Paragraph(f"School Year: {school_year_text}", meta_style),
    ]

    if logo is not None:
        elements.append(logo)
        elements.append(Spacer(1, 4))

    elements.extend(title_block)
    elements.append(Spacer(1, 10))

    elements.append(Paragraph("Inventory Summary", section_style))

    metric_rows = [
        ["Total Registrations", _safe_count(summary, "total")],
        ["Approved", _safe_count(summary, "approved")],
        ["Disapproved", _safe_count(summary, "disapproved")],
        ["Pending", _safe_count(summary, "pending")],
        ["Grade 11", _safe_count(summary, "grade11")],
        ["Grade 12", _safe_count(summary, "grade12")],
    ]
    metrics_data = [["Metric", "Value"]] + metric_rows
    metrics_table = Table(metrics_data, colWidths=[360, 120], hAlign="CENTER")
    metrics_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), primary_color),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("BACKGROUND", (0, 1), (-1, -1), soft_bg),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [soft_bg, colors.white]),
                ("GRID", (0, 0), (-1, -1), 0.5, grid_color),
                ("ALIGN", (1, 1), (1, -1), "CENTER"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(metrics_table)
    elements.append(Spacer(1, 14))

    elements.append(Paragraph("Full Transaction Log", section_style))

    log_headers = [
        "Date & Time",
        "Action",
        "Description",
        "Performed By",
        "Student",
        "Status",
    ]
    log_data = [log_headers]
    body_wrap_style = ParagraphStyle("BodyWrap", parent=styles["Normal"], fontSize=8.4, leading=10, textColor=colors.black)

    for row in transactions or []:
        action = _safe_text(row.get("transaction_type") or row.get("status") or row.get("registration_status"))
        description = _format_description(row)

        status = _safe_text(row.get("registration_status") or row.get("status"))
        # Use prepared_by name for all transactions instead of individual performers
        performed_by_display = prepared_by_text if prepared_by_text else "Registrar"
        log_data.append(
            [
                _format_dt(row.get("transaction_date") or row.get("registration_date")),
                action,
                Paragraph(_safe_text(description), body_wrap_style),
                performed_by_display,
                _safe_text(row.get("student_name") or "N/A"),
                status,
            ]
        )

    if len(log_data) == 1:
        performed_by_display = prepared_by_text if prepared_by_text else "Registrar"
        log_data.append(["-", "-", "No transactions found.", performed_by_display, "-", "-"])

    log_table = Table(
        log_data,
        colWidths=[88, 82, 260, 95, 95, 68],
        repeatRows=1,
        hAlign="CENTER",
    )
    log_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), primary_color),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 9),
                ("FONTSIZE", (0, 1), (-1, -1), 8.3),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, soft_bg]),
                ("GRID", (0, 0), (-1, -1), 0.4, grid_color),
                ("ALIGN", (0, 1), (1, -1), "CENTER"),
                ("ALIGN", (5, 1), (5, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    elements.append(log_table)
    elements.append(Spacer(1, 72))

    signature_name_style = ParagraphStyle(
        "SignatureName",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10,
        textColor=colors.black,
        alignment=1,
    )

    signature_role_style = ParagraphStyle(
        "SignatureRole",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        textColor=colors.black,
        alignment=1,
    )

    signature_block = Table(
        [
            [Paragraph(f"<u>{prepared_by_text}</u>", signature_name_style)],
            [Paragraph("Prepared by", signature_role_style)],
        ],
        colWidths=[220],
        hAlign="CENTER",
    )

    signature_block.setStyle(
        TableStyle(
            [
                ("TOPPADDING", (0, 0), (0, 0), 0),
                ("BOTTOMPADDING", (0, 0), (0, 0), 4),
                ("TOPPADDING", (0, 1), (0, 1), 0),
                ("BOTTOMPADDING", (0, 1), (0, 1), 2),
                ("LEFTPADDING", (0, 0), (0, -1), 0),
                ("RIGHTPADDING", (0, 0), (0, -1), 0),
                ("ALIGN", (0, 0), (0, -1), "CENTER"),
            ]
        )
    )
    elements.append(signature_block)

    doc.build(elements, onFirstPage=footer, onLaterPages=footer)


def generate_admin_accounts_pdf(filename, summary, transactions, prepared_by="", school_year=""):
    primary_color = colors.HexColor("#d1d5db")
    soft_bg = colors.HexColor("#f8fafc")
    grid_color = colors.HexColor("#d1d5db")

    styles = getSampleStyleSheet()
    elements = []

    doc = SimpleDocTemplate(
        filename,
        pagesize=landscape(letter),
        leftMargin=28,
        rightMargin=28,
        topMargin=28,
        bottomMargin=32,
    )

    title_style = ParagraphStyle(
        "AdminReportTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=24,
        textColor=colors.black,
        leading=28,
        spaceAfter=2,
        alignment=1,
    )

    sub_style = ParagraphStyle(
        "AdminReportSub",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=18,
        textColor=colors.black,
        leading=22,
        alignment=1,
    )

    meta_style = ParagraphStyle(
        "AdminMetaText",
        parent=styles["Normal"],
        fontName="Helvetica-Oblique",
        fontSize=10,
        textColor=colors.black,
        leading=13,
        alignment=1,
    )

    section_style = ParagraphStyle(
        "AdminSectionTitle",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=13,
        textColor=colors.black,
        spaceAfter=8,
        alignment=1,
    )

    logo = None
    for path in (
        "EduReg logo.png",
        "assets/logo.png",
        "assets/EduReg logo.png",
    ):
        if os.path.exists(path):
            try:
                logo = Image(path, width=0.75 * inch, height=0.75 * inch)
                logo.hAlign = "CENTER"
                break
            except Exception:
                logo = None

    generated_on = datetime.now().strftime("%B %d, %Y at %I:%M %p")
    prepared_by_text = (_safe_text(prepared_by).strip() or "Unknown Admin")
    school_year_text = (_safe_text(school_year).strip() or "All")

    title_block = [
        Paragraph("EduReg System", title_style),
        Paragraph("Admin Accounts Report", sub_style),
        Paragraph(f"Generated on: {generated_on}", meta_style),
        Paragraph(f"Prepared by: {prepared_by_text}", meta_style),
        Paragraph(f"School Year: {school_year_text}", meta_style),
    ]

    if logo is not None:
        elements.append(logo)
        elements.append(Spacer(1, 4))

    elements.extend(title_block)
    elements.append(Spacer(1, 10))

    elements.append(Paragraph("Accounts Summary", section_style))

    metrics_data = [
        ["Metric", "Value"],
        ["Total Student Accounts", _safe_count(summary, "total")],
        ["Active Accounts", _safe_count(summary, "active")],
        ["Inactive Accounts", _safe_count(summary, "inactive")],
    ]
    metrics_table = Table(metrics_data, colWidths=[360, 120], hAlign="CENTER")
    metrics_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), primary_color),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 10),
                ("BACKGROUND", (0, 1), (-1, -1), soft_bg),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [soft_bg, colors.white]),
                ("GRID", (0, 0), (-1, -1), 0.5, grid_color),
                ("ALIGN", (1, 1), (1, -1), "CENTER"),
                ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    elements.append(metrics_table)
    elements.append(Spacer(1, 14))

    elements.append(Paragraph("Full Transaction Log", section_style))

    log_data = [[
        "Date & Time",
        "Action Performed",
        "Performed By",
        "Affected Account",
        "Validation",
        "Status",
    ]]

    body_wrap_style = ParagraphStyle(
        "AdminBodyWrap",
        parent=styles["Normal"],
        fontSize=8.4,
        leading=10,
        textColor=colors.black,
    )

    for row in transactions or []:
        log_data.append(
            [
                _safe_text(row.get("transaction_date") or ""),
                _safe_text(row.get("transaction_type") or ""),
                _safe_text(row.get("performed_by_name") or "System"),
                _safe_text(row.get("affected_account") or "N/A"),
                Paragraph(_safe_text(row.get("validation") or ""), body_wrap_style),
                _safe_text(row.get("status") or "Success"),
            ]
        )

    if len(log_data) == 1:
        log_data.append(["-", "-", "-", "-", "No user transactions found.", "-"])

    log_table = Table(
        log_data,
        colWidths=[108, 128, 112, 138, 212, 70],
        repeatRows=1,
        hAlign="CENTER",
    )
    log_table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), primary_color),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.black),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, 0), 9),
                ("FONTSIZE", (0, 1), (-1, -1), 8.3),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, soft_bg]),
                ("GRID", (0, 0), (-1, -1), 0.4, grid_color),
                ("ALIGN", (0, 1), (0, -1), "CENTER"),
                ("ALIGN", (5, 1), (5, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ]
        )
    )
    elements.append(log_table)
    elements.append(Spacer(1, 72))

    signature_name_style = ParagraphStyle(
        "AdminSignatureName",
        parent=styles["Normal"],
        fontName="Helvetica-Bold",
        fontSize=10,
        textColor=colors.black,
        alignment=1,
    )

    signature_role_style = ParagraphStyle(
        "AdminSignatureRole",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        textColor=colors.black,
        alignment=1,
    )

    signature_block = Table(
        [
            [Paragraph(f"<u>{prepared_by_text}</u>", signature_name_style)],
            [Paragraph("Prepared by", signature_role_style)],
        ],
        colWidths=[220],
        hAlign="CENTER",
    )

    signature_block.setStyle(
        TableStyle(
            [
                ("TOPPADDING", (0, 0), (0, 0), 0),
                ("BOTTOMPADDING", (0, 0), (0, 0), 4),
                ("TOPPADDING", (0, 1), (0, 1), 0),
                ("BOTTOMPADDING", (0, 1), (0, 1), 2),
                ("LEFTPADDING", (0, 0), (0, -1), 0),
                ("RIGHTPADDING", (0, 0), (0, -1), 0),
                ("ALIGN", (0, 0), (0, -1), "CENTER"),
            ]
        )
    )
    elements.append(signature_block)

    doc.build(elements, onFirstPage=footer, onLaterPages=footer)