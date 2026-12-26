"""
Installs Accounts > Journal Voucher into the ERP.

Needs the Cash Payment patch first (it adds the upload column used by every voucher):
install_cash_payment.py - or just use install_all_accounts.py, which does everything.

Run once from the project folder (the one that has main.py):

    python install_journal_voucher.py

Original files are saved as *.bak_journalvoucher. Safe to run twice.
"""

import os
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))

FILES = (
    "services/journal_voucher_service.py",
    "ui/views/journal_voucher_view.py",
)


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
    bak = path + ".bak_journalvoucher"
    if not os.path.exists(bak):
        shutil.copy2(path, bak)
    write(path, new_text)
    print(f"  {rel}: patched")


def main():
    print("Installing Journal Voucher ...")

    journal = os.path.join(ROOT, "models", "journal_entry.py")
    shared = os.path.join(ROOT, "services", "cash_payment_service.py")
    if (not os.path.exists(journal) or "attachment_path" not in read(journal)
            or not os.path.exists(shared)):
        sys.exit("ERROR: Cash Payment is not installed yet.\n"
                 "First run:  python install_cash_payment.py   (or use install_all_accounts.py)")

    for rel in FILES:
        src = os.path.join(ROOT, "files", rel)
        dst = os.path.join(ROOT, rel)
        if os.path.exists(src):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            print(f"  {rel}: written")
        elif not os.path.exists(dst):
            sys.exit(f"ERROR: {rel} is missing. Extract the whole zip into the project folder.")

    patch("ui/main_window.py", "JOURNAL_VOUCHER_PATCH", [
        ("from ui.views.account_level_view import AccountLevel1View, AccountLevel2View  # ACCOUNT_LEVELS_PATCH\n",
         "from ui.views.account_level_view import AccountLevel1View, AccountLevel2View  # ACCOUNT_LEVELS_PATCH\n"
         "from ui.views.journal_voucher_view import JournalVoucherView  # JOURNAL_VOUCHER_PATCH\n"),
        ('        self.accounts_page_views["accounts_level2"] = AccountLevel2View()  # ACCOUNT_LEVELS_PATCH\n',
         '        self.accounts_page_views["accounts_level2"] = AccountLevel2View()  # ACCOUNT_LEVELS_PATCH\n'
         '        self.accounts_page_views["accounts_journal_voucher"] = JournalVoucherView()  # JOURNAL_VOUCHER_PATCH\n'),
    ])

    print("Done. Start the ERP - Accounts > Journal Voucher is ready.")


if __name__ == "__main__":
    main()
