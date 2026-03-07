"""Add Registration Popup (UI-only)
Form fields for LRN, names, age, birthdate, gender, contact, guardian, etc.
The view exposes `get_data()` for the controller to retrieve a dict.
"""
from PyQt6.QtWidgets import (
    QDialog,  # ✅ FIX: needed (you use QDialog.DialogCode below)
    QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QComboBox, QDateEdit, QMessageBox, QFrame, QGridLayout, QSizePolicy
)
from PyQt6.QtCore import Qt, QDate


STYLE = """
QDialog, QWidget {
    font-family: "Segoe UI";
    font-size: 12px;
    color: #111827;
    background: #f6f7fb;
}
QLabel {
    color: #111827;
}
QLabel#FormTitle {
    font-size: 18px;
    font-weight: 800;
    color: #111827;
}
QLabel#SubTitle {
    font-size: 12px;
    color: #6b7280;
}
QLabel#FieldLabel {
    color: #374151;
    font-weight: 600;
    font-size: 11px;
    margin-bottom: 2px;
}
QFrame#Card {
    background: #ffffff;
    border: 1px solid #e5e7eb;
    border-radius: 14px;
}

/* ✅ FIXED: smaller & cleaner textbox sizes */
QLineEdit, QComboBox, QDateEdit {
    background: #ffffff;
    border: 1px solid #d1d5db;
    border-radius: 10px;
    padding: 4px 8px;
    min-height: 26px;
    font-size: 13px;
}

QLineEdit:focus, QComboBox:focus, QDateEdit:focus {
    border: 1px solid #2563eb;
}
QComboBox {
    padding-right: 30px;
}
QComboBox::drop-down {
    subcontrol-origin: padding;
    subcontrol-position: top right;
    width: 28px;
    border: 0px;
    border-left: 1px solid #e5e7eb;
    background: transparent;
}
QComboBox::down-arrow {
    width: 12px;
    height: 12px;
    image: url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='12' height='12' viewBox='0 0 12 12'><path d='M2 4 L6 8 L10 4 Z' fill='%23111827'/></svg>");
}
QPushButton#DropBtn {
    border: 0px;
    background: transparent;
    font-size: 12px;
}
QPushButton {
    border-radius: 10px;
    padding: 6px 10px;
    min-height: 32px;
    font-weight: 700;
}
QPushButton#PrimaryBtn {
    background: #111827;
    color: white;
    border: 1px solid #111827;
}
QPushButton#PrimaryBtn:hover {
    background: #0b1220;
}
QPushButton#SecondaryBtn {
    background: #ffffff;
    color: #111827;
    border: 1px solid #d1d5db;
}
QPushButton#SecondaryBtn:hover {
    background: #f3f4f6;
}
"""


