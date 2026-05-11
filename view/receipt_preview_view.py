"""Receipt Preview Dialog
Shows HTML receipt and allows printing or saving as PDF.
"""
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QTextBrowser, QFileDialog
from PyQt6.QtPrintSupport import QPrinter, QPrintDialog


class ReceiptPreviewDialog(QDialog):
    def __init__(self, html_content: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Registration Receipt')
        self.html = html_content or ''
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()
        self.browser = QTextBrowser()
        self.browser.setHtml(self.html)
        layout.addWidget(self.browser)

        btn_row = QHBoxLayout()
        self.print_btn = QPushButton('Print')
        self.save_pdf_btn = QPushButton('Save PDF')
        self.close_btn = QPushButton('Close')
        self.print_btn.clicked.connect(self.print_receipt)
        self.save_pdf_btn.clicked.connect(self.save_pdf)
        self.close_btn.clicked.connect(self.accept)
        btn_row.addStretch()
        btn_row.addWidget(self.print_btn)
        btn_row.addWidget(self.save_pdf_btn)
        btn_row.addWidget(self.close_btn)

        layout.addLayout(btn_row)
        self.setLayout(layout)
        self.resize(640, 480)

    def print_receipt(self):
        try:
            printer = QPrinter()
            dialog = QPrintDialog(printer, self)
            if dialog.exec():
                # QTextBrowser uses an internal QTextDocument
                doc = self.browser.document()
                try:
                    doc.print(printer)
                except Exception:
                    try:
                        # Fallback: call QTextBrowser's print if available
                        self.browser.print(printer)
                    except Exception:
                        pass
        except Exception:
            pass

    def save_pdf(self):
        try:
            file_path, _ = QFileDialog.getSaveFileName(
                self,
                'Save Receipt as PDF',
                'registration-receipt.pdf',
                'PDF Files (*.pdf)'
            )
            if not file_path:
                return
            if not file_path.lower().endswith('.pdf'):
                file_path += '.pdf'

            printer = QPrinter()
            printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(file_path)

            doc = self.browser.document()
            doc.print(printer)
        except Exception:
            pass
