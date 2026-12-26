"""
Sales module installer for ModernOil ERP.

Run ONCE from the project root (the folder that contains main.py):

    python apply_sales_patch.py

What it does (each file is backed up as <name>.bak_sales first, and the
script is safe to run twice):
  1. models/*: fixes the broken "InventoryProduct" relationship name
     (the real class is Product) so the Sales tables can load.
  2. utils/session.py: gives Admin / Finance Manager / Accountant the
     "sales" module.
  3. ui/main_window.py:
       - registers the Sales view and sidebar entry
       - removes the thin lines around the sidebar / header labels
         (a bare "QFrame {...}" style was leaking onto every label)
       - makes the sidebar menu scrollable so the tenant box is not squeezed
"""

import os
import re
import shutil
import sys

ROOT = os.getcwd()
problems = []


def read(path):
    with open(path, "rb") as f:
        raw = f.read()
    crlf = b"\r\n" in raw
    text = raw.decode("utf-8-sig").replace("\r\n", "\n")
    return text, crlf


def write(path, text, crlf):
    if crlf:
        text = text.replace("\n", "\r\n")
    with open(path, "wb") as f:
        f.write(text.encode("utf-8"))


def backup(path):
    bak = path + ".bak_sales"
    if not os.path.exists(bak):
        shutil.copy2(path, bak)


def say(ok, msg):
    print(("  [OK]   " if ok else "  [SKIP] ") + msg)


# ----------------------------------------------------------------------
def fix_models():
    print("1) Models")
    files = [
        "models/sales_order.py", "models/sales_invoice.py",
        "models/delivery_challan.py", "models/sales_return.py",
        "models/purchase_order.py", "models/purchase_invoice.py",
        "models/purchase_return.py", "models/goods_receipt.py",
    ]
    # If a real InventoryProduct class exists somewhere, leave everything alone.
    for dirpath, _d, names in os.walk(os.path.join(ROOT, "models")):
        for n in names:
            if n.endswith(".py"):
                t, _ = read(os.path.join(dirpath, n))
                if re.search(r"^class InventoryProduct\b", t, re.M) or re.search(r"^InventoryProduct\s*=", t, re.M):
                    say(False, "an InventoryProduct class exists, models left unchanged")
                    return
    for rel in files:
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            say(False, f"{rel} not found")
            continue
        text, crlf = read(path)
        if "InventoryProduct" not in text:
            say(True, f"{rel} already fine")
            continue
        backup(path)
        write(path, text.replace("InventoryProduct", "Product"), crlf)
        say(True, f"{rel} fixed")


# ----------------------------------------------------------------------
def patch_session():
    print("2) utils/session.py")
    path = os.path.join(ROOT, "utils", "session.py")
    if not os.path.exists(path):
        problems.append("utils/session.py not found")
        return
    text, crlf = read(path)
    if "SALES_MODULE_PATCH" in text:
        say(True, "already patched")
        return
    anchor = "class SessionManager:"
    if anchor not in text:
        say(False, "anchor 'class SessionManager:' not found")
        problems.append("session.py: add 'sales' to the module list of Finance Manager and Accountant by hand")
        return
    block = (
        "# SALES_MODULE_PATCH: modules that can open the Sales screen\n"
        "for _role in (Role.ADMIN, Role.FINANCE_MANAGER, Role.ACCOUNTANT):\n"
        "    if \"sales\" not in ROLE_PERMISSIONS.setdefault(_role, []):\n"
        "        ROLE_PERMISSIONS[_role].append(\"sales\")\n\n"
    )
    backup(path)
    write(path, text.replace(anchor, block + anchor, 1), crlf)
    say(True, "sales permission added")


