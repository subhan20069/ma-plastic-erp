"""
Installs Accounts > Profit Distribution into the ERP.

Extract this zip INTO the ERP project folder (the one that has main.py), then run once:

    python install_profit_distribution.py

It copies the model, the service and the screen, and registers the screen in ui/main_window.py
(the original is saved as ui/main_window.py.bak_profitdistribution). Safe to run twice.
The two new tables (profit_distributions, profit_distribution_lines) are created automatically
the first time the screen opens.
"""

import os
import py_compile
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))

FILES = (
    "models/profit_distribution.py",
    "services/profit_distribution_service.py",
    "ui/views/profit_distribution_view.py",
)
MARKER = "PROFIT_DISTRIBUTION_PATCH"


def read(path):
    with open(path, "r", encoding="utf-8", newline="") as f:
        return f.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def main():
    print("Installing Profit Distribution ...")
    window = os.path.join(ROOT, "ui", "main_window.py")
    if not (os.path.exists(os.path.join(ROOT, "main.py")) and os.path.exists(window)):
        sys.exit("ERROR: yeh ERP project folder nahi hai. Zip ko us folder mein extract karein "
                 "jahan main.py hai.")
    for needed in ("ui/views/gross_profit_view.py", "ui/views/cash_payment_view.py",
                   "ui/views/account_level_view.py", "services/gross_profit_service.py"):
        if not os.path.exists(os.path.join(ROOT, needed)):
            sys.exit(f"ERROR: {needed} nahi mili. Pehle Accounts screens (install_all_accounts.py) "
                     "install karein.")

    for rel in FILES:
        src = os.path.join(ROOT, "files", rel)
        dst = os.path.join(ROOT, rel)
        if os.path.exists(src):
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy2(src, dst)
            print(f"  {rel}: written")
        elif not os.path.exists(dst):
            sys.exit(f"ERROR: {rel} is missing. Extract the whole zip into the project folder.")

    text = read(window)
    if MARKER in text:
        print("  ui/main_window.py: already patched")
    else:
        nl = "\r\n" if "\r\n" in text else "\n"
        imp_old = "from ui.views.gross_profit_view import GrossProfitView  # GROSS_PROFIT_PATCH" + nl
        reg_old = ('        self.accounts_page_views["accounts_gross_profit"] = GrossProfitView()'
                   '  # GROSS_PROFIT_PATCH' + nl)
        for old in (imp_old, reg_old):
            if old not in text:
                sys.exit("ERROR: could not find the expected text in ui/main_window.py:\n" + old)
        text = text.replace(
            imp_old,
            imp_old + "from ui.views.profit_distribution_view import ProfitDistributionView  # "
            + MARKER + nl, 1)
        text = text.replace(
            reg_old,
            reg_old + '        self.accounts_page_views["accounts_profit_distribution"] = '
            "ProfitDistributionView()  # " + MARKER + nl, 1)
        bak = window + ".bak_profitdistribution"
        if not os.path.exists(bak):
            shutil.copy2(window, bak)
        write(window, text)
        print("  ui/main_window.py: patched")

    print("\nCheck list")
    print("-" * 60)
    ok = True
    for rel in FILES + ("ui/main_window.py",):
        try:
            py_compile.compile(os.path.join(ROOT, rel), doraise=True)
            print(f"  {rel:<44} OK")
        except py_compile.PyCompileError as exc:
            ok = False
            print(f"  {rel:<44} PROBLEM - {exc.msg}")
    print("-" * 60)
    if ok:
        print("Sab OK hai. ERP ko poori tarah band kar ke dobara chalayein:  python main.py")
        print("Phir Accounts > Profit Distribution kholein.")
    else:
        print("Upar PROBLEM wali line ka text copy kar ke bhej dein.")


if __name__ == "__main__":
    main()
