import sys
import os
sys.path.append(os.getcwd())

from backend.main import app

print("\nREGISTERED ROUTES:")
for route in app.routes:
    if hasattr(route, "methods"):
        print(f"{route.methods} {route.path}")
    else:
        print(f"{route.path}")
