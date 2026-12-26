"""
Accounts > Level1 / Level2 patch.  Run from the project folder (next to main.py):

    python apply_account_levels_patch.py

Needs these 3 new files already in place (they come in the same zip):
    services/account_level_codes.py
    services/account_level_service.py
    ui/views/account_level_view.py

It only edits ui/main_window.py (backup: ui/main_window.py.bak_accountlevels):
the "Level1" and "Level2" sidebar entries then open the real screens instead of the
empty placeholder pages. No database change is made. Running it twice is safe.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(HERE, "ui", "main_window.py")
NEEDED = [
    os.path.join(HERE, "services", "account_level_codes.py"),
    os.path.join(HERE, "services", "account_level_service.py"),
    os.path.join(HERE, "ui", "views", "account_level_view.py"),
]
TAG = "ACCOUNT_LEVELS_PATCH"

IMPORT_ANCHOR = "from ui.views.accounts_pages import ACCOUNTS_PAGES, AccountsPage"
IMPORT_NEW = (
    "\nfrom ui.views.account_level_view import AccountLevel1View, AccountLevel2View  # " + TAG
)

REG_ANCHOR = (
    "        self.accounts_page_views = {\n"
    "            key: AccountsPage(title, desc) for key, (title, desc) in ACCOUNTS_PAGES.items()\n"
    "        }\n"
)
REG_NEW = (
    '        self.accounts_page_views["accounts_level1"] = AccountLevel1View()  # ' + TAG + "\n"
    '        self.accounts_page_views["accounts_level2"] = AccountLevel2View()  # ' + TAG + "\n"
)


def main():
    missing = [p for p in NEEDED if not os.path.exists(p)]
    if missing:
        sys.exit("These files are missing, copy them into the project first:\n  " + "\n  ".join(missing))
    if not os.path.exists(TARGET):
        sys.exit("ui/main_window.py not found. Run this from the project folder: " + HERE)

    with open(TARGET, encoding="utf-8", newline="") as fh:
        src = fh.read()
    if TAG in src:
        print("ui/main_window.py is already patched - nothing to do.")
        return

    nl = "\r\n" if "\r\n" in src else "\n"
    work = src.replace("\r\n", "\n")
    for name, anchor in (("import", IMPORT_ANCHOR), ("Accounts pages", REG_ANCHOR)):
        if work.count(anchor) != 1:
            sys.exit("Could not find the %s lines in ui/main_window.py - nothing was changed." % name)

    shutil.copyfile(TARGET, TARGET + ".bak_accountlevels")
    work = work.replace(IMPORT_ANCHOR, IMPORT_ANCHOR + IMPORT_NEW, 1)
    work = work.replace(REG_ANCHOR, REG_ANCHOR + REG_NEW, 1)
    with open(TARGET, "w", encoding="utf-8", newline="") as fh:
        fh.write(work.replace("\n", nl))
    print("ui/main_window.py patched (backup: ui/main_window.py.bak_accountlevels).")
    print("Close the ERP completely and start it again with: python main.py")


if __name__ == "__main__":
    main()
