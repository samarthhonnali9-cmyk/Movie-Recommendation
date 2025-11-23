import py_compile
import sys
try:
    py_compile.compile('app.py', doraise=True)
    print('compiled ok')
except Exception as e:
    print('compile error:', e)
    sys.exit(1)
