import importlib, traceback, sys
modules = ['controller.main_controller']
for m in modules:
    try:
        importlib.import_module(m)
        print(m + ' OK')
    except Exception:
        traceback.print_exc()
        sys.exit(1)
print('All checks passed')