class StrandTrackDialog(QDialog):
    """Small dialog that asks for Strand, Track and Year Level."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Program / Year Selection')
        self.setStyleSheet(STYLE)

        layout = QVBoxLayout()
        layout.setContentsMargins(18, 18, 18, 18)
        layout.setSpacing(12)

        title = QLabel("Program / Year Selection")
        title.setObjectName("FormTitle")
        layout.addWidget(title)

        subtitle = QLabel("Choose the student's Strand, Track, and Year Level.")
        subtitle.setObjectName("SubTitle")
        layout.addWidget(subtitle)

        card = QFrame()
        card.setObjectName("Card")
        card_l = QVBoxLayout(card)
        card_l.setContentsMargins(16, 16, 16, 16)
        card_l.setSpacing(12)

        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        grid.setVerticalSpacing(12)

        self.strand = QComboBox()
        self.strand.addItems(['Select Strand', 'ICT', 'STEM', 'HUMSS', 'ABM', 'AFA', 'HE', 'IA'])
        try:
            model = self.strand.model()
            item = model.item(0)
            if item is not None:
                item.setEnabled(False)
        except Exception:
            pass

        self.track = QComboBox()
        self.track.addItems(['Select Track', 'Academic', 'TVL'])
        try:
            model = self.track.model()
            item = model.item(0)
            if item is not None:
                item.setEnabled(False)
        except Exception:
            pass

        self.year_level = QComboBox()
        self.year_level.addItems(['Select Year Level', 'Grade 11', 'Grade 12'])
        try:
            model = self.year_level.model()
            item = model.item(0)
            if item is not None:
                item.setEnabled(False)
        except Exception:
            pass

        l1 = QLabel('Strand')
        l1.setObjectName("FieldLabel")
        l2 = QLabel('Track')
        l2.setObjectName("FieldLabel")
        l3 = QLabel('Year Level')
        l3.setObjectName("FieldLabel")

        grid.addWidget(l1, 0, 0)
        grid.addWidget(self.strand, 0, 1)
        grid.addWidget(l2, 1, 0)
        grid.addWidget(self.track, 1, 1)
        grid.addWidget(l3, 2, 0)
        grid.addWidget(self.year_level, 2, 1)

        card_l.addLayout(grid)
        layout.addWidget(card)

        btn_row = QHBoxLayout()
        btn_row.addStretch()

        self.ok_btn = QPushButton('Confirm')
        self.ok_btn.setObjectName("PrimaryBtn")
        self.cancel_btn = QPushButton('Back')
        self.cancel_btn.setObjectName("SecondaryBtn")

        self.ok_btn.clicked.connect(self._on_confirm)
        self.cancel_btn.clicked.connect(self.reject)

        btn_row.addWidget(self.ok_btn)
        btn_row.addSpacing(10)
        btn_row.addWidget(self.cancel_btn)
        layout.addLayout(btn_row)

        self.setLayout(layout)
        try:
            self.setMinimumWidth(420)
        except Exception:
            pass

    def _on_confirm(self):
        invalid = []
        try:
            if self.strand.currentIndex() == 0:
                invalid.append('Strand')
            if self.track.currentIndex() == 0:
                invalid.append('Track')
            if self.year_level.currentIndex() == 0:
                invalid.append('Year Level')
        except Exception:
            pass

        if invalid:
            title = f"Missing: {', '.join(invalid)}"
            QMessageBox.warning(self, title, f"Please provide: {', '.join(invalid)}")
            return

        self.accept()


class RegistrarRegAddPopupView(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.controller = None
        self.setWindowTitle('Add Registration')
        self.setStyleSheet(STYLE)
        self.init_ui()

    def set_controller(self, controller):
        self.controller = controller

    def _mk_label(self, text: str):
        lb = QLabel(text)
        lb.setObjectName("FieldLabel")
        return lb

    def _mk_card(self):
        card = QFrame()
        card.setObjectName("Card")
        lay = QVBoxLayout(card)
        lay.setContentsMargins(16, 16, 16, 16)
        lay.setSpacing(8)
        return card, lay

    def _apply_field_sizes(self):
        """✅ Force consistent textbox heights and prevent right-side collapsing."""
        try:
            h = 26
            fields = [
                self.lrn, self.first_name, self.middle_name, self.last_name, self.email, self.age,
                self.address_purok, self.address_barangay, self.address_city, self.address_province,
                self.address_postal, self.phone, self.guardian_first, self.guardian_last, self.guardian_phone,
                self.gender, self.civil_status, self.birth_date
            ]
            for w in fields:
                try:
                    w.setFixedHeight(h)
                    w.setMinimumHeight(h)
                except Exception:
                    pass

            try:
                self.address_city.setMinimumWidth(170)
                self.address_province.setMinimumWidth(170)
            except Exception:
                pass

            try:
                self.address_postal.setMaximumWidth(160)
            except Exception:
                pass

            try:
                self.guardian_first.setMinimumWidth(140)
                self.guardian_last.setMinimumWidth(140)
            except Exception:
                pass
        except Exception:
            pass

    def init_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        title = QLabel("Add Registration")
        title.setObjectName("FormTitle")
        layout.addWidget(title)

        subtitle = QLabel("Fill out the student information and contact details. Program selection comes next.")
        subtitle.setObjectName("SubTitle")
        layout.addWidget(subtitle)

        main_row = QHBoxLayout()
        main_row.setSpacing(12)

        left_card, left_l = self._mk_card()
        right_card, right_l = self._mk_card()

        # ---------- LEFT CARD ----------
        left_grid = QGridLayout()
        left_grid.setHorizontalSpacing(8)
        left_grid.setVerticalSpacing(6)
        left_grid.setColumnStretch(0, 0)
        left_grid.setColumnStretch(1, 1)
        try:
            left_grid.setColumnMinimumWidth(0, 100)
            left_grid.setColumnMinimumWidth(1, 170)
        except Exception:
            pass

        self.lrn = QLineEdit()
        self.first_name = QLineEdit()
        self.first_name.setPlaceholderText('First Name')
        self.middle_name = QLineEdit()
        self.middle_name.setPlaceholderText('Middle Name')
        self.last_name = QLineEdit()
        self.last_name.setPlaceholderText('Last Name')

        self.birth_date = QDateEdit()
        self.birth_date.setCalendarPopup(True)
        self.birth_date.setDate(QDate.currentDate())

        self.age = QLineEdit()
        self.age.setReadOnly(False)

        self.gender = QComboBox()
        self.gender.addItems(['Select Sex', 'Male', 'Female'])
        try:
            model = self.gender.model()
            item = model.item(0)
            if item is not None:
                item.setEnabled(False)
        except Exception:
            pass

        self.email = QLineEdit()

        r = 0
        left_grid.addWidget(self._mk_label('LRN'), r, 0)
        left_grid.addWidget(self.lrn, r, 1)
        r += 1
        left_grid.addWidget(self._mk_label('First Name'), r, 0)
        left_grid.addWidget(self.first_name, r, 1)
        r += 1
        left_grid.addWidget(self._mk_label('Middle Name'), r, 0)
        left_grid.addWidget(self.middle_name, r, 1)
        r += 1
        left_grid.addWidget(self._mk_label('Last Name'), r, 0)
        left_grid.addWidget(self.last_name, r, 1)
        r += 1
        left_grid.addWidget(self._mk_label('Date of Birth'), r, 0)
        left_grid.addWidget(self.birth_date, r, 1)
        r += 1
        left_grid.addWidget(self._mk_label('Age'), r, 0)
        left_grid.addWidget(self.age, r, 1)
        r += 1
        left_grid.addWidget(self._mk_label('Sex'), r, 0)
        left_grid.addWidget(self.gender, r, 1)
        r += 1

        self.civil_status = QComboBox()
        self.civil_status.addItems(['Select Civil Status', 'Single', 'Married', 'Widowed', 'Separated'])
        try:
            model = self.civil_status.model()
            item = model.item(0)
            if item is not None:
                item.setEnabled(False)
        except Exception:
            pass

        left_grid.addWidget(self._mk_label('Civil Status'), r, 0)
        left_grid.addWidget(self.civil_status, r, 1)
        r += 1

        left_grid.addWidget(self._mk_label('Email'), r, 0)
        left_grid.addWidget(self.email, r, 1)

        left_l.addLayout(left_grid)

        # ---------- RIGHT CARD ----------
        right_grid = QGridLayout()
        right_grid.setHorizontalSpacing(10)
        right_grid.setVerticalSpacing(8)
        right_grid.setColumnStretch(0, 1)
        right_grid.setColumnStretch(1, 1)

        self.address_purok = QLineEdit()
        self.address_purok.setPlaceholderText('Purok / Street')
        self.address_barangay = QLineEdit()
        self.address_barangay.setPlaceholderText('Barangay')
        self.address_city = QLineEdit()
        self.address_city.setPlaceholderText('City / Municipality')
        self.address_province = QLineEdit()
        self.address_province.setPlaceholderText('Province')
        self.address_postal = QLineEdit()
        self.address_postal.setPlaceholderText('Postal Code')

        self.phone = QLineEdit()

        self.guardian_first = QLineEdit()
        self.guardian_first.setPlaceholderText('First')
        self.guardian_last = QLineEdit()
        self.guardian_last.setPlaceholderText('Last')
        self.guardian_phone = QLineEdit()

        right_grid.addWidget(self._mk_label('Address'), 0, 0, 1, 2)
        right_grid.addWidget(self.address_purok, 1, 0, 1, 2)
        right_grid.addWidget(self.address_barangay, 2, 0, 1, 2)
        right_grid.addWidget(self.address_city, 3, 0)
        right_grid.addWidget(self.address_province, 3, 1)
        right_grid.addWidget(self.address_postal, 4, 0)

        right_grid.addWidget(self._mk_label('Contact Number'), 5, 0, 1, 2)
        right_grid.addWidget(self.phone, 6, 0, 1, 2)

        right_grid.addWidget(self._mk_label('Guardian Name'), 7, 0, 1, 2)
        right_grid.addWidget(self.guardian_first, 8, 0)
        right_grid.addWidget(self.guardian_last, 8, 1)

        right_grid.addWidget(self._mk_label('Guardian Contact'), 9, 0, 1, 2)
        right_grid.addWidget(self.guardian_phone, 10, 0, 1, 2)

        # Hidden program fields (keep for compatibility) ✅ we'll actually SET them now
        self.strand = QComboBox()
        self.strand.addItems(['Select Strand', 'ICT', 'STEM', 'HUMSS', 'ABM', 'AFA', 'HE', 'IA'])

        self.track = QComboBox()
        self.track.addItems(['Select Track', 'Academic', 'TVL'])

        self.year_level = QComboBox()
        self.year_level.addItems(['Select Year Level', 'Grade 11', 'Grade 12'])

        try:
            self.strand.setVisible(False)
            self.track.setVisible(False)
            self.year_level.setVisible(False)
        except Exception:
            pass

        right_l.addLayout(right_grid)

        left_card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        right_card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        main_row.addWidget(left_card, 1)
        main_row.addWidget(right_card, 1)
        layout.addLayout(main_row)

        # Buttons
        btn_row = QHBoxLayout()
        btn_row.addStretch()

        self.save_btn = QPushButton('Register')
        self.save_btn.setObjectName("PrimaryBtn")
        self.save_btn.setFixedWidth(140)
        self.save_btn.setFixedHeight(32)

        self.cancel_btn = QPushButton('Cancel')
        self.cancel_btn.setObjectName("SecondaryBtn")
        self.cancel_btn.setFixedWidth(90)
        self.cancel_btn.setFixedHeight(32)

        btn_row.addWidget(self.save_btn)
        btn_row.addSpacing(10)
        btn_row.addWidget(self.cancel_btn)
        btn_row.addStretch()

        layout.addLayout(btn_row)

        self.save_btn.clicked.connect(self._on_save)
        self.cancel_btn.clicked.connect(self.reject)
        self.birth_date.dateChanged.connect(self._update_age_from_dob)

        self.setLayout(layout)

        self._apply_field_sizes()

        try:
            self.resize(860, 640)
            self.setMinimumSize(780, 560)
        except Exception:
            pass

        try:
            self._update_age_from_dob(self.birth_date.date())
        except Exception:
            pass

    def _update_age_from_dob(self, qdate):
        try:
            from datetime import date as _date
            dob = _date(qdate.year(), qdate.month(), qdate.day())
            today = _date.today()
            age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            self.age.setText(str(age))
        except Exception:
            try:
                self.age.setText('')
            except Exception:
                pass

    def _on_save(self):
        invalid_fields = []
        required = [
            ('First Name', getattr(self, 'first_name', None)),
            ('Last Name', getattr(self, 'last_name', None)),
            ('Sex', getattr(self, 'gender', None)),
            ('Email', getattr(self, 'email', None)),
            ('Date of Birth', getattr(self, 'birth_date', None)),
        ]
        for label, widget in required:
            try:
                if widget is None:
                    invalid_fields.append(label)
                    continue
                if hasattr(widget, 'text'):
                    if not str(widget.text()).strip():
                        invalid_fields.append(label)
                        continue
                if hasattr(widget, 'currentIndex'):
                    if widget.currentIndex() == 0:
                        invalid_fields.append(label)
                        continue
            except Exception:
                invalid_fields.append(label)

        if invalid_fields:
            title = f"Missing: {', '.join(invalid_fields)}"
            QMessageBox.warning(self, title, f"Please provide: {', '.join(invalid_fields)}")
            return

        dlg = StrandTrackDialog(self)
        resp = dlg.exec()
        if resp != QDialog.DialogCode.Accepted:
            return

        strand_val = dlg.strand.currentText()
        track_val = dlg.track.currentText()
        year_val = dlg.year_level.currentText()

        # ✅ IMPORTANT: keep hidden fields synced so get_data() is always correct
        try:
            self.strand.setCurrentText(strand_val)
            self.track.setCurrentText(track_val)
            self.year_level.setCurrentText(year_val)
        except Exception:
            pass

        data = self.get_data()
        # still overwrite explicitly (safe)
        data['strand'] = strand_val
        data['track'] = track_val
        data['year_level'] = year_val

        if self.controller:
            try:
                self.save_btn.setEnabled(False)
            except Exception:
                pass

            ok = False
            try:
                ok = self.controller.submit(data)
            except Exception:
                ok = False

            if not ok:
                try:
                    self.save_btn.setEnabled(True)
                except Exception:
                    pass
            else:
                try:
                    self.accept()
                except Exception:
                    pass

    def get_data(self) -> dict:
        addr_parts = [
            getattr(self, 'address_purok', QLineEdit()).text().strip() if hasattr(self, 'address_purok') else '',
            getattr(self, 'address_barangay', QLineEdit()).text().strip() if hasattr(self, 'address_barangay') else '',
            getattr(self, 'address_city', QLineEdit()).text().strip() if hasattr(self, 'address_city') else '',
            getattr(self, 'address_province', QLineEdit()).text().strip() if hasattr(self, 'address_province') else '',
            getattr(self, 'address_postal', QLineEdit()).text().strip() if hasattr(self, 'address_postal') else '',
        ]
        address_combined = ", ".join([p for p in addr_parts if p])

        guardian_first = getattr(self, 'guardian_first', QLineEdit()).text().strip() if hasattr(self, 'guardian_first') else ''
        guardian_last = getattr(self, 'guardian_last', QLineEdit()).text().strip() if hasattr(self, 'guardian_last') else ''
        guardian_full = " ".join([p for p in [guardian_first, guardian_last] if p])

        return {
            'lrn': getattr(self, 'lrn', QLineEdit()).text().strip() if hasattr(self, 'lrn') else '',
            'first_name': getattr(self, 'first_name', QLineEdit()).text().strip() if hasattr(self, 'first_name') else '',
            'middle_name': getattr(self, 'middle_name', QLineEdit()).text().strip() or None if hasattr(self, 'middle_name') else None,
            'last_name': getattr(self, 'last_name', QLineEdit()).text().strip() if hasattr(self, 'last_name') else '',
            'email': getattr(self, 'email', QLineEdit()).text().strip() if hasattr(self, 'email') else '',
            'phone': getattr(self, 'phone', QLineEdit()).text().strip() if hasattr(self, 'phone') else '',
            'guardian_name': guardian_full,
            'guardian_phone': getattr(self, 'guardian_phone', QLineEdit()).text().strip() if hasattr(self, 'guardian_phone') else '',
            'address': address_combined,
            'birth_date': self.birth_date.date().toString(Qt.DateFormat.ISODate) if hasattr(self, 'birth_date') else '',
            'gender': self.gender.currentText() if hasattr(self, 'gender') else '',
            # ✅ now these will reflect the confirmed selection
            'strand': self.strand.currentText() if hasattr(self, 'strand') else '',
            'track': self.track.currentText() if hasattr(self, 'track') else '',
            'year_level': self.year_level.currentText() if hasattr(self, 'year_level') else '',
        }