"""
Sale menu + Sale Invoice screen installer.

Project folder (jahan main.py hai) mein rakh kar chalayen:
    python install_sale_invoice.py

Ye ek hi baar mein sab kuch kar deta hai (pehle wala install_sale_menu.py chala
chuke hon ya na chalaya ho, dono surat mein theek chalta hai).
"""
import os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
if not os.path.exists(os.path.join(HERE, "main.py")):
    print("GALAT FOLDER: yahan main.py nahi hai ->", HERE)
    print("Ye file project folder (jahan main.py aur run.bat hain) mein rakh kar chalayen.")
    input("Enter dabayen...")
    sys.exit(1)

NEW_FILES = {
    "ui/views/sale_pages.py": r'''"""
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
''',
    "ui/views/sale_invoice_view.py": r'''"""
Sale Invoice screen (sidebar: Sale > Sale Invoice).

Same layout as the reference screen:
  Filter card  : Voucher No | Customer | Items | Date
  Buttons      : Show | Create New Invoice | Clear | Print
  Table        : VOUCHER | DATE | DUE DATE | CUSTOMER | TOTAL | GRAND DISCOUNT |
                 GRAND TOTAL | ACTION (edit, delete, print, download)

Everything is done by the existing sales services, so the ledger posting and
stock rules are unchanged. "Create New Invoice" saves the order and then runs
Verify -> Approve -> Confirm for you as far as your role allows.
"""

from datetime import date

from PySide6.QtCore import QDate, QPointF, QSize, Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap, QPolygonF
from PySide6.QtWidgets import (
    QDateEdit, QHBoxLayout, QLabel, QMessageBox, QToolButton, QVBoxLayout,
    QWidget,
)

from services.sales_edit_service import SalesEditService
from services.sale_invoice_service import SaleInvoiceService
from services.sales_service import SalesService
from ui.dialogs.sales_forms import InvoiceEditDialog
from ui.dialogs.sales_order_dialog import SalesOrderDialog
from ui.dialogs.sales_slip_dialog import DOC_INVOICE, SalesSlipDialog
from ui.views.report_common import MUTED, ReportPage

HEADERS = [
    "VOUCHER", "DATE", "DUE DATE", "CUSTOMER", "TOTAL",
    "GRAND DISCOUNT", "GRAND TOTAL", "ACTION",
]
NUMERIC = {4, 5, 6}
COL_ACTION = 7


def money(v) -> str:
    return f"{v:,.2f}"


# ----------------------------------------------------------------------
# small drawn icons (no icon files needed)
# ----------------------------------------------------------------------
def _icon(kind: str, color: str) -> QIcon:
    s = 36
    pm = QPixmap(s, s)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    col = QColor(color)
    pen = QPen(col, 3)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    p.setPen(pen)
    if kind == "edit":
        pen.setWidth(7)
        p.setPen(pen)
        p.drawLine(QPointF(14, 22), QPointF(26, 10))
        p.setBrush(col)
        pen.setWidth(2)
        p.setPen(pen)
        p.drawPolygon(QPolygonF([QPointF(6, 30), QPointF(10, 20), QPointF(16, 26)]))
    elif kind == "delete":
        pen.setWidth(5)
        p.setPen(pen)
        p.drawLine(QPointF(9, 9), QPointF(27, 27))
        p.drawLine(QPointF(27, 9), QPointF(9, 27))
    elif kind == "print":
        pen.setWidth(3)
        p.setPen(pen)
        p.drawRoundedRect(5, 13, 26, 13, 3, 3)
        p.drawRect(10, 5, 16, 8)
        p.drawRect(10, 22, 16, 9)
    elif kind == "download":
        pen.setWidth(4)
        p.setPen(pen)
        p.drawLine(QPointF(18, 5), QPointF(18, 22))
        p.drawLine(QPointF(10, 15), QPointF(18, 23))
        p.drawLine(QPointF(26, 15), QPointF(18, 23))
        p.drawLine(QPointF(7, 31), QPointF(29, 31))
    p.end()
    return QIcon(pm)


class SaleInvoiceView(ReportPage):
    def __init__(self, parent=None):
        super().__init__("Sale Invoices", "Sale Invoices", parent, section="Sale")
        self.rows = []
        self._build()
        self.refresh_data()

    # ------------------------------------------------------------ layout
    def _build(self):
        fcard = self.card()
        fl = QVBoxLayout(fcard)
        fl.setContentsMargins(20, 18, 20, 18)
        fl.setSpacing(14)
        t = QLabel("Filter Sales Invoices")
        t.setStyleSheet("font-size: 16px;")
        fl.addWidget(t)

        row = QHBoxLayout()
        row.setSpacing(26)
        self.cmb_voucher = self.searchable_combo("Select Invoice", [])
        row.addLayout(self.field("Voucher No", self.cmb_voucher, 250))
        self.cmb_customer = self.searchable_combo("Select Customer", [])
        row.addLayout(self.field("Customer", self.cmb_customer, 250))
        self.cmb_item = self.searchable_combo("Select Item", [])
        row.addLayout(self.field("Items", self.cmb_item, 250))
        self.dt_date = QDateEdit()
        self.dt_date.setCalendarPopup(True)
        self.dt_date.setDisplayFormat("dd-MM-yyyy")
        self.dt_date.setMinimumDate(QDate(2000, 1, 1))
        self.dt_date.setSpecialValueText("dd-mm-yyyy")
        self.dt_date.setDate(self.dt_date.minimumDate())      # empty = no date filter
        row.addLayout(self.field("Date", self.dt_date, 170))
        row.addStretch()
        fl.addLayout(row)

        btns = QHBoxLayout()
        btns.setSpacing(8)
        btns.addWidget(self.button("Show", "show", self.reload))
        btns.addWidget(self.button("Create New Invoice", "add", self._create))
        btns.addWidget(self.button("Clear", "plain", self._clear))
        btns.addWidget(self.button("Print", "plain", self._print))
        btns.addStretch()
        fl.addLayout(btns)
        self.body.addWidget(fcard)

        tcard = self.card()
        tl = QVBoxLayout(tcard)
        tl.setContentsMargins(20, 18, 20, 12)
        tl.setSpacing(8)
        self.tbl = self.table(
            HEADERS, stretch=(3,),
            widths={0: 130, 1: 110, 2: 100, 4: 110, 5: 140, 6: 130, 7: 150},
        )
        tl.addWidget(self.tbl, 1)
        self.lbl_count = QLabel("")
        self.lbl_count.setStyleSheet(f"font-size: 12px; color: {MUTED};")
        tl.addWidget(self.lbl_count)
        self.body.addWidget(tcard, 1)

    # -------------------------------------------------------------- data
    def _date_filter(self):
        if self.dt_date.date() == self.dt_date.minimumDate():
            return None
        return self.dt_date.date().toPython()

    def _load_filters(self):
        opts = SaleInvoiceService.filter_options()
        self.fill_searchable(self.cmb_voucher, "Select Invoice",
                             [(num, iid) for iid, num in opts["vouchers"]])
        self.fill_searchable(self.cmb_customer, "Select Customer",
                             [(name, cid) for cid, name in opts["customers"]])
        self.fill_searchable(self.cmb_item, "Select Item",
                             [(f"{name}  ({code})", pid) for pid, name, code in opts["items"]])

    def refresh_data(self):
        try:
            self._load_filters()
        except Exception as exc:
            QMessageBox.critical(self, "Sale Invoice", f"Unable to load filters.\n\n{exc}")
            return
        self.reload()

    def reload(self):
        try:
            self.rows = SaleInvoiceService.list_invoices(
                invoice_id=self.picked_data(self.cmb_voucher),
                customer_id=self.picked_data(self.cmb_customer),
                product_id=self.picked_data(self.cmb_item),
                on_date=self._date_filter(),
            )
        except Exception as exc:
            QMessageBox.critical(self, "Sale Invoice", f"Unable to load invoices.\n\n{exc}")
            return
        self._fill()

    @staticmethod
    def _fmt_date(d) -> str:
        return d.strftime("%d-%m-%Y") if d else ""

    def _fill(self):
        tb = self.tbl
        tb.setRowCount(0)
        for r in self.rows:
            i = tb.rowCount()
            tb.insertRow(i)
            vals = [
                r["number"], self._fmt_date(r["date"]), "N/A", r["customer"],
                money(r["total"]), money(r["discount"]), money(r["grand_total"]),
            ]
            for c, text in enumerate(vals):
                tb.setItem(i, c, self.cell(text, right=c in NUMERIC, bold=c == 6))
            tb.setCellWidget(i, COL_ACTION, self._actions_cell(r))
        n = len(self.rows)
        self.lbl_count.setText(f"Showing {n} invoice{'s' if n != 1 else ''}")

    def _actions_cell(self, r) -> QWidget:
        w = QWidget()
        w.setStyleSheet("background: transparent;")
        lay = QHBoxLayout(w)
        lay.setContentsMargins(10, 0, 10, 0)
        lay.setSpacing(8)
        for kind, color, tip, slot in (
            ("edit", "#10231C", "Edit invoice", self._edit),
            ("delete", "#DC4C2C", "Delete invoice", self._delete),
            ("print", "#3F9A1E", "Print invoice", self._print_one),
            ("download", "#1D7BC4", "Download PDF", self._download),
        ):
            b = QToolButton()
            b.setIcon(_icon(kind, color))
            b.setIconSize(QSize(18, 18))
            b.setToolTip(tip)
            b.setAutoRaise(True)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _=False, s=slot, d=r: s(d))
            lay.addWidget(b)
        lay.addStretch()
        return w

    # ----------------------------------------------------------- actions
    def _clear(self):
        for box in (self.cmb_voucher, self.cmb_customer, self.cmb_item):
            box.setCurrentIndex(0)
            box.setEditText("")
        self.dt_date.setDate(self.dt_date.minimumDate())
        self.refresh_data()

    def _edit(self, r):
        if not SalesEditService.can("edit"):
            QMessageBox.warning(self, "Edit Invoice", "Your role cannot edit invoices.")
            return
        try:
            if InvoiceEditDialog(r["id"], self).exec():
                self.reload()
        except Exception as exc:
            QMessageBox.warning(self, "Edit Invoice", str(exc))

    def _delete(self, r):
        if not SalesEditService.can("delete"):
            QMessageBox.warning(self, "Delete Invoice", "Your role cannot delete invoices.")
            return
        ask = QMessageBox.question(
            self, "Delete invoice",
            f"Delete Sales Invoice {r['number']}?\n\nIts ledger entry is reversed and the order "
            "goes back to 'Approved'. Not possible if payments were received.",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if ask != QMessageBox.StandardButton.Yes:
            return
        try:
            SalesEditService.delete_invoice(r["id"])
        except (ValueError, PermissionError) as exc:
            QMessageBox.warning(self, "Delete Invoice", str(exc))
            return
        except Exception as exc:
            QMessageBox.critical(self, "Delete Invoice", str(exc))
            return
        self.refresh_data()

    def _print_one(self, r):
        try:
            SalesSlipDialog(r["order_id"], start_with=DOC_INVOICE, parent=self).exec()
        except Exception as exc:
            QMessageBox.warning(self, "Print Invoice", str(exc))

    def _download(self, r):
        try:
            dlg = SalesSlipDialog(r["order_id"], start_with=DOC_INVOICE, parent=self)
            dlg._save_pdf()
        except Exception as exc:
            QMessageBox.warning(self, "Download PDF", str(exc))

    def _create(self):
        """New order -> verify -> approve -> confirm (as far as the role allows)."""
        if not SalesService.can("create"):
            QMessageBox.warning(self, "Create Invoice", "Your role cannot create sales.")
            return
        dlg = SalesOrderDialog(self)
        if not dlg.exec() or not dlg.created_order_id:
            return
        oid = dlg.created_order_id

        stage, stopped = "Draft", ""
        try:
            for action, label, run in (
                ("verify", "Verified", SalesService.verify_order),
                ("approve", "Approved", SalesService.approve_order),
            ):
                if not SalesService.can(action):
                    stopped = ("Owner approval is needed next." if action == "approve"
                               else "Verification is needed next.")
                    break
                run(oid)
                stage = label
            res = None
            if not stopped:
                if SalesService.can("confirm"):
                    res = SalesService.confirm_order(oid)
                else:
                    stopped = "Confirming the sale is needed next."
        except Exception as exc:
            self.refresh_data()
            QMessageBox.warning(
                self, "Create Invoice",
                f"The order was saved (status: {stage}) but the invoice was not created.\n\n{exc}\n\n"
                "You can continue from the Sale Order screen.")
            return

        self.refresh_data()
        if res:
            ask = QMessageBox.question(
                self, "Invoice created",
                f"Sales Invoice {res['invoice_number']} was created.\n\nOpen the invoice slip now?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if ask == QMessageBox.StandardButton.Yes:
                SalesSlipDialog(oid, start_with=DOC_INVOICE, parent=self).exec()
        else:
            QMessageBox.information(
                self, "Order saved",
                f"The order was saved (status: {stage}).\n{stopped}\n\n"
                "Continue it from the Sale Order screen.")

    def _print(self):
        if not self.rows:
            QMessageBox.information(self, "Print", "There are no invoices to print.")
            return
        try:
            from ui.print_report import preview_report
            rows = [[r["number"], self._fmt_date(r["date"]), r["customer"],
                     money(r["total"]), money(r["discount"]), money(r["grand_total"])]
                    for r in self.rows]
            total = sum(r["total"] for r in self.rows)
            disc = sum(r["discount"] for r in self.rows)
            grand = sum(r["grand_total"] for r in self.rows)
            note_parts = []
            if self.cmb_voucher.currentIndex() > 0 and self.cmb_voucher.currentText().strip():
                note_parts.append(f"Voucher: {self.cmb_voucher.currentText().strip()}")
            if self.cmb_customer.currentIndex() > 0 and self.cmb_customer.currentText().strip():
                note_parts.append(f"Customer: {self.cmb_customer.currentText().strip()}")
            if self.cmb_item.currentIndex() > 0 and self.cmb_item.currentText().strip():
                note_parts.append(f"Item: {self.cmb_item.currentText().strip()}")
            d = self._date_filter()
            if d:
                note_parts.append(f"Date: {d.strftime('%d-%m-%Y')}")
            preview_report(
                self,
                title="Sale Invoices",
                kicker="Sales Report",
                headers=["Voucher", "Date", "Customer", "Total", "Grand Discount", "Grand Total"],
                rows=rows,
                stats=[
                    ("Invoices", f"{len(rows):,}"),
                    ("Total", f"PKR {total:,.0f}"),
                    ("Discount", f"PKR {disc:,.0f}"),
                    ("Grand Total", f"PKR {grand:,.0f}"),
                ],
                right_cols=[3, 4, 5],
                center_cols=[1],
                tag_cols=[0],
                total_row=["", "", "TOTAL", money(total), money(disc), money(grand)],
                note="  |  ".join(note_parts) if note_parts else "All invoices",
            )
        except Exception:
            import traceback
            err = traceback.format_exc()
            traceback.print_exc()
            QMessageBox.critical(self, "Print Error", err)
''',
    "services/sale_invoice_service.py": r'''"""
Read-only queries for the Sale Invoice list screen.

Creating / editing / deleting invoices still goes through SalesService and
SalesEditService (same ledger posting as before) - nothing is duplicated here.
"""

from datetime import date
from typing import Any, Dict, List, Optional

from database.connection import session_scope

# Importing sales_service registers every model the sales relationships need.
from services import sales_service as _sales_service  # noqa: F401
from models.sales_invoice import SalesInvoice, SalesInvoiceItem
from models.sales_order import SalesOrder


def _f(value) -> float:
    return float(value or 0)


class SaleInvoiceService:
    @staticmethod
    def filter_options() -> Dict[str, List[tuple]]:
        """Values for the three drop-downs (only things that really have invoices)."""
        with session_scope() as s:
            vouchers = [
                (r[0], r[1]) for r in
                s.query(SalesInvoice.id, SalesInvoice.invoice_number)
                .order_by(SalesInvoice.id.desc()).all()
            ]
            customers = [
                (r[0], r[1]) for r in
                s.query(SalesInvoice.customer_id, SalesInvoice.customer_name)
                .distinct().order_by(SalesInvoice.customer_name.asc()).all()
            ]
            items = [
                (r[0], r[1], r[2]) for r in
                s.query(SalesInvoiceItem.product_id, SalesInvoiceItem.product_name,
                        SalesInvoiceItem.product_code)
                .distinct().order_by(SalesInvoiceItem.product_name.asc()).all()
            ]
        return {"vouchers": vouchers, "customers": customers, "items": items}

    @staticmethod
    def list_invoices(
        invoice_id: Optional[int] = None,
        customer_id: Optional[int] = None,
        product_id: Optional[int] = None,
        on_date: Optional[date] = None,
    ) -> List[Dict[str, Any]]:
        with session_scope() as s:
            q = (
                s.query(SalesInvoice, SalesOrder.status)
                .join(SalesOrder, SalesOrder.id == SalesInvoice.sales_order_id)
            )
            if invoice_id:
                q = q.filter(SalesInvoice.id == invoice_id)
            if customer_id:
                q = q.filter(SalesInvoice.customer_id == customer_id)
            if product_id:
                q = q.filter(SalesInvoice.items.any(SalesInvoiceItem.product_id == product_id))
            if on_date:
                q = q.filter(SalesInvoice.invoice_date == on_date)
            q = q.order_by(SalesInvoice.invoice_date.desc(), SalesInvoice.id.desc())

            return [
                {
                    "id": inv.id,
                    "order_id": inv.sales_order_id,
                    "number": inv.invoice_number,
                    "date": inv.invoice_date,
                    "customer": inv.customer_name,
                    "total": _f(inv.subtotal),
                    "discount": _f(inv.discount_amount),
                    "grand_total": _f(inv.total_amount),
                    "payment_status": inv.payment_status or "",
                    "order_status": status or "",
                }
                for inv, status in q.all()
            ]
''',
}

