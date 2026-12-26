"""
Item Wise Purchase screen (sidebar: Purchase > Item Wise Purchase).

Same layout as the reference web ERP:

  Filter Reports : Item | Start Date | End Date
  Buttons        : [Show] [Summary] [Reset] [Print]

  Show     -> "Purchase Invoice" table : VOUCHER NO | DATE | SUPPLIER | QTY | RATE | DISCOUNT | AMOUNT
              "Purchase Return"  table : same columns, each with a Total row
  Summary  -> "Item Wise Purchase Summary" :
              ITEM | PURCHASE QTY | RETURN QTY | NET QTY |
              PURCHASE AMOUNT | RETURN AMOUNT | NET AMOUNT

The screen opens with the current month already applied (like the web screen).
Reset puts the filter back to All Items / current month.
"""

from PySide6.QtCore import QDate, Qt
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QAbstractItemView, QDateEdit, QFrame, QHBoxLayout, QLabel, QMessageBox,
    QScrollArea, QVBoxLayout, QWidget,
)

from services.item_wise_purchase_service import ItemWisePurchaseService
from ui.views.report_common import MUTED, ReportPage

DETAIL_HEADERS = ["VOUCHER NO", "DATE", "SUPPLIER", "QTY", "RATE", "DISCOUNT", "AMOUNT"]
SUMMARY_HEADERS = ["ITEM", "PURCHASE QTY", "RETURN QTY", "NET QTY",
                   "PURCHASE AMOUNT", "RETURN AMOUNT", "NET AMOUNT"]

HEADER_H = 42
ROW_H = 42
TOTAL_BG = "#E6F6EF"


def money(v) -> str:
    return f"{v:,.2f}"


def _num(v) -> str:
    """Whole numbers without decimals (quantities)."""
    return f"{int(v):,}" if float(v) == int(v) else f"{v:,.2f}"


def _fmt_date(d) -> str:
    return d.strftime("%d-%m-%Y") if d else ""


def _month_range() -> tuple:
    t = QDate.currentDate()
    first = QDate(t.year(), t.month(), 1)
    return first, QDate(t.year(), t.month(), first.daysInMonth())


