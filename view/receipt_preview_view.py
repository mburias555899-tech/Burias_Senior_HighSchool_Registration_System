"""Receipt Preview Dialog
Shows HTML receipt and allows printing via system printer.
"""
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QTextBrowser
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
        self.close_btn = QPushButton('Close')
        self.print_btn.clicked.connect(self.print_receipt)
        self.close_btn.clicked.connect(self.accept)
        btn_row.addStretch()
        btn_row.addWidget(self.print_btn)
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
