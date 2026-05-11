"""
Senior High School Registration System
Main Application Entry Point
"""

import sys
import os
import faulthandler
import logging

# Enable faulthandler to get tracebacks on crashes
faulthandler.enable(all_threads=True)

# Keep Qt plugin debug logs disabled by default (set to 1 only when diagnosing plugin issues)
os.environ.setdefault("QT_DEBUG_PLUGINS", "0")

# Configure logging
_log_level_name = os.getenv("BURIAS_LOG_LEVEL", "INFO").upper()
_log_level = getattr(logging, _log_level_name, logging.INFO)
logging.basicConfig(level=_log_level, format='%(asctime)s - %(levelname)s - %(message)s')

# Silence noisy third-party debug logs unless explicitly requested
logging.getLogger("matplotlib").setLevel(logging.WARNING)
logging.getLogger("mysql").setLevel(logging.WARNING)
logging.getLogger("mysql.connector").setLevel(logging.WARNING)

# Ensure project root is on sys.path so local packages import reliably
proj_root = os.path.dirname(os.path.abspath(__file__))
if proj_root not in sys.path:
    sys.path.insert(0, proj_root)

# Import PyQt after setting QT_DEBUG_PLUGINS
from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import PYQT_VERSION_STR, QT_VERSION_STR
logging.debug(f"PyQt version: {PYQT_VERSION_STR}, Qt version: {QT_VERSION_STR}")

from controller.main_controller import MainController


def main():
    logging.debug("Application started.")
    app = QApplication(sys.argv)
    try:
        app.setQuitOnLastWindowClosed(False)
        logging.debug("Set application to not quit on last window closed.")
    except Exception as e:
        logging.error(f"Error setting application property: {e}")

    try:
        logging.debug("Initializing MainController.")
        main_controller = MainController(app)
        logging.debug("Running MainController.")
        exit_code = main_controller.run()
        logging.debug(f"Application exited with code {exit_code}.")
        sys.exit(exit_code)
    except Exception as e:
        logging.critical(f"Unhandled exception: {e}", exc_info=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
