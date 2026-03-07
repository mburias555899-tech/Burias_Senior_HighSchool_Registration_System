import traceback, sys, os

# Ensure project root is on sys.path so imports like `controller.*` resolve
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

try:
    from controller.registrar_validation_controller import RegistrarValidationController
    # create a minimal QApplication so QWidget creation is allowed
    from PyQt6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    c = RegistrarValidationController()
    v = c.open_view(None)
    print('OK: controller/view instantiated; view type=', type(v))
except Exception:
    traceback.print_exc()
    sys.exit(1)
