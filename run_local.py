#!/usr/bin/env python3
"""Lanza el servidor local y abre la app en el navegador."""

import os
import sys
import threading
import webbrowser
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from database import init_db

init_db()

from app import app

def open_browser():
    time.sleep(1.5)
    webbrowser.open("http://localhost:5000")

threading.Thread(target=open_browser, daemon=True).start()

port = int(os.environ.get("PORT", 5000))
print(f"\n  🖥️  PC Checklist App corriendo en:")
print(f"  📍  http://localhost:{port}")
print(f"  ⏹  Ctrl+C para detener\n")

app.run(host="0.0.0.0", port=port, debug=True)
