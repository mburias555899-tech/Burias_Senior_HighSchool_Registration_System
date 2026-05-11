from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, Image
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch


def footer(canvas, doc):

    canvas.saveState()

    canvas.setFont("Helvetica", 9)

    canvas.drawString(
        30,
        20,
        "SHS Registration System"
    )

    canvas.drawRightString(
        580,
        20,
        f"Page {doc.page}"
    )

    canvas.restoreState()


def generate_registrar_pdf(filename, summary, transactions, strands):

    styles = getSampleStyleSheet()

    elements = []

    doc = SimpleDocTemplate(
        filename,
        pagesize=letter
    )

    # LOGO
    try:
        logo = Image(
            "assets/logo.png",
            width=1.2*inch,
            height=1.2*inch
        )

        elements.append(logo)

    except:
        pass


    # TITLE
    title = Paragraph(
        "Senior High School Registration Report",
        styles['Title']
    )

    elements.append(title)
    elements.append(Spacer(1, 20))


    # SUMMARY SECTION
    elements.append(
        Paragraph("Summary Statistics", styles['Heading2'])
    )

    summary_data = [
        ["Metric", "Value"],
        ["Total Registrations", summary["total"]],
        ["Approved", summary["approved"]],
        ["Disapproved", summary["disapproved"]],
        ["Pending", summary["pending"]],
        ["Grade 11", summary["grade11"]],
        ["Grade 12", summary["grade12"]],
    ]

    summary_table = Table(summary_data, colWidths=[250,150])

    summary_table.setStyle(TableStyle([

        ("BACKGROUND",(0,0),(-1,0),colors.darkblue),
        ("TEXTCOLOR",(0,0),(-1,0),colors.white),

        ("GRID",(0,0),(-1,-1),1,colors.grey),

        ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),

        ("ALIGN",(1,1),(-1,-1),"CENTER")

    ]))

    elements.append(summary_table)

    elements.append(Spacer(1,30))


    # STRAND DISTRIBUTION
    elements.append(
        Paragraph("Strand Distribution", styles['Heading2'])
    )

    strand_data = [["Strand","Students"]]

    for strand,count in strands:

        strand_data.append([strand,count])

    strand_table = Table(strand_data, colWidths=[200,150])

    strand_table.setStyle(TableStyle([

        ("BACKGROUND",(0,0),(-1,0),colors.darkblue),
        ("TEXTCOLOR",(0,0),(-1,0),colors.white),

        ("GRID",(0,0),(-1,-1),1,colors.grey),

        ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),

        ("ALIGN",(1,1),(-1,-1),"CENTER")

    ]))

    elements.append(strand_table)

    elements.append(Spacer(1,30))


    # TRANSACTION LOG
    elements.append(
        Paragraph("Full Registration Log", styles['Heading2'])
    )

    log_data = [[
        "Date",
        "Status",
        "Student",
        "Year Level",
        "Track",
        "Strand"
    ]]

    for row in transactions:

        log_data.append([
            str(row["registration_date"]),
            row["status"],
            row["student_name"],
            row["year_level"],
            row["track"],
            row["strand"]
        ])


    log_table = Table(log_data)

    log_table.setStyle(TableStyle([

        ("BACKGROUND",(0,0),(-1,0),colors.darkblue),
        ("TEXTCOLOR",(0,0),(-1,0),colors.white),

        ("GRID",(0,0),(-1,-1),0.5,colors.grey),

        ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold")

    ]))

    elements.append(log_table)

    doc.build(
        elements,
        onFirstPage=footer,
        onLaterPages=footer
    )