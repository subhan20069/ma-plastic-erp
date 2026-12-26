"""
Installs Accounts > Cash Payment into the ERP.

Run once from the project folder (the one that has main.py):

    python install_cash_payment.py

It adds one nullable column (journal_entries.attachment_path, for the Upload File button)
through the start-up migration and registers the new screen in place of the
"coming soon" page. Original files are saved as *.bak_cashpayment. Safe to run twice.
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


def backup(path):
    bak = path + ".bak_cashpayment"
    if not os.path.exists(bak):
        shutil.copy2(path, bak)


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
    backup(path)
    write(path, new_text)
    print(f"  {rel}: patched")


def main():
    print("Installing Cash Payment ...")

    for rel in ("services/cash_payment_service.py", "ui/views/cash_payment_view.py"):
        src = os.path.join(ROOT, "files", rel)
        dst = os.path.join(ROOT, rel)
        if os.path.exists(src):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            print(f"  {rel}: written")
        elif not os.path.exists(dst):
            sys.exit(f"ERROR: {rel} is missing. Extract the whole zip into the project folder.")

    patch("models/journal_entry.py", "attachment_path", [
        ('    created_by: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)\n',
         '    created_by: Mapped[int] = mapped_column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)\n'
         '    attachment_path: Mapped[str] = mapped_column(String(500), nullable=True)  # Cash Payment: uploaded file\n'),
    ])

    patch("database/migrations.py", "def ensure_voucher_columns", [
        ("def ensure_customer_columns() -> None:",
         'def ensure_voucher_columns() -> None:\n'
         '    """Cash Payment screen: add journal_entries.attachment_path if missing."""\n'
         '    inspector = inspect(engine)\n'
         '\n'
         '    if "journal_entries" not in inspector.get_table_names():\n'
         '        return\n'
         '\n'
         '    existing = {c["name"] for c in inspector.get_columns("journal_entries")}\n'
         '\n'
         '    if "attachment_path" not in existing:\n'
         '        with engine.begin() as conn:\n'
         '            conn.execute(text(\n'
         '                "ALTER TABLE journal_entries ADD COLUMN attachment_path VARCHAR(500) NULL"\n'
         '            ))\n'
         '        logger.info("Added journal_entries.attachment_path")\n'
         '\n'
         '\n'
         'def ensure_customer_columns() -> None:'),
    ])

    patch("main.py", "ensure_voucher_columns", [
        ("    # CUSTOMER_SCREEN_PATCH: add concern_person / strn columns if missing\n",
         "    # CASH_PAYMENT_PATCH: add journal_entries.attachment_path if missing\n"
         "    try:\n"
         "        from database.migrations import ensure_voucher_columns\n"
         "        ensure_voucher_columns()\n"
         "    except Exception as e:\n"
         "        logger.error(f\"Cash payment migration notice: {e}\")\n"
         "\n"
         "    # CUSTOMER_SCREEN_PATCH: add concern_person / strn columns if missing\n"),
    ])

    patch("ui/main_window.py", "CASH_PAYMENT_PATCH", [
        ("from ui.views.account_level_view import AccountLevel1View, AccountLevel2View  # ACCOUNT_LEVELS_PATCH\n",
         "from ui.views.account_level_view import AccountLevel1View, AccountLevel2View  # ACCOUNT_LEVELS_PATCH\n"
         "from ui.views.cash_payment_view import CashPaymentView  # CASH_PAYMENT_PATCH\n"),
        ('        self.accounts_page_views["accounts_level2"] = AccountLevel2View()  # ACCOUNT_LEVELS_PATCH\n',
         '        self.accounts_page_views["accounts_level2"] = AccountLevel2View()  # ACCOUNT_LEVELS_PATCH\n'
         '        self.accounts_page_views["accounts_cash_payment"] = CashPaymentView()  # CASH_PAYMENT_PATCH\n'),
    ])

    print("Done. Start the ERP - Accounts > Cash Payment is ready.")


if __name__ == "__main__":
    main()
