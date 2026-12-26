"""
One-step install of Accounts > Chart Of Account, Cash Payment, Cash Receipt,
Bank Payment, Bank Receipt, Journal Voucher, Opening Balance, Ledger and Cash Book,
and removes the Accounts > Invoices / Billing submodule.

Extract the whole zip INTO the ERP project folder (the one that has main.py), then run:

    python install_all_accounts.py

It installs the three screens, then prints a check list. Running it again is safe and
works as a check: every line must say OK.
"""

import os
import py_compile
import runpy
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))

SCREENS = [
    ("Chart Of Account", "accounts_chart_of_account", "ui/views/chart_of_account_view.py",
     "services/chart_of_account_service.py"),
    ("Cash Payment", "accounts_cash_payment", "ui/views/cash_payment_view.py",
     "services/cash_payment_service.py"),
    ("Cash Receipt", "accounts_cash_receipt", "ui/views/cash_receipt_view.py",
     "services/cash_receipt_service.py"),
    ("Bank Payment", "accounts_bank_payment", "ui/views/bank_payment_view.py",
     "services/bank_payment_service.py"),
    ("Bank Receipt", "accounts_bank_receipt", "ui/views/bank_receipt_view.py",
     "services/bank_receipt_service.py"),
    ("Journal Voucher", "accounts_journal_voucher", "ui/views/journal_voucher_view.py",
     "services/journal_voucher_service.py"),
    ("Opening Balance", "accounts_opening_balance", "ui/views/opening_balance_view.py",
     "services/opening_balance_service.py"),
    ("Ledger", "accounts_ledger", "ui/views/ledger_view.py",
     "services/ledger_service.py"),
    ("Cash Book", "accounts_cash_book", "ui/views/cash_book_view.py",
     "services/cash_book_service.py"),
]


def main():
    print("Project folder :", ROOT)
    print("Python         :", sys.executable)
    if not (os.path.exists(os.path.join(ROOT, "main.py"))
            and os.path.exists(os.path.join(ROOT, "ui", "main_window.py"))):
        sys.exit("\nERROR: yeh ERP project folder nahi hai (main.py ya ui/main_window.py nahi mila).\n"
                 "Zip ko us folder mein extract karein jahan main.py hai, phir dobara chalayein.")
    print()

    for name in ("install_chart_of_account.py", "install_cash_payment.py", "install_cash_receipt.py",
                 "install_bank_vouchers.py", "install_journal_voucher.py",
                 "install_opening_ledger.py", "install_cash_book.py", "install_remove_invoices.py"):
        runpy.run_path(os.path.join(ROOT, name), run_name="__main__")
        print()

    print("Check list")
    print("-" * 60)
    with open(os.path.join(ROOT, "ui", "main_window.py"), "r", encoding="utf-8") as f:
        window = f.read()
    all_ok = True
    for title, key, view, service in SCREENS:
        problems = []
        for rel in (view, service):
            path = os.path.join(ROOT, rel)
            if not os.path.exists(path):
                problems.append(f"{rel} missing")
                continue
            try:
                py_compile.compile(path, doraise=True)
            except py_compile.PyCompileError as exc:
                problems.append(f"{rel}: {exc.msg}")
        if f'accounts_page_views["{key}"]' not in window:
            problems.append("not registered in ui/main_window.py")
        status = "OK" if not problems else "PROBLEM - " + "; ".join(problems)
        all_ok = all_ok and not problems
        print(f"  {title:<18} {status}")
    gone = '("invoices", "Invoices / Billing")' not in window
    all_ok = all_ok and gone
    print(f"  {'Invoices / Billing':<18} " + ("OK (removed)" if gone else "PROBLEM - still in the menu"))
    print("-" * 60)

    if all_ok:
        print("\nSab OK hai. Ab ERP ko poori tarah band karein (agar khula hai) aur isi folder se chalayein:")
        print(f'    cd "{ROOT}"')
        print("    python main.py")
    else:
        print("\nUpar PROBLEM wali line ka text copy kar ke bhej dein.")


if __name__ == "__main__":
    main()
