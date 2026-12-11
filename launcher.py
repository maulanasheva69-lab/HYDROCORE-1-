
import os
import sys
import threading
import time
import webbrowser
import urllib.request
from pathlib import Path

from streamlit.web import cli as stcli

# Menentukan lokasi file aplikasi
if getattr(sys, "frozen", False):
    APP_DIR = Path(sys._MEIPASS)
else:
    APP_DIR = Path(__file__).resolve().parent

# Menentukan direktori kerja aplikasi
os.chdir(APP_DIR)

# Konfigurasi Streamlit
sys.argv = [
    "streamlit",
    "run",
    str(APP_DIR / "app.py"),
    "--global.developmentMode=false",
    "--server.headless=true",
    "--server.address=localhost",
    "--server.port=8501",
    "--browser.serverAddress=localhost",
    "--browser.gatherUsageStats=false",
]

# Membuka browser otomatis setelah server aktif
def open_browser_when_ready():
    url = "http://localhost:8501"

    for _ in range(90):
        try:
            urllib.request.urlopen(url, timeout=1)
            webbrowser.open(url)
            return
        except Exception:
            time.sleep(1)

if __name__ == "__main__":
    browser_thread = threading.Thread(
        target=open_browser_when_ready,
        daemon=True
    )

    browser_thread.start()

    sys.exit(stcli.main())