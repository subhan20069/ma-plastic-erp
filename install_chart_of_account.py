"""
Installs Accounts > Chart Of Account into the ERP.

Run once from the project folder (the one that has main.py):

    python install_chart_of_account.py

It adds one nullable column (chart_of_accounts.opening_date) through the start-up
migration, and registers the new screen in place of the "coming soon" page.
Original files are saved as *.bak_chartofaccount. Safe to run twice.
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
    bak = path + ".bak_chartofaccount"
    if not os.path.exists(bak):
        shutil.copy2(path, bak)


def nl_of(text):
    return "\r\n" if "\r\n" in text else "\n"


def patch(rel, marker, edits):
    """edits: list of (old, new); each old must exist unless marker is already in the file."""
    path = os.path.join(ROOT, rel)
    if not os.path.exists(path):
        sys.exit(f"ERROR: {rel} not found. Run this from the project folder.")
    text = read(path)
    if marker in text:
        print(f"  {rel}: already patched")
        return
    nl = nl_of(text)
    new_text = text
    for old, new in edits:
        old = old.replace("\n", nl)
        new = new.replace("\n", nl)
        if old not in new_text:
            sys.exit(f"ERROR: could not find the expected text in {rel}:\n{old}")
        new_text = new_text.replace(old, new, 1)
    backup(path)
    write(path, new_text)
    print(f"  {rel}: patched")


def main():
    print("Installing Chart Of Account ...")

    for rel in ("services/chart_of_account_service.py", "ui/views/chart_of_account_view.py"):
        src = os.path.join(ROOT, "files", rel)
        dst = os.path.join(ROOT, rel)
        if os.path.exists(src):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            print(f"  {rel}: written")
        elif not os.path.exists(dst):
            sys.exit(f"ERROR: {rel} is missing.")

    patch("models/account.py", "opening_date", [
        ("from sqlalchemy import String, Integer, ForeignKey\n",
         "from datetime import date\nfrom sqlalchemy import String, Integer, ForeignKey, Date\n"),
        ('    status: Mapped[str] = mapped_column(String(20), default="Active", nullable=False)\n',
         '    status: Mapped[str] = mapped_column(String(20), default="Active", nullable=False)\n'
         '    opening_date: Mapped[date] = mapped_column(Date, nullable=True)  # Chart Of Account screen\n'),
    ])

    patch("database/migrations.py", "def ensure_account_columns", [
        ("def ensure_customer_columns() -> None:",
         'def ensure_account_columns() -> None:\n'
         '    """Chart Of Account screen: add opening_date to chart_of_accounts if missing."""\n'
         '    inspector = inspect(engine)\n'
         '\n'
         '    if "chart_of_accounts" not in inspector.get_table_names():\n'
         '        return\n'
         '\n'
         '    existing = {c["name"] for c in inspector.get_columns("chart_of_accounts")}\n'
         '\n'
         '    if "opening_date" not in existing:\n'
         '        with engine.begin() as conn:\n'
         '            conn.execute(text(\n'
         '                "ALTER TABLE chart_of_accounts ADD COLUMN opening_date DATE NULL"\n'
         '            ))\n'
         '        logger.info("Added chart_of_accounts.opening_date")\n'
         '\n'
         '\n'
         'def ensure_customer_columns() -> None:'),
    ])

    patch("main.py", "ensure_account_columns", [
        ("    # CUSTOMER_SCREEN_PATCH: add concern_person / strn columns if missing\n",
         "    # CHART_OF_ACCOUNT_PATCH: add chart_of_accounts.opening_date if missing\n"
         "    try:\n"
         "        from database.migrations import ensure_account_columns\n"
         "        ensure_account_columns()\n"
         "    except Exception as e:\n"
         "        logger.error(f\"Chart of account migration notice: {e}\")\n"
         "\n"
         "    # CUSTOMER_SCREEN_PATCH: add concern_person / strn columns if missing\n"),
    ])

    patch("ui/main_window.py", "CHART_OF_ACCOUNT_PATCH", [
        ("from ui.views.account_level_view import AccountLevel1View, AccountLevel2View  # ACCOUNT_LEVELS_PATCH\n",
         "from ui.views.account_level_view import AccountLevel1View, AccountLevel2View  # ACCOUNT_LEVELS_PATCH\n"
         "from ui.views.chart_of_account_view import ChartOfAccountView  # CHART_OF_ACCOUNT_PATCH\n"),
        ('        self.accounts_page_views["accounts_level2"] = AccountLevel2View()  # ACCOUNT_LEVELS_PATCH\n',
         '        self.accounts_page_views["accounts_level2"] = AccountLevel2View()  # ACCOUNT_LEVELS_PATCH\n'
         '        self.accounts_page_views["accounts_chart_of_account"] = ChartOfAccountView()  # CHART_OF_ACCOUNT_PATCH\n'),
    ])

    print("Done. Start the ERP - Accounts > Chart Of Account is ready.")


if __name__ == "__main__":
    main()
