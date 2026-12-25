"""Safely add the Endometriosis module registration to the existing app.py."""
from datetime import datetime
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parent
APP_FILE = ROOT / "app.py"
MODULE_FILE = ROOT / "endometriosis_module.py"
SEED_FILE = ROOT / "endometriosis_seed.json"

for required in (APP_FILE, MODULE_FILE, SEED_FILE):
    if not required.exists():
        print(f"Missing required file: {required.name}")
        sys.exit(1)

source = APP_FILE.read_text(encoding="utf-8-sig")
registration = "register_endometriosis_module(app, db)"
if registration in source:
    print("Endometriosis module registration is already present. No change made.")
    sys.exit(0)

marker = "db = SQLAlchemy(app)"
if source.count(marker) != 1:
    print(f"Expected exactly one '{marker}' line; found {source.count(marker)}. No change made.")
    print("Please do not edit app.py manually; share this result for a tailored patch.")
    sys.exit(2)

backup = ROOT / f"app.py.bak-endometriosis-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
shutil.copy2(APP_FILE, backup)
insertion = (
    marker
    + "\n\n# ELORA MEDAI — additive Endometriosis Research Library\n"
    + "from endometriosis_module import register_endometriosis_module\n"
    + "register_endometriosis_module(app, db)"
)
source = source.replace(marker, insertion, 1)
APP_FILE.write_text(source, encoding="utf-8")
print("Endometriosis module registered in app.py.")
print(f"Backup created: {backup.name}")
print("Next run: python -m py_compile app.py endometriosis_module.py")
