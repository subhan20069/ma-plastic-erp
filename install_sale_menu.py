"""
Sidebar: Sale dropdown with Sale Invoice, Counter Sale, Counter Sale Return,
Sale Return, Customer, Item Wise Sale, Brand Wise Sale, Customer Wise Sale,
Sale Report, Cash Report.

Is file ko project folder (jahan main.py hai) mein rakh kar chalayen:
    python install_sale_menu.py
"""
import os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
if not os.path.exists(os.path.join(HERE, "main.py")):
    print("GALAT FOLDER: yahan main.py nahi hai ->", HERE)
    sys.exit(1)

SALE_PAGES_PY = r'''"""
Sale sub-module pages (sidebar group "Sale").

Screens that are not built yet open a clean page in the same look as the rest of
the app (mint background, white card, green accent), so every sidebar entry works.
Replace a page later by registering the real view under the same key in
ui/main_window.py.
"""

import html

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

ACCENT = "#0F8A5F"
BG = "#EEF6F2"
BORDER = "#D9E9E2"
TEXT = "#10231C"
MUTED = "#4B6358"

# key -> (page title, short description)
SALE_PAGES = {
    "counter_sale": ("Counter Sale", "Quick over-the-counter sales and cash billing."),
    "counter_sale_return": ("Counter Sale Return", "Returns against counter sales."),
    "sale_return": ("Sale Return", "Customer returns against sale invoices."),
    "item_wise_sale": ("Item Wise Sale", "Sales report grouped by item."),
    "brand_wise_sale": ("Brand Wise Sale", "Sales report grouped by brand."),
    "customer_wise_sale": ("Customer Wise Sale", "Sales report grouped by customer."),
    "sale_report": ("Sale Report", "Detailed sales report by date range."),
    "cash_report": ("Cash Report", "Cash received from sales by date range."),
}


class SalePage(QWidget):
    """Simple titled page used for Sale sub-modules that are not built yet."""

    def __init__(self, title: str, description: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("salePageRoot")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(
            f"QWidget#salePageRoot {{ background-color: {BG}; }} "
            "QLabel { background: transparent; }"
        )

        root = QVBoxLayout(self)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(14)

        head = QHBoxLayout()
        t = QLabel(title)
        t.setStyleSheet(f"font-size: 18px; font-weight: 700; color: {ACCENT};")
        head.addWidget(t)
        head.addStretch()
        crumb = QLabel(f"Sale  &gt;  <span style='color:{ACCENT}'>{html.escape(title)}</span>")
        crumb.setTextFormat(Qt.TextFormat.RichText)
        crumb.setStyleSheet("font-size: 12px; color: #6B7280;")
        head.addWidget(crumb)
        root.addLayout(head)

        card = QFrame()
        card.setStyleSheet(
            f"QFrame {{ background: #FFFFFF; border: 1px solid {BORDER}; border-radius: 10px; }}"
        )
        cl = QVBoxLayout(card)
        cl.setContentsMargins(28, 40, 28, 40)
        cl.setSpacing(8)
        cl.setAlignment(Qt.AlignmentFlag.AlignCenter)

        name = QLabel(title)
        name.setAlignment(Qt.AlignmentFlag.AlignCenter)
        name.setStyleSheet(f"font-size: 20px; font-weight: 700; color: {TEXT}; border: none;")
        cl.addWidget(name)

        if description:
            desc = QLabel(description)
            desc.setAlignment(Qt.AlignmentFlag.AlignCenter)
            desc.setStyleSheet(f"font-size: 13px; color: {MUTED}; border: none;")
            cl.addWidget(desc)

        soon = QLabel("This screen is coming soon.")
        soon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        soon.setStyleSheet(f"font-size: 12px; color: {ACCENT}; font-weight: 600; border: none;")
        cl.addWidget(soon)

        root.addWidget(card)
        root.addStretch()

    def refresh_data(self):
        pass
'''


def read(rel):
    with open(os.path.join(HERE, *rel.split("/")), encoding="utf-8", newline="") as fh:
        return fh.read()


def write(rel, text):
    path = os.path.join(HERE, *rel.split("/"))
    if os.path.exists(path) and not os.path.exists(path + ".bak_salemenu"):
        shutil.copy2(path, path + ".bak_salemenu")
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def replace_once(text, old, new, label):
    nl = "\r\n" if "\r\n" in text else "\n"
    old = old.replace("\n", nl)
    new = new.replace("\n", nl)
    if new in text:
        print("  (already done)", label)
        return text
    if text.count(old) != 1:
        print("ERROR: nahi mila ->", label)
        sys.exit(1)
    return text.replace(old, new)


