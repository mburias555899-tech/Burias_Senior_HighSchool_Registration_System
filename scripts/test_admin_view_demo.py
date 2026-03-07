import sys
import os
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import QTimer

# ensure imports resolve relative to workspace root
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if root not in sys.path:
    sys.path.insert(0, root)

from view.admin_view import AdminView


def main():
    app = QApplication(sys.argv)
    win = AdminView()
    # sample counts to mimic the reference donut
    sample_counts = {
        'Rent': 49,
        'Food': 20,
        'Utilities': 9,
        'Leisure': 8,
        'Clothes': 7,
        'Phone': 6,
    }

    # show the window and update the pie
    win.show()
    win.update_pie_chart(sample_counts)

    # quit after 3.5 seconds so demo is automatic
    QTimer.singleShot(3500, app.quit)
    try:
        sys.exit(app.exec())
    except Exception as e:
        print('App execution failed:', e)


if __name__ == '__main__':
    main()
