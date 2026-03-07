"""
Report Generator
Utility module for generating PDF and CSV reports
"""
import sys
from pathlib import Path

# Add the parent directory to sys.path
sys.path.insert(0, str(Path(__file__).parent.parent))

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import letter
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib.styles import getSampleStyleSheet
    from reportlab.lib.units import inch
except ModuleNotFoundError:
    print("Missing dependency 'reportlab'. Install with: pip install -r requirements.txt")
    sys.exit(1)
try:
    from openpyxl import Workbook
    from openpyxl.styles import Font, Alignment, PatternFill
except ModuleNotFoundError:
    print("Missing dependency 'openpyxl'. Install with: pip install -r requirements.txt")
    sys.exit(1)
from datetime import datetime
import os


class ReportGenerator:
    """Generates PDF and CSV/Excel reports"""

    def __init__(self):
        self.styles = getSampleStyleSheet()

    def generate_pdf_report(self, transactions, output_path=None):
        """Generate PDF transaction report"""
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"transaction_report_{timestamp}.pdf"

        doc = SimpleDocTemplate(output_path, pagesize=letter)
        elements = []

        # Title
        title = Paragraph("Transaction Report", self.styles['Title'])
        elements.append(title)
        elements.append(Spacer(1, 0.2 * inch))

        # Date range info
        date_info = Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                              self.styles['Normal'])
        elements.append(date_info)
        elements.append(Spacer(1, 0.2 * inch))

        # Table data
        data = [['Transaction ID', 'Type', 'Description', 'Performed By', 'Date']]

        for trans in transactions:
            data.append([
                str(trans['transaction_id']),
                trans['transaction_type'],
                trans.get('description', ''),
                trans.get('username', ''),
                str(trans['transaction_date'])
            ])

        # Create table
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))

        elements.append(table)

        # Build PDF
        doc.build(elements)
        return output_path

    def generate_csv_report(self, transactions, output_path=None):
        """Generate CSV/Excel transaction report"""
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"transaction_report_{timestamp}.xlsx"

        wb = Workbook()
        ws = wb.active
        ws.title = "Transaction Report"

        # Headers
        headers = ['Transaction ID', 'Type', 'Description', 'Performed By', 'Date']
        ws.append(headers)

        # Style header
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")

        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center")

        # Data rows
        for trans in transactions:
            ws.append([
                trans['transaction_id'],
                trans['transaction_type'],
                trans.get('description', ''),
                trans.get('username', ''),
                str(trans['transaction_date'])
            ])

        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width

        wb.save(output_path)
        return output_path

    def generate_registration_pdf(self, registrations, output_path=None):
        """Generate PDF registration report"""
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"registration_report_{timestamp}.pdf"

        doc = SimpleDocTemplate(output_path, pagesize=letter)
        elements = []

        # Title
        title = Paragraph("Registration Report", self.styles['Title'])
        elements.append(title)
        elements.append(Spacer(1, 0.2 * inch))

        # Date info
        date_info = Paragraph(f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                              self.styles['Normal'])
        elements.append(date_info)
        elements.append(Spacer(1, 0.2 * inch))

        # Table data
        data = [['Reg. ID', 'Student Name', 'Email', 'Date', 'Status', 'Approved By']]

        for reg in registrations:
            student_name = f"{reg.get('first_name', '')} {reg.get('last_name', '')}"
            data.append([
                str(reg['registration_id']),
                student_name,
                reg.get('email', ''),
                str(reg['registration_date']),
                reg['status'],
                reg.get('registrar_username', 'N/A')
            ])

        # Create table
        table = Table(data)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))

        elements.append(table)

        # Build PDF
        doc.build(elements)
        return output_path

    def generate_registration_csv(self, registrations, output_path=None):
        """Generate CSV/Excel registration report"""
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"registration_report_{timestamp}.xlsx"

        wb = Workbook()
        ws = wb.active
        ws.title = "Registration Report"

        # Headers
        headers = ['Registration ID', 'First Name', 'Last Name', 'Email', 'Registration Date', 'Status', 'Approved By']
        ws.append(headers)

        # Style header
        header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")

        for cell in ws[1]:
            cell.fill = header_fill
            cell.font = header_font
            cell.alignment = Alignment(horizontal="center")

        # Data rows
        for reg in registrations:
            ws.append([
                reg['registration_id'],
                reg.get('first_name', ''),
                reg.get('last_name', ''),
                reg.get('email', ''),
                str(reg['registration_date']),
                reg['status'],
                reg.get('registrar_username', 'N/A')
            ])

        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width

        wb.save(output_path)
        return output_path