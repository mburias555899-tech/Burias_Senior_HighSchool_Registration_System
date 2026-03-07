"""
Senior High School Registration System
Main Application Entry Point
"""

import sys
import os
from PyQt6.QtWidgets import QApplication

# Ensure project root is on sys.path so local packages import reliably
proj_root = os.path.dirname(os.path.abspath(__file__))  
if proj_root not in sys.path:
    sys.path.insert(0, proj_root)

from controller.main_controller import MainController


def main():
    app = QApplication(sys.argv)
    try:
        app.setQuitOnLastWindowClosed(False)
    except Exception:
        pass

    main_controller = MainController(app)
    exit_code = main_controller.run()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
