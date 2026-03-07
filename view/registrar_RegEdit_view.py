"""Edit Registration Popup (UI-only)
Similar to Add popup but supports pre-filling fields via `set_data()`.
"""
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QComboBox, QDateEdit, QTextEdit
)
from PyQt6.QtCore import Qt, QDate


class RegistrarRegEditView(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.controller = None
        self.setWindowTitle('Edit Registration')
        self.init_ui()

    def set_controller(self, controller):
        self.controller = controller

    def init_ui(self):
        # Two-column layout: left = information, right = program selections
        outer = QHBoxLayout()
        outer.setContentsMargins(12, 12, 12, 12)
        outer.setSpacing(20)

        # Left column: student personal info
        left = QVBoxLayout()
        left.setSpacing(8)

        self.lrn = QLineEdit()
        self.first_name = QLineEdit()
        self.middle_name = QLineEdit()
        self.last_name = QLineEdit()

        left.addWidget(QLabel('LRN'))
        left.addWidget(self.lrn)
        left.addWidget(QLabel('First Name'))
        left.addWidget(self.first_name)
        left.addWidget(QLabel('Middle Name'))
        left.addWidget(self.middle_name)
        left.addWidget(QLabel('Last Name'))
        left.addWidget(self.last_name)

        self.birth_date = QDateEdit()
        self.birth_date.setCalendarPopup(True)
        self.birth_date.setDate(QDate.currentDate())
        self.gender = QComboBox()
        self.gender.addItems(['', 'Male', 'Female', 'Other'])
        left.addWidget(QLabel('Birth Date'))
        left.addWidget(self.birth_date)
        left.addWidget(QLabel('Gender'))
        left.addWidget(self.gender)

        self.address = QTextEdit()
        try:
            self.address.setFixedHeight(120)
            self.address.setMinimumHeight(100)
        except Exception:
            pass
        self.email = QLineEdit()
        self.phone = QLineEdit()

        left.addWidget(QLabel('Address'))
        left.addWidget(self.address)
        left.addWidget(QLabel('Email'))
        left.addWidget(self.email)
        left.addWidget(QLabel('Phone'))
        left.addWidget(self.phone)

        self.guardian_name = QLineEdit()
        self.guardian_phone = QLineEdit()
        left.addWidget(QLabel('Guardian Name'))
        left.addWidget(self.guardian_name)
        left.addWidget(QLabel('Guardian Phone'))
        left.addWidget(self.guardian_phone)

        # Save/Cancel row at bottom of left column
        btn_row = QHBoxLayout()
        self.save_btn = QPushButton('Save')
        self.cancel_btn = QPushButton('Cancel')
        self.save_btn.clicked.connect(self._on_save)
        self.cancel_btn.clicked.connect(self.reject)
        btn_row.addStretch()
        btn_row.addWidget(self.save_btn)
        btn_row.addWidget(self.cancel_btn)
        left.addLayout(btn_row)

        # Right column: program selections
        right = QVBoxLayout()
        right.setSpacing(8)
        right.addWidget(QLabel('Program / Academic Info'))

        self.strand = QComboBox()
        self.strand.addItems(['', 'ICT', 'STEM', 'HUMSS', 'ABM', 'AFA', 'HE', 'IA'])
        self.track = QComboBox()
        self.track.addItems(['', 'Academic', 'TVL'])
        self.year_level = QComboBox()
        self.year_level.addItems(['', 'Grade 11', 'Grade 12'])

        right.addWidget(QLabel('Strand'))
        right.addWidget(self.strand)
        right.addWidget(QLabel('Track'))
        right.addWidget(self.track)
        right.addWidget(QLabel('Year Level'))
        right.addWidget(self.year_level)

        right.addStretch()

        outer.addLayout(left, 3)
        outer.addLayout(right, 1)

        # Set larger default size for ease of editing
        try:
            self.resize(820, 720)
            self.setMinimumSize(760, 640)
        except Exception:
            pass

        self.setLayout(outer)

    def set_data(self, data: dict):
        # prefill fields; be permissive about missing keys
        # LRN may be stored under different keys depending on schema
        lrn_val = data.get('lrn') or data.get('student_lrn') or data.get('student_code') or ''
        self.lrn.setText(str(lrn_val))
        self.first_name.setText(str(data.get('first_name', '')))
        self.middle_name.setText(str(data.get('middle_name', '') or ''))
        self.last_name.setText(str(data.get('last_name', '')))
        bd = data.get('birth_date')
        try:
            if bd:
                self.birth_date.setDate(QDate.fromString(bd, Qt.DateFormat.ISODate))
        except Exception:
            pass
        gender = data.get('gender', '')
        if gender:
            idx = self.gender.findText(gender)
            if idx >= 0:
                self.gender.setCurrentIndex(idx)
        self.address.setPlainText(str(data.get('address', '')))
        self.email.setText(str(data.get('email', '')))
        self.phone.setText(str(data.get('phone', '')))
        # set program selections if present
        try:
            s = data.get('strand') or data.get('program') or data.get('track_name') or ''
            if s:
                idx = self.strand.findText(s)
                if idx >= 0:
                    self.strand.setCurrentIndex(idx)
                else:
                    # allow unknown strings by inserting and selecting
                    self.strand.addItem(s)
                    self.strand.setCurrentIndex(self.strand.count()-1)
        except Exception:
            pass
        try:
            t = data.get('track') or ''
            if t:
                idx = self.track.findText(t)
                if idx >= 0:
                    self.track.setCurrentIndex(idx)
                else:
                    self.track.addItem(t)
                    self.track.setCurrentIndex(self.track.count()-1)
        except Exception:
            pass
        try:
            yl = data.get('year_level') or data.get('grade') or ''
            if yl:
                # normalize common values
                if isinstance(yl, (int,)):
                    yl = f"Grade {yl}"
                idx = self.year_level.findText(yl)
                if idx >= 0:
                    self.year_level.setCurrentIndex(idx)
                else:
                    # try to map numeric values like '11' -> 'Grade 11'
                    ystr = str(yl)
                    if ystr.isdigit():
                        mapped = f"Grade {ystr}"
                        idx2 = self.year_level.findText(mapped)
                        if idx2 >= 0:
                            self.year_level.setCurrentIndex(idx2)
                        else:
                            self.year_level.addItem(mapped)
                            self.year_level.setCurrentIndex(self.year_level.count()-1)
                    else:
                        self.year_level.addItem(ystr)
                        self.year_level.setCurrentIndex(self.year_level.count()-1)
        except Exception:
            pass
        self.guardian_name.setText(str(data.get('guardian_name', '')))
        self.guardian_phone.setText(str(data.get('guardian_phone', '')))

    def _on_save(self):
        data = self.get_data()
        if self.controller:
            ok = False
            try:
                ok = self.controller.submit(data)
            except Exception:
                ok = False
            if ok:
                self.accept()

    def get_data(self) -> dict:
        return {
            'lrn': self.lrn.text().strip(),
            'first_name': self.first_name.text().strip(),
            'middle_name': self.middle_name.text().strip() or None,
            'last_name': self.last_name.text().strip(),
            'birth_date': self.birth_date.date().toString(Qt.DateFormat.ISODate),
            'gender': self.gender.currentText(),
            'address': self.address.toPlainText().strip(),
            'email': self.email.text().strip(),
            'phone': self.phone.text().strip(),
            'strand': self.strand.currentText(),
            'track': self.track.currentText(),
            'year_level': self.year_level.currentText(),
            'guardian_name': self.guardian_name.text().strip(),
            'guardian_phone': self.guardian_phone.text().strip(),
        }