class ItemWisePurchaseView(ReportPage):
    def __init__(self, parent=None):
        super().__init__("Item Wise Purchase Report", "Item Wise Purchase Report",
                         parent, section="Dashboard")
        self.mode = "detail"            # "detail" (invoice + return tables) or "summary"
        self.invoice_rows = []
        self.return_rows = []
        self.summary_rows = []
        self._build()
        self.refresh_data()

    # ------------------------------------------------------------ layout
    def _build(self):
        # ---- filter card
        fcard = self.card()
        fl = QVBoxLayout(fcard)
        fl.setContentsMargins(20, 18, 20, 18)
        fl.setSpacing(14)
        t = QLabel("Filter Reports")
        t.setStyleSheet("font-size: 16px;")
        fl.addWidget(t)

        row = QHBoxLayout()
        row.setSpacing(26)
        self.cmb_item = self.searchable_combo("All Items", [])
        row.addLayout(self.field("Item", self.cmb_item, 250))
        first, last = _month_range()
        self.dt_start = self._date_edit(first)
        row.addLayout(self.field("Start Date", self.dt_start, 250))
        self.dt_end = self._date_edit(last)
        row.addLayout(self.field("End Date", self.dt_end, 250))
        row.addStretch()
        fl.addLayout(row)

        btns = QHBoxLayout()
        btns.setSpacing(8)
        btns.addWidget(self.button("Show", "show", self._show))
        btns.addWidget(self.button("Summary", "add", self._summary))
        btns.addWidget(self.button("Reset", "plain", self._reset))
        btns.addWidget(self.button("Print", "plain", self._print))
        btns.addStretch()
        fl.addLayout(btns)
        self.body.addWidget(fcard)

        # ---- results (scrollable, so both tables are reachable like the web page)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setStyleSheet(
            "QScrollArea { background: transparent; border: none; }"
            "QWidget#resultHost { background: transparent; }"
        )
        self.scroll.viewport().setAutoFillBackground(False)
        host = QWidget()
        host.setObjectName("resultHost")
        host.setAutoFillBackground(False)
        hl = QVBoxLayout(host)
        hl.setContentsMargins(0, 0, 0, 0)
        hl.setSpacing(14)

        # detail card: Purchase Invoice + Purchase Return
        self.card_detail = self.card()
        dl = QVBoxLayout(self.card_detail)
        dl.setContentsMargins(20, 18, 20, 18)
        dl.setSpacing(12)
        dl.addWidget(self._title("Purchase Invoice"))
        self.tbl_invoice = self._detail_table()
        dl.addWidget(self.tbl_invoice)
        dl.addSpacing(14)
        dl.addWidget(self._title("Purchase Return"))
        self.tbl_return = self._detail_table()
        dl.addWidget(self.tbl_return)
        hl.addWidget(self.card_detail)

        # summary card
        self.card_summary = self.card()
        sl = QVBoxLayout(self.card_summary)
        sl.setContentsMargins(20, 18, 20, 18)
        sl.setSpacing(12)
        sl.addWidget(self._title("Item Wise Purchase Summary"))
        self.tbl_summary = self.table(
            SUMMARY_HEADERS, stretch=(0,),
            widths={1: 150, 2: 140, 3: 120, 4: 180, 5: 170, 6: 160},
        )
        self._prepare(self.tbl_summary)
        sl.addWidget(self.tbl_summary)
        hl.addWidget(self.card_summary)
        self.card_summary.hide()

        self.lbl_count = QLabel("")
        self.lbl_count.setStyleSheet(f"font-size: 12px; color: {MUTED};")
        hl.addWidget(self.lbl_count)
        hl.addStretch()

        self.scroll.setWidget(host)
        self.body.addWidget(self.scroll, 1)

    @staticmethod
    def _title(text: str) -> QLabel:
        lbl = QLabel(text)
        lbl.setStyleSheet("font-size: 22px;")
        return lbl

    def _detail_table(self):
        tb = self.table(
            DETAIL_HEADERS, stretch=(2,),
            widths={0: 150, 1: 140, 3: 110, 4: 140, 5: 140, 6: 160},
        )
        self._prepare(tb)
        return tb

    @staticmethod
    def _prepare(tb):
        """Tables grow to their content; the page scrolls instead of each table."""
        tb.setMinimumHeight(0)
        tb.horizontalHeader().setFixedHeight(HEADER_H)
        tb.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        tb.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        tb.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)

    @staticmethod
    def _fit(tb, rows: int):
        tb.setFixedHeight(HEADER_H + rows * ROW_H + 4)

    @staticmethod
    def _date_edit(d: QDate) -> QDateEdit:
        e = QDateEdit(d)
        e.setCalendarPopup(True)
        e.setDisplayFormat("MM/dd/yyyy")
        e.setMinimumDate(QDate(2000, 1, 1))
        return e

    # -------------------------------------------------------------- data
    def refresh_data(self):
        try:
            items = ItemWisePurchaseService.items()
        except Exception as exc:
            QMessageBox.critical(self, "Item Wise Purchase", f"Unable to load items.\n\n{exc}")
            return
        self.fill_searchable(self.cmb_item, "All Items", [(name, pid) for pid, name in items])
        if self.mode == "summary":
            self._load_summary()
        else:
            self._load_detail()

    def _filter_args(self):
        return (self.picked_data(self.cmb_item),
                self.dt_start.date().toPython(),
                self.dt_end.date().toPython())

    def _load_detail(self):
        pid, start, end = self._filter_args()
        try:
            self.invoice_rows = ItemWisePurchaseService.invoices(pid, start, end)
            self.return_rows = ItemWisePurchaseService.returns(pid, start, end)
        except Exception as exc:
            QMessageBox.critical(self, "Item Wise Purchase", f"Unable to load the report.\n\n{exc}")
            return
        self.mode = "detail"
        self.card_summary.hide()
        self.card_detail.show()
        self._fill_detail(self.tbl_invoice, self.invoice_rows)
        self._fill_detail(self.tbl_return, self.return_rows)
        a, b = len(self.invoice_rows), len(self.return_rows)
        self.lbl_count.setText(
            f"Showing {a} purchase line{'s' if a != 1 else ''} and "
            f"{b} return line{'s' if b != 1 else ''}")

    def _fill_detail(self, tb, rows):
        tb.clearSpans()
        tb.setRowCount(0)
        for r in rows:
            i = tb.rowCount()
            tb.insertRow(i)
            vals = [r["voucher"], _fmt_date(r["date"]), r["supplier"], _num(r["qty"]),
                    money(r["rate"]), money(r["discount"]), money(r["amount"])]
            for c, text in enumerate(vals):
                tb.setItem(i, c, self.cell(text))

        # Total row (same as the web screen: "Total ... qty  [rate]  discount  amount")
        i = tb.rowCount()
        tb.insertRow(i)
        tb.setSpan(i, 0, 1, 3)
        qty = sum(r["qty"] for r in rows)
        disc = sum(r["discount"] for r in rows)
        amt = sum(r["amount"] for r in rows)
        for c, text in ((0, "Total"), (3, _num(qty)), (4, ""),
                        (5, money(disc)), (6, money(amt))):
            it = self.cell(text, bold=True)
            tb.setItem(i, c, it)
        for c in range(tb.columnCount()):
            it = tb.item(i, c)
            if it is None:
                it = self.cell("")
                tb.setItem(i, c, it)
            it.setBackground(QColor(TOTAL_BG))
            it.setFlags(Qt.ItemFlag.ItemIsEnabled)
        self._fit(tb, tb.rowCount())

    def _load_summary(self):
        pid, start, end = self._filter_args()
        try:
            self.summary_rows = ItemWisePurchaseService.summary(pid, start, end)
        except Exception as exc:
            QMessageBox.critical(self, "Item Wise Purchase", f"Unable to load the summary.\n\n{exc}")
            return
        self.mode = "summary"
        self.card_detail.hide()
        self.card_summary.show()
        tb = self.tbl_summary
        tb.setRowCount(0)
        for r in self.summary_rows:
            i = tb.rowCount()
            tb.insertRow(i)
            tb.setItem(i, 0, self.cell(r["item"]))
            vals = [_num(r["purchase_qty"]), _num(r["return_qty"]), _num(r["net_qty"]),
                    _num(r["purchase_amount"]), _num(r["return_amount"]), _num(r["net_amount"])]
            for c, text in enumerate(vals, start=1):
                it = self.cell(text)
                it.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                tb.setItem(i, c, it)
        self._fit(tb, tb.rowCount())
        n = len(self.summary_rows)
        self.lbl_count.setText(f"Showing {n} item{'s' if n != 1 else ''}")

    # ----------------------------------------------------------- actions
    def _check_dates(self) -> bool:
        if self.dt_start.date() > self.dt_end.date():
            QMessageBox.warning(self, "Item Wise Purchase", "Start Date cannot be after End Date.")
            return False
        return True

    def _show(self):
        if self._check_dates():
            self._load_detail()

    def _summary(self):
        if self._check_dates():
            self._load_summary()

    def _reset(self):
        self.cmb_item.setCurrentIndex(0)
        self.cmb_item.setEditText("")
        first, last = _month_range()
        self.dt_start.setDate(first)
        self.dt_end.setDate(last)
        self._load_detail()

    def _note(self) -> str:
        if self.cmb_item.currentIndex() > 0 and self.cmb_item.currentText().strip():
            item = f"Item: {self.cmb_item.currentText().strip()}"
        else:
            item = "All Items"
        return (f"{item}  |  From {self.dt_start.date().toString('dd-MM-yyyy')} "
                f"to {self.dt_end.date().toString('dd-MM-yyyy')}")

    def _print(self):
        if self.mode == "summary":
            if not self.summary_rows:
                QMessageBox.information(self, "Print", "There is nothing to print.")
                return
        elif not (self.invoice_rows or self.return_rows):
            QMessageBox.information(self, "Print", "There is nothing to print.")
            return
        try:
            from ui.print_report import preview_report
            if self.mode == "summary":
                src = self.summary_rows
                rows = [[r["item"], _num(r["purchase_qty"]), _num(r["return_qty"]),
                         _num(r["net_qty"]), money(r["purchase_amount"]),
                         money(r["return_amount"]), money(r["net_amount"])] for r in src]
                tot = lambda k: sum(r[k] for r in src)   # noqa: E731
                preview_report(
                    self,
                    title="Item Wise Purchase Summary",
                    kicker="Purchase Report",
                    headers=["Item", "Purchase Qty", "Return Qty", "Net Qty",
                             "Purchase Amount", "Return Amount", "Net Amount"],
                    rows=rows,
                    stats=[("Items", f"{len(rows):,}"),
                           ("Net Qty", _num(tot("net_qty"))),
                           ("Net Amount", f"PKR {tot('net_amount'):,.0f}")],
                    right_cols=[1, 2, 3, 4, 5, 6],
                    total_row=["TOTAL", _num(tot("purchase_qty")), _num(tot("return_qty")),
                               _num(tot("net_qty")), money(tot("purchase_amount")),
                               money(tot("return_amount")), money(tot("net_amount"))],
                    note=self._note(),
                )
            else:
                rows = []
                for kind, src in (("Purchase", self.invoice_rows), ("Return", self.return_rows)):
                    for r in src:
                        rows.append([kind, r["voucher"], _fmt_date(r["date"]), r["supplier"],
                                     r["item"], _num(r["qty"]), money(r["rate"]),
                                     money(r["discount"]), money(r["amount"])])
                p_qty = sum(r["qty"] for r in self.invoice_rows)
                r_qty = sum(r["qty"] for r in self.return_rows)
                p_amt = sum(r["amount"] for r in self.invoice_rows)
                r_amt = sum(r["amount"] for r in self.return_rows)
                disc = (sum(r["discount"] for r in self.invoice_rows)
                        - sum(r["discount"] for r in self.return_rows))
                preview_report(
                    self,
                    title="Item Wise Purchase",
                    kicker="Purchase Report",
                    headers=["Type", "Voucher No", "Date", "Supplier", "Item", "Qty",
                             "Rate", "Discount", "Amount"],
                    rows=rows,
                    stats=[("Purchase", f"PKR {p_amt:,.0f}"),
                           ("Return", f"PKR {r_amt:,.0f}"),
                           ("Net Amount", f"PKR {p_amt - r_amt:,.0f}")],
                    right_cols=[5, 6, 7, 8],
                    center_cols=[2],
                    tag_cols=[1],
                    total_row=["", "", "", "", "NET TOTAL", _num(p_qty - r_qty), "",
                               money(disc), money(p_amt - r_amt)],
                    note=self._note(),
                )
        except Exception:
            import traceback
            err = traceback.format_exc()
            traceback.print_exc()
            QMessageBox.critical(self, "Print Error", err)
