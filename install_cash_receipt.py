"""
Installs Accounts > Cash Receipt into the ERP.

Needs the Cash Payment patch to be installed first (install_cash_payment.py):
it shares its styles and the upload column.

Run once from the project folder (the one that has main.py):

    python install_cash_receipt.py

Original files are saved as *.bak_cashreceipt. Safe to run twice.
"""

import os
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))


def read(path):
    with open(path, "r", encoding="utf-8", newline="") as f:
        return f.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def patch(rel, marker, edits):
    path = os.path.join(ROOT, rel)
    if not os.path.exists(path):
        sys.exit(f"ERROR: {rel} not found. Run this from the project folder (where main.py is).")
    text = read(path)
    if marker in text:
        print(f"  {rel}: already patched")
        return
    nl = "\r\n" if "\r\n" in text else "\n"
    new_text = text
    for old, new in edits:
        old, new = old.replace("\n", nl), new.replace("\n", nl)
        if old not in new_text:
            sys.exit(f"ERROR: could not find the expected text in {rel}:\n{old}")
        new_text = new_text.replace(old, new, 1)
    bak = path + ".bak_cashreceipt"
    if not os.path.exists(bak):
        shutil.copy2(path, bak)
    write(path, new_text)
    print(f"  {rel}: patched")


def main():
    print("Installing Cash Receipt ...")

    for rel in ("services/cash_payment_service.py", "ui/views/cash_payment_view.py"):
        if not os.path.exists(os.path.join(ROOT, rel)):
            sys.exit("ERROR: Cash Payment is not installed yet.\n"
                     "First run:  python install_cash_payment.py   (from cash_payment_patch.zip)")

    for rel in ("services/cash_receipt_service.py", "ui/views/cash_receipt_view.py"):
        src = os.path.join(ROOT, "files", rel)
        dst = os.path.join(ROOT, rel)
        if os.path.exists(src):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            print(f"  {rel}: written")
        elif not os.path.exists(dst):
            sys.exit(f"ERROR: {rel} is missing. Extract the whole zip into the project folder.")

    patch("ui/main_window.py", "CASH_RECEIPT_PATCH", [
        ("from ui.views.account_level_view import AccountLevel1View, AccountLevel2View  # ACCOUNT_LEVELS_PATCH\n",
         "from ui.views.account_level_view import AccountLevel1View, AccountLevel2View  # ACCOUNT_LEVELS_PATCH\n"
         "from ui.views.cash_receipt_view import CashReceiptView  # CASH_RECEIPT_PATCH\n"),
        ('        self.accounts_page_views["accounts_level2"] = AccountLevel2View()  # ACCOUNT_LEVELS_PATCH\n',
         '        self.accounts_page_views["accounts_level2"] = AccountLevel2View()  # ACCOUNT_LEVELS_PATCH\n'
         '        self.accounts_page_views["accounts_cash_receipt"] = CashReceiptView()  # CASH_RECEIPT_PATCH\n'),
    ])

    print("Done. Start the ERP - Accounts > Cash Receipt is ready.")


if __name__ == "__main__":
    main()
