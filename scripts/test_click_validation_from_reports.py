import sys, traceback, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

try:
    from PyQt6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    from controller.main_controller import MainController
    mc = MainController(app)
    mc.show_reports(user_id=1)
    ctrl = mc.current_controller
    print('Current controller:', type(ctrl))
    view = getattr(ctrl, 'view', None)
    print('View:', type(view))
    btn = getattr(view, 'validation_btn', None)
    print('Validation btn:', btn)
    if btn is None:
        print('No validation button found')
    else:
        try:
            btn.click()
            print('Clicked validation button')
            import time
            time.sleep(0.2)
            print('After click, main_controller.current_controller =', type(mc.current_controller))
            from PyQt6.QtWidgets import QApplication
            tops = QApplication.topLevelWidgets()
            print('Top-level widgets:', [type(w) for w in tops])
            for w in tops:
                try:
                    print('Window title:', w.windowTitle())
                except Exception:
                    pass
            # try main_controller.show_validation explicitly
            try:
                mc.show_validation(getattr(mc, 'user_id', None) or None)
                time.sleep(0.2)
                print('After mc.show_validation, current_controller =', type(mc.current_controller))
                tops = QApplication.topLevelWidgets()
                print('Top-level widgets now:', [type(w) for w in tops])
                for w in tops:
                    try:
                        print('Window title now:', w.windowTitle())
                    except Exception:
                        pass
            except Exception:
                traceback.print_exc()
        except Exception:
            traceback.print_exc()
except Exception:
    traceback.print_exc()
    sys.exit(1)
