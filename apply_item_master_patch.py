"""
Item Master patch for ModernOil ERP  (Brands / Item Registration / Opening Stock)

Run ONCE from the project root (the folder that contains main.py):

    python apply_item_master_patch.py

It edits 5 existing files (a .bak_itemmaster backup is made first) and is
safe to run again - already patched files are skipped.
"""

import os
import shutil
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SUFFIX = ".bak_itemmaster"


def read(path):
    with open(path, "r", encoding="utf-8", newline="") as fh:
        return fh.read()


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def nl_of(text):
    return "\r\n" if "\r\n" in text else "\n"


def insert_after(text, anchor, addition, nl):
    """Insert `addition` (list of lines) right after the line holding anchor."""
    pos = text.find(anchor)
    if pos < 0:
        raise ValueError(f"anchor not found: {anchor!r}")
    end = text.find("\n", pos)
    end = len(text) if end < 0 else end + 1
    block = nl.join(addition) + nl
    if end == len(text) and not text.endswith("\n"):
        block = nl + block
    return text[:end] + block + text[end:]


def insert_before(text, anchor, addition, nl):
    pos = text.find(anchor)
    if pos < 0:
        raise ValueError(f"anchor not found: {anchor!r}")
    line_start = text.rfind("\n", 0, pos) + 1
    return text[:line_start] + nl.join(addition) + nl + text[line_start:]


def patch_file(rel, marker, func):
    path = os.path.join(ROOT, rel)
    if not os.path.exists(path):
        print(f"[SKIP] {rel} not found")
        return False
    text = read(path)
    if marker in text:
        print(f"[OK]   {rel} already patched")
        return True
    nl = nl_of(text)
    try:
        new_text = func(text, nl)
    except ValueError as exc:
        print(f"[FAIL] {rel}: {exc}")
        return False
    shutil.copy2(path, path + SUFFIX)
    write(path, new_text)
    print(f"[DONE] {rel} patched (backup: {os.path.basename(path)}{SUFFIX})")
    return True


# ---------------------------------------------------------------- inventory
def p_inventory(t, nl):
    t = insert_after(
        t, "from database.base import Base, TimestampMixin",
        ["from models.brand import Brand  # noqa: F401  (ITEM_MASTER_PATCH)"],
        nl,
    )
    t = insert_before(
        t, '    stock_movements: Mapped[list["StockMovement"]] = relationship(',
        [
            "    # ITEM_MASTER_PATCH: brand and purchase rate",
            "    brand_id: Mapped[int | None] = mapped_column(",
            '        ForeignKey("inventory_brands.id", ondelete="SET NULL"),',
            "        nullable=True,",
            "        index=True,",
            "    )",
            "",
            "    purchase_rate: Mapped[Decimal] = mapped_column(",
            "        Numeric(12, 2),",
            "        nullable=False,",
            '        default=Decimal("0.00"),',
            "    )",
            "",
            '    brand = relationship("Brand")',
            "",
        ],
        nl,
    )
    return t


# ---------------------------------------------------------- models/__init__
def p_models_init(t, nl):
    t = insert_after(
        t, "from models.inventory import Product, StockMovement",
        [
            "from models.brand import Brand  # ITEM_MASTER_PATCH",
            "from models.opening_stock import OpeningStock",
        ],
        nl,
    )
    t = t.replace('"StockMovement",', '"StockMovement",' + nl + '    "Brand",' + nl + '    "OpeningStock",', 1)
    return t


# -------------------------------------------------------------- main_window
def p_main_window(t, nl):
    t = insert_after(
        t, "from ui.views.supplier_view import SupplierView",
        [
            "# ITEM_MASTER_PATCH",
            "from ui.views.brand_view import BrandView",
            "from ui.views.item_registration_view import ItemRegistrationView",
            "from ui.views.opening_stock_view import OpeningStockView",
        ],
        nl,
    )
    t = insert_after(
        t, "self.supplier_view = SupplierView()",
        [
            "        self.brand_view = BrandView()",
            "        self.item_registration_view = ItemRegistrationView()",
            "        self.opening_stock_view = OpeningStockView()",
        ],
        nl,
    )
    t = insert_after(
        t, '("suppliers", self.supplier_view),',
        [
            '            ("brands", self.brand_view),',
            '            ("item_registration", self.item_registration_view),',
            '            ("opening_stock", self.opening_stock_view),',
        ],
        nl,
    )
    t = insert_after(
        t, '("inventory", "📦", "Inventory"),',
        [
            '            ("brands", "🏷️", "Brands"),',
            '            ("item_registration", "📝", "Item Registration"),',
            '            ("opening_stock", "📥", "Opening Stock"),',
        ],
        nl,
    )
    t = insert_after(
        t, '"suppliers": "Supplier Management",',
        [
            '            "brands": "Brands & Product Grouping",',
            '            "item_registration": "Item Registration & Rates",',
            '            "opening_stock": "Opening Stock Balances",',
        ],
        nl,
    )
    return t


# ------------------------------------------------------------------ session
def p_session(t, nl):
    return insert_before(
        t, "class SessionManager:",
        [
            "# ITEM_MASTER_PATCH: Brands, Item Registration, Opening Stock",
            "for _role in (Role.ADMIN, Role.FINANCE_MANAGER):",
            '    for _mod in ("brands", "item_registration", "opening_stock"):',
            "        if _mod not in ROLE_PERMISSIONS.setdefault(_role, []):",
            "            ROLE_PERMISSIONS[_role].append(_mod)",
            "",
        ],
        nl,
    )


# --------------------------------------------------------------------- main
def p_main(t, nl):
    return insert_before(
        t, "    # 2. Initialize Qt Application",
        [
            "    # ITEM_MASTER_PATCH: add brand_id / purchase_rate columns if missing",
            "    try:",
            "        from database.migrations import ensure_item_master_columns",
            "        ensure_item_master_columns()",
            "    except Exception as e:",
            '        logger.error(f"Item master migration notice: {e}")',
            "",
        ],
        nl,
    )


def main():
    needed = [
        "models/brand.py", "models/opening_stock.py",
        "database/migrations.py",
        "services/brand_service.py", "services/item_service.py",
        "services/opening_stock_service.py",
        "ui/views/master_common.py", "ui/views/brand_view.py",
        "ui/views/item_registration_view.py", "ui/views/opening_stock_view.py",
        "ui/dialogs/inventory_masters.py",
    ]
    missing = [f for f in needed if not os.path.exists(os.path.join(ROOT, f))]
    if missing:
        print("Copy these new files into the project first:")
        for f in missing:
            print("  -", f)
        sys.exit(1)

    results = [
        patch_file("models/inventory.py", "ITEM_MASTER_PATCH", p_inventory),
        patch_file("models/__init__.py", "ITEM_MASTER_PATCH", p_models_init),
        patch_file("ui/main_window.py", "ITEM_MASTER_PATCH", p_main_window),
        patch_file("utils/session.py", "ITEM_MASTER_PATCH", p_session),
        patch_file("main.py", "ITEM_MASTER_PATCH", p_main),
    ]

    print()
    if all(results):
        print("All done. Start the app with:  python main.py")
    else:
        print("Some files were not patched - see messages above.")
        sys.exit(1)


if __name__ == "__main__":
    main()
