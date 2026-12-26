"""
Removes Accounts > Invoices / Billing (the last Accounts submodule) from the ERP.

Run once from the project folder (the one that has main.py):

    python install_remove_invoices.py

The menu entry, its page and its title are taken out of ui/main_window.py. The old
ui/views/invoice_view.py file is left in the folder (nothing else is deleted).
The original is saved as ui/main_window.py.bak_removeinvoices. Safe to run twice.
"""

import os
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))

EDITS = [
    ("sidebar menu entry",
     '                ("invoices", "Invoices / Billing"),\n', ""),
    ("page registration",
     '            ("invoices", self.invoice_view),\n', ""),
    ("page title",
     '            "invoices": "Customer Invoicing & Commercial Billing",\n', ""),
    ("view creation",
     "        self.invoice_view = InvoiceView()\n",
     "        # INVOICES_BILLING_REMOVED: Accounts > Invoices / Billing submodule removed\n"),
    ("import",
     "from ui.views.invoice_view import InvoiceView\n", ""),
]


def main():
    print("Removing Accounts > Invoices / Billing ...")
    path = os.path.join(ROOT, "ui", "main_window.py")
    if not os.path.exists(path):
        sys.exit("ERROR: ui/main_window.py not found. Run this from the project folder (where main.py is).")
    with open(path, "r", encoding="utf-8", newline="") as f:
        text = f.read()
    nl = "\r\n" if "\r\n" in text else "\n"
    new_text, changed = text, 0
    for what, old, new in EDITS:
        old, new = old.replace("\n", nl), new.replace("\n", nl)
        if old in new_text:
            new_text = new_text.replace(old, new, 1)
            changed += 1
            print(f"  removed: {what}")
    if not changed:
        print("  already removed - nothing to do")
        return
    bak = path + ".bak_removeinvoices"
    if not os.path.exists(bak):
        shutil.copy2(path, bak)
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(new_text)
    print("Done. Accounts > Invoices / Billing is gone from the sidebar.")


if __name__ == "__main__":
    main()
