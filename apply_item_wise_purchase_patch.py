"""
Adds the Item Wise Purchase screen to the ERP.

Run once from the project folder (the one that contains main.py):

    python apply_item_wise_purchase_patch.py

It only adds 2 lines to ui/main_window.py (a backup ui/main_window.py.bak_itemwisepurchase
is made first). Running it again does nothing.
"""
import os
import shutil
import sys

TARGET = os.path.join("ui", "main_window.py")
TAG = "ITEM_WISE_PURCHASE_PATCH"

IMPORT_ANCHOR = "from ui.views.purchase_return_view import PurchaseReturnView  # PURCHASE_RETURN_PATCH"
IMPORT_NEW = ("\nfrom ui.views.item_wise_purchase_view import ItemWisePurchaseView  # "
              + TAG)

REG_ANCHOR = 'self.purchase_page_views["purchase_return"] = PurchaseReturnView()  # PURCHASE_RETURN_PATCH'
REG_NEW = ('\n        self.purchase_page_views["item_wise_purchase"] = ItemWisePurchaseView()  # '
           + TAG)


def main():
    for f in ("services/item_wise_purchase_service.py", "ui/views/item_wise_purchase_view.py"):
        if not os.path.exists(f):
            sys.exit(f"Missing file: {f}  (copy the new files into the project first)")
    if not os.path.exists(TARGET):
        sys.exit("Run this from the project folder (ui/main_window.py not found).")

    with open(TARGET, encoding="utf-8") as fh:
        src = fh.read()
    if TAG in src:
        print("Already applied - nothing to do.")
        return
    if IMPORT_ANCHOR not in src or REG_ANCHOR not in src:
        sys.exit("Could not find the Purchase Return lines in ui/main_window.py. "
                 "Add the two lines by hand (see README).")

    shutil.copyfile(TARGET, TARGET + ".bak_itemwisepurchase")
    src = src.replace(IMPORT_ANCHOR, IMPORT_ANCHOR + IMPORT_NEW, 1)
    src = src.replace(REG_ANCHOR, REG_ANCHOR + REG_NEW, 1)
    with open(TARGET, "w", encoding="utf-8", newline="") as fh:
        fh.write(src)
    print("Done. Item Wise Purchase is now wired into the Purchase menu.")


if __name__ == "__main__":
    main()