# ----------------------------------------------------------------------
def patch_main_window():
    print("3) ui/main_window.py")
    path = os.path.join(ROOT, "ui", "main_window.py")
    if not os.path.exists(path):
        problems.append("ui/main_window.py not found")
        return
    text, crlf = read(path)
    if "SALES_MODULE_PATCH" in text:
        say(True, "already patched")
        return
    orig = text

    def sub(name, pattern, repl, flags=0, required=True):
        nonlocal text
        repl = repl.replace('\\"', '"')
        new, n = re.subn(pattern, repl, text, count=1, flags=flags)
        if n == 1:
            text = new
            say(True, name)
        else:
            say(False, name + "  (anchor not found)")
            if required:
                problems.append(f"main_window.py: could not apply '{name}'")

    # --- register the view -------------------------------------------
    sub("import SalesView",
        r"(from ui\.views\.invoice_view import InvoiceView\n)",
        r"\1# SALES_MODULE_PATCH\nfrom ui.views.sales_view import SalesView\n"
        r"from PySide6.QtWidgets import QScrollArea\n")
    sub("create SalesView",
        r"(\n([ ]+)self\.invoice_view = InvoiceView\(\)\n)",
        r"\1\2self.sales_view = SalesView()\n")
    sub("register 'sales' view",
        r"(\n([ ]+)\(\"invoices\", self\.invoice_view\),\n)",
        r"\1\2(\"sales\", self.sales_view),\n")
    sub("sidebar entry",
        r"(\n([ ]+)\(\"invoices\", \"[^\"]*\", \"Invoices / Billing\"\),\n)",
        r"\1\2(\"sales\", \"💰\", \"Sales\"),\n")
    sub("breadcrumb title",
        r"(\n([ ]+)\"invoices\": \"[^\"]*\",\n)",
        r"\1\2\"sales\": \"Sales Orders, Invoicing & Dispatch\",\n")

    # --- thin-line fix: bare QFrame selectors leak onto every QLabel ----
    sub("sidebar style scoped (no more lines on labels)",
        r"(sidebar\.setFixedWidth\(240\)\n)",
        r"\1        sidebar.setObjectName(\"appSidebar\")\n")
    sub("sidebar selector",
        r"QFrame \{\{(\s+background-color: \{Theme\.BG_SIDEBAR\};)",
        r"QFrame#appSidebar {{\1")
    sub("header style scoped",
        r"(header\.setFixedHeight\(64\)\n)",
        r"\1        header.setObjectName(\"appHeader\")\n")
    sub("header selector",
        r"QFrame \{\{(\s+background-color: \{Theme\.BG_HEADER\};)",
        r"QFrame#appHeader {{\1")
    sub("tenant box scoped",
        r"company_box = QFrame\(\)\n([ ]+)company_box\.setStyleSheet\(\n"
        r"[ ]+f\"background-color: \{Theme\.BG_CARD\}; \"\n"
        r"[ ]+f\"border: 1px solid \{Theme\.BORDER\}; \"\n"
        r"[ ]+\"border-radius: 8px;\"\n[ ]+\)",
        "company_box = QFrame()\n"
        "        company_box.setObjectName(\"tenantBox\")\n"
        "        company_box.setFixedHeight(62)\n"
        "        company_box.setStyleSheet(\n"
        "            f\"QFrame#tenantBox {{ background-color: {Theme.BG_CARD}; \"\n"
        "            f\"border: 1px solid {Theme.BORDER}; border-radius: 8px; }} \"\n"
        "            \"QLabel { border: none; background: transparent; }\"\n"
        "        )")

    # --- scrollable menu ----------------------------------------------
    sub("scroll area for menu",
        r"([ ]+)# Navigation Button Group\n",
        r"\1# Navigation Button Group (scrollable)\n"
        r"\1nav_scroll = QScrollArea()\n"
        r"\1nav_scroll.setWidgetResizable(True)\n"
        r"\1nav_scroll.setFrameShape(QFrame.NoFrame)\n"
        r"\1nav_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)\n"
        r"\1nav_scroll.setStyleSheet(\n"
        r"\1    'QScrollArea { background: transparent; border: none; } '\n"
        r"\1    'QScrollBar:vertical { width: 6px; background: transparent; } '\n"
        r"\1    'QScrollBar::handle:vertical { background: #334155; border-radius: 3px; } '\n"
        r"\1    'QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }'\n"
        r"\1)\n"
        r"\1nav_host = QWidget()\n"
        r"\1nav_host.setStyleSheet('background: transparent;')\n"
        r"\1nav_layout = QVBoxLayout(nav_host)\n"
        r"\1nav_layout.setContentsMargins(0, 0, 0, 0)\n"
        r"\1nav_layout.setSpacing(4)\n"
        r"\1nav_scroll.setWidget(nav_host)\n")
    sub("menu buttons go into the scroll area",
        r"\blayout\.addWidget\(btn\)\n",
        "nav_layout.addWidget(btn)\n")
    sub("attach scroll area",
        r"([ ]+)(self\.nav_buttons\[mod_key\] = btn\n)",
        r"\1\2\n        nav_layout.addStretch()\n        layout.addWidget(nav_scroll, 1)\n")

    if text == orig:
        problems.append("main_window.py: nothing could be patched")
        return
    backup(path)
    write(path, text, crlf)
    print("  main_window.py written (backup: main_window.py.bak_sales)")


# ----------------------------------------------------------------------
if __name__ == "__main__":
    if not os.path.exists(os.path.join(ROOT, "main.py")):
        print("Run this from the project root (the folder that contains main.py).")
        sys.exit(1)
    for need in ("services/sales_service.py", "ui/views/sales_view.py",
                 "ui/dialogs/sales_order_dialog.py", "ui/dialogs/sales_slip_dialog.py"):
        if not os.path.exists(os.path.join(ROOT, need)):
            print(f"Missing {need}. Extract the sales module zip into the project first.")
            sys.exit(1)

    fix_models()
    patch_session()
    patch_main_window()

    print()
    if problems:
        print("Some steps need a manual look:")
        for p in problems:
            print("  -", p)
        print("Send me your current ui/main_window.py and I will merge it for you.")
        sys.exit(2)
    print("Done. Start the app: Sales is in the sidebar under Invoices / Billing.")