# ---------------------------------------------------------------- main_window
mw = read("ui/main_window.py")

mw = replace_once(mw,
"from ui.views.stock_adjustment_view import StockAdjustmentView\n",
"from ui.views.stock_adjustment_view import StockAdjustmentView\n"
"# SALE_MENU_PATCH\n"
"from ui.views.sale_pages import SALE_PAGES, SalePage\n",
"import")

mw = replace_once(mw,
"        self.stock_value_view = StockValueView()\n",
"        self.stock_value_view = StockValueView()\n"
"        # SALE_MENU_PATCH: Sale sub-modules\n"
"        try:\n"
"            from ui.views.customer_view import CustomerView\n"
"            self.customers_view = CustomerView()\n"
"        except Exception:\n"
"            import traceback\n"
"            traceback.print_exc()\n"
"            self.customers_view = SalePage(\"Customer\", \"Customer list and ledger.\")\n"
"        self.sale_page_views = {\n"
"            key: SalePage(title, desc) for key, (title, desc) in SALE_PAGES.items()\n"
"        }\n",
"views")

mw = replace_once(mw,
"            (\"stock_value\", self.stock_value_view),\n        ]\n",
"            (\"stock_value\", self.stock_value_view),\n"
"            (\"customers\", self.customers_view),\n"
"        ] + list(self.sale_page_views.items())\n",
"register")

mw = replace_once(mw,
"            (\"sales\", \"sales\", \"Sales\"),\n",
"            (\"group\", \"sales\", \"Sale\", [\n"
"                (\"sales\", \"Sale Invoice\"),\n"
"                (\"counter_sale\", \"Counter Sale\"),\n"
"                (\"counter_sale_return\", \"Counter Sale Return\"),\n"
"                (\"sale_return\", \"Sale Return\"),\n"
"                (\"customers\", \"Customer\"),\n"
"                (\"item_wise_sale\", \"Item Wise Sale\"),\n"
"                (\"brand_wise_sale\", \"Brand Wise Sale\"),\n"
"                (\"customer_wise_sale\", \"Customer Wise Sale\"),\n"
"                (\"sale_report\", \"Sale Report\"),\n"
"                (\"cash_report\", \"Cash Report\"),\n"
"            ]),\n",
"sidebar")

mw = replace_once(mw,
"            \"stock_value\": \"Inventory / Stock Value\",\n        }\n",
"            \"stock_value\": \"Inventory / Stock Value\",\n"
"            \"customers\": \"Sale / Customer\",\n"
"            \"counter_sale\": \"Sale / Counter Sale\",\n"
"            \"counter_sale_return\": \"Sale / Counter Sale Return\",\n"
"            \"sale_return\": \"Sale / Sale Return\",\n"
"            \"item_wise_sale\": \"Sale / Item Wise Sale\",\n"
"            \"brand_wise_sale\": \"Sale / Brand Wise Sale\",\n"
"            \"customer_wise_sale\": \"Sale / Customer Wise Sale\",\n"
"            \"sale_report\": \"Sale / Sale Report\",\n"
"            \"cash_report\": \"Sale / Cash Report\",\n"
"        }\n",
"titles")

# -------------------------------------------------------------------- session
ss = read("utils/session.py")
ss = replace_once(ss,
"class SessionManager:\n",
"# SALE_MENU_PATCH: Sale sub-pages follow the \"sales\" permission\n"
"for _role, _mods in list(ROLE_PERMISSIONS.items()):\n"
"    if \"sales\" in _mods:\n"
"        for _extra in (\"customers\", \"counter_sale\", \"counter_sale_return\", \"sale_return\",\n"
"                       \"item_wise_sale\", \"brand_wise_sale\", \"customer_wise_sale\",\n"
"                       \"sale_report\", \"cash_report\"):\n"
"            if _extra not in _mods:\n"
"                _mods.append(_extra)\n"
"\n"
"class SessionManager:\n",
"permissions")

write("ui/main_window.py", mw)
write("utils/session.py", ss)
write("ui/views/sale_pages.py", SALE_PAGES_PY)

removed = 0
for root, dirs, _ in os.walk(HERE):
    for d in list(dirs):
        if d == "__pycache__":
            shutil.rmtree(os.path.join(root, d), ignore_errors=True)
            removed += 1

print("OK  ui/main_window.py")
print("OK  utils/session.py")
print("OK  ui/views/sale_pages.py")
print("Cache saaf:", removed)
print("\nDONE. App band karke dobara chalayen.")
input("Enter dabayen...")