CRLF = {}


def path_of(rel):
    return os.path.join(HERE, *rel.split("/"))


def read(rel):
    with open(path_of(rel), encoding="utf-8", newline="") as fh:
        raw = fh.read()
    CRLF[rel] = "\r\n" in raw
    return raw.replace("\r\n", "\n")


def write(rel, text):
    p = path_of(rel)
    if os.path.exists(p) and not os.path.exists(p + ".bak_saleinv"):
        shutil.copy2(p, p + ".bak_saleinv")
    if CRLF.get(rel):
        text = text.replace("\n", "\r\n")
    with open(p, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def fail(label):
    print("ERROR: apni file mein ye jagah nahi mili ->", label)
    print("Kuch bhi nahi bigra (is file ka koi change save nahi hua). Mujhe ye message bhej dein.")
    input("Enter dabayen...")
    sys.exit(1)


def step(text, done_marker, anchor, new, label, where="replace"):
    """Apply one edit unless it is already there."""
    if done_marker in text:
        print("  (pehle se hai)", label)
        return text
    if text.count(anchor) != 1:
        fail(label)
    print("  +", label)
    if where == "before":
        return text.replace(anchor, new + anchor)
    if where == "after":
        return text.replace(anchor, anchor + new)
    return text.replace(anchor, new)


# =============================================================== main_window
print("ui/main_window.py")
mw = read("ui/main_window.py")
ANCHOR_IMPORT = "from ui.views.stock_adjustment_view import StockAdjustmentView\n"
mw = step(mw, "from ui.views.sale_pages import",
          ANCHOR_IMPORT,
          "# SALE_MENU_PATCH\nfrom ui.views.sale_pages import SALE_PAGES, SalePage\n",
          "import sale_pages", "after")
mw = step(mw, "from ui.views.sale_invoice_view import",
          ANCHOR_IMPORT,
          "# SALE_INVOICE_PATCH\nfrom ui.views.sale_invoice_view import SaleInvoiceView\n",
          "import SaleInvoiceView", "after")

ANCHOR_INST = "        self.stock_value_view = StockValueView()\n"
mw = step(mw, "SALE_MENU_PATCH: Sale sub-modules", ANCHOR_INST,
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
          "create Sale pages", "after")
mw = step(mw, "self.sale_invoice_view = SaleInvoiceView()", ANCHOR_INST,
          "        self.sale_invoice_view = SaleInvoiceView()  # SALE_INVOICE_PATCH\n",
          "create SaleInvoiceView", "after")

if '("customers", self.customers_view),' not in mw:
    mw = step(mw, "NEVER", "            (\"stock_value\", self.stock_value_view),\n        ]\n",
              "            (\"stock_value\", self.stock_value_view),\n"
              "            (\"customers\", self.customers_view),\n"
              "        ] + list(self.sale_page_views.items())\n",
              "register Sale pages")
mw = step(mw, '("sale_invoice", self.sale_invoice_view)',
          "            (\"customers\", self.customers_view),\n",
          "            (\"sale_invoice\", self.sale_invoice_view),\n",
          "register sale_invoice", "before")

FULL_GROUP = (
    "            (\"group\", \"sales\", \"Sale\", [\n"
    "                (\"sale_invoice\", \"Sale Invoice\"),\n"
    "                (\"sales\", \"Sale Order\"),\n"
    "                (\"counter_sale\", \"Counter Sale\"),\n"
    "                (\"counter_sale_return\", \"Counter Sale Return\"),\n"
    "                (\"sale_return\", \"Sale Return\"),\n"
    "                (\"customers\", \"Customer\"),\n"
    "                (\"item_wise_sale\", \"Item Wise Sale\"),\n"
    "                (\"brand_wise_sale\", \"Brand Wise Sale\"),\n"
    "                (\"customer_wise_sale\", \"Customer Wise Sale\"),\n"
    "                (\"sale_report\", \"Sale Report\"),\n"
    "                (\"cash_report\", \"Cash Report\"),\n"
    "            ]),\n"
)
if '("sale_invoice", "Sale Invoice")' in mw:
    print("  (pehle se hai) sidebar")
elif '("sales", "Sale Invoice"),\n' in mw:
    mw = step(mw, "NEVER", "                (\"sales\", \"Sale Invoice\"),\n",
              "                (\"sale_invoice\", \"Sale Invoice\"),\n"
              "                (\"sales\", \"Sale Order\"),\n", "sidebar items")
else:
    mw = step(mw, "NEVER", "            (\"sales\", \"sales\", \"Sales\"),\n", FULL_GROUP, "sidebar Sale dropdown")

mw = step(mw, '"sale_invoice": "Sale / Sale Invoice"',
          "            \"stock_value\": \"Inventory / Stock Value\",\n",
          "            \"sale_invoice\": \"Sale / Sale Invoice\",\n"
          "            \"customers\": \"Sale / Customer\",\n"
          "            \"counter_sale\": \"Sale / Counter Sale\",\n"
          "            \"counter_sale_return\": \"Sale / Counter Sale Return\",\n"
          "            \"sale_return\": \"Sale / Sale Return\",\n"
          "            \"item_wise_sale\": \"Sale / Item Wise Sale\",\n"
          "            \"brand_wise_sale\": \"Sale / Brand Wise Sale\",\n"
          "            \"customer_wise_sale\": \"Sale / Customer Wise Sale\",\n"
          "            \"sale_report\": \"Sale / Sale Report\",\n"
          "            \"cash_report\": \"Sale / Cash Report\",\n"
          if '"customers": "Sale / Customer"' not in mw else
          "            \"sale_invoice\": \"Sale / Sale Invoice\",\n",
          "breadcrumb titles", "after")

# ================================================================== session
print("utils/session.py")
ss = read("utils/session.py")
if "SALE_MENU_PATCH" not in ss:
    ss = step(ss, "NEVER", "class SessionManager:\n",
              "# SALE_MENU_PATCH: Sale sub-pages follow the \"sales\" permission\n"
              "for _role, _mods in list(ROLE_PERMISSIONS.items()):\n"
              "    if \"sales\" in _mods:\n"
              "        for _extra in (\"sale_invoice\", \"customers\", \"counter_sale\", \"counter_sale_return\",\n"
              "                       \"sale_return\", \"item_wise_sale\", \"brand_wise_sale\",\n"
              "                       \"customer_wise_sale\", \"sale_report\", \"cash_report\"):\n"
              "            if _extra not in _mods:\n"
              "                _mods.append(_extra)\n\n"
              "class SessionManager:\n", "Sale permissions", "replace")
elif '"sale_invoice"' not in ss:
    ss = step(ss, "NEVER", 'for _extra in ("customers", "counter_sale"',
              'for _extra in ("sale_invoice", "customers", "counter_sale"', "sale_invoice permission")
else:
    print("  (pehle se hai) permissions")

# ============================================================ report_common
print("ui/views/report_common.py")
rc = read("ui/views/report_common.py")
rc = step(rc, 'section: str = "Inventory"',
          "    def __init__(self, title: str, crumb: str, parent=None):",
          "    def __init__(self, title: str, crumb: str, parent=None, section: str = \"Inventory\"):",
          "section option")
rc = step(rc, "{html.escape(section)}",
          "f\"Inventory  &gt;  <span style='color:{ACCENT}'>{html.escape(crumb)}</span>\"",
          "f\"{html.escape(section)}  &gt;  <span style='color:{ACCENT}'>{html.escape(crumb)}</span>\"",
          "breadcrumb section")

# nothing is written until every edit above succeeded
write("ui/main_window.py", mw)
write("utils/session.py", ss)
write("ui/views/report_common.py", rc)
for rel, body in NEW_FILES.items():
    CRLF[rel] = False
    write(rel, body)
    print("OK ", rel, os.path.getsize(path_of(rel)), "bytes")

removed = 0
for root, dirs, _ in os.walk(HERE):
    for d in list(dirs):
        if d == "__pycache__":
            shutil.rmtree(os.path.join(root, d), ignore_errors=True)
            removed += 1
print("Cache saaf:", removed)

# final check (reads the files back)
ok = ("SaleInvoiceView" in read("ui/main_window.py")
      and "sale_invoice" in read("utils/session.py")
      and os.path.exists(path_of("ui/views/sale_invoice_view.py")))
print("\nVERIFIED: haan, sab theek lag gaya." if ok else "\nWARNING: kuch theek nahi laga, output mujhe bhej dein.")
print("Ab app band karke dobara chalayen (python main.py ya run.bat).")
input("Enter dabayen...")
