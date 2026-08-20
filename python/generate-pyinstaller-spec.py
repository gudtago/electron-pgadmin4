#!/usr/bin/env python3
"""
generate-pyinstaller-spec.py

Utility to find pgAdmin's package paths and print the --add-data arguments for PyInstaller.
Run this inside the virtualenv where pgadmin4 is installed.
It prints shell-escaped --add-data and --add-binary arguments to include static/template files
and common native libraries discovered for psycopg2/libpq.

Usage: python3 generate-pyinstaller-spec.py
"""
import pkgutil
import importlib
import os
import sys
import shutil

def safe_print(s):
    sys.stdout.write(s + "\n")

def locate_pgadmin():
    candidates = ["pgadmin4", "pgadmin"]
    for name in candidates:
        try:
            mod = importlib.import_module(name)
            path = os.path.dirname(mod.__file__)
            return name, path
        except Exception:
            continue
    return None, None

def find_datas(pkg_path):
    datas = []
    # common subdirs to include
    subdirs = ["web", "pgAdmin4", "pgAdmin", "static", "templates"]
    for root, dirs, files in os.walk(pkg_path):
        for sub in subdirs:
            p = os.path.join(pkg_path, sub)
            if os.path.exists(p):
                datas.append((p, os.path.join("pgadmin", sub)))
    return datas

def find_libpq():
    # Try to find libpq in the system (ldconfig)
    libpq_paths = []
    possible = ["/usr/lib", "/usr/lib/x86_64-linux-gnu", "/usr/lib64", "/lib", "/lib/x86_64-linux-gnu"]
    for base in possible:
        for root, dirs, files in os.walk(base):
            for f in files:
                if f.startswith("libpq.so"):
                    libpq_paths.append(os.path.join(root, f))
    return libpq_paths

if __name__ == "__main__":
    name, pkg_path = locate_pgadmin()
    if not pkg_path:
        print("# ERROR: Could not locate pgAdmin package. Ensure it is installed in the current Python environment.", file=sys.stderr)
        sys.exit(2)
    safe_print(f"# Found pgAdmin package '{name}' at: {pkg_path}")
    datas = []
    # Common locations
    for candidate in ["web", "pgAdmin4", "pgAdmin", "static", "templates"]:
        p = os.path.join(pkg_path, candidate)
        if os.path.exists(p):
            datas.append((p, os.path.join("pgadmin", candidate)))

    for src, dest in datas:
        safe_print(f"--add-data \"{src}:{dest}\"")

    libpq = find_libpq()
    for p in libpq:
        safe_print(f"--add-binary \"{p}:.\"")

    if not datas:
        safe_print("# WARNING: No pgAdmin static/templates found automatically; you may need to adjust --add-data paths.")
