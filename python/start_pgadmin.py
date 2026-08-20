#!/usr/bin/env python3
"""
start_pgadmin.py

A minimal pgAdmin4 runner intended to be bundled with PyInstaller.
It configures pgAdmin to run in desktop (server_mode=False) and to bind to localhost.

Notes:
- The script attempts to import the installed pgAdmin package. If import paths differ,
  adjust the import logic below.
"""
import os
import sys
import socket
from pathlib import Path

# Configuration defaults (can be overridden by env vars)
PORT = int(os.environ.get("PGADMIN_PORT", "5050"))
HOST = os.environ.get("PGADMIN_HOST", "127.0.0.1")
DATA_DIR = os.environ.get("PGADMIN_DATA_DIR", str(Path.home() / ".local" / "share" / "my-electron-pgadmin" / "pgadmin-data"))
os.makedirs(DATA_DIR, exist_ok=True)

# Ensure pgAdmin runs in desktop (single-user) mode and uses our data dir
os.environ["PGADMIN_CONFIG_SERVER_MODE"] = "False"
os.environ["PGADMIN_CONFIG_DATA_DIR"] = DATA_DIR
# Avoid pgAdmin trying to open an external browser
os.environ["PGADMIN_CONFIG_DEFAULT_SERVER"] = ""
os.environ["PGADMIN_CONFIG_MASTER_PASSWORD_REQUIRED"] = "False"

# Try to import pgAdmin4 in several ways
app = None
try:
    # pip-installable package name (common)
    import pgadmin4 as pgpkg
    try:
        from pgadmin4 import create_app
    except Exception:
        # fallback if pkg exposes submodule path
        from pgadmin4.pgAdmin import create_app
    app = create_app()
except Exception:
    # Try the alternate module path used by some distributions
    try:
        import pgadmin
        from pgadmin import create_app
        app = create_app()
    except Exception as e:
        print("Failed to import pgAdmin4 package:", e, file=sys.stderr)
        print("Available sys.path:", sys.path, file=sys.stderr)
        sys.exit(1)

def is_port_open(host, port):
    with socket.socket() as s:
        try:
            s.settimeout(0.5)
            s.connect((host, port))
            return True
        except OSError:
            return False

if __name__ == "__main__":
    if is_port_open(HOST, PORT):
        print(f"{HOST}:{PORT} already in use", file=sys.stderr)
        sys.exit(2)

    print(f"Starting pgAdmin4 on http://{HOST}:{PORT} (data dir: {DATA_DIR})")
    try:
        # Note: using Flask's app.run is sufficient for a local desktop runtime.
        app.run(host=HOST, port=PORT, threaded=True)
    except Exception as e:
        print("pgAdmin failed to start:", e, file=sys.stderr)
        sys.exit(1)
