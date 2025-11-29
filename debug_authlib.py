import sys
import os

print("Python Executable:", sys.executable)
print("System Path:")
for p in sys.path:
    print(p)

try:
    import authlib
    print("Authlib imported successfully!")
    print("Authlib file:", authlib.__file__)
except ImportError as e:
    print("Failed to import authlib:", e)

try:
    import flask
    print("Flask imported successfully!")
except ImportError as e:
    print("Failed to import flask:", e)
