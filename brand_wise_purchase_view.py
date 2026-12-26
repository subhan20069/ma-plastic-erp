"""
Brands Wise Purchase screen (sidebar: Purchase > Brand Wise Purchase).

Same layout as the reference web ERP:

  Filter Return Invoices : Brands | Start Date | End Date      [Show] [Clear] [Print]
  "Purchase Invoice Details" table :
        VOUCHER NO | DATE | ITEM | QTY | RATE | DISCOUNT | AMOUNT

The screen opens (and Clear returns) with every purchase line listed. Show lists the
purchases of the selected brand (or all brands) inside the chosen date range.
"""

from PySide6.QtCore import QDate
from PySide6.QtWidgets import QDateEdit, QHBoxLayout, QLabel, QMessageBox, QVBoxLayout

from services.brand_wise_purchase_service import BrandWisePurchaseService
from ui.views.report_common import MUTED, ReportPage

HEADERS = ["VOUCHER NO", "DATE", "ITEM", "QTY", "RATE", "DISCOUNT", "AMOUNT"]


def money(v) -> str:
    return f"{v:,.2f}"


def _num(v) -> str:
    return f"{int(v):,}" if float(v) == int(v) else f"{v:,.2f}"


def _fmt_date(d) -> str:
    return d.strftime("%d-%m-%Y") if d else ""


class BrandWisePurchaseView(ReportPage):
    def __init__(self, parent=None):
        super().__init__("Brands Wise Purchase", "Brands Wise Purchase", parent,
                         section="Dashboard")
        self.rows = []
        self._filtered = False          # False = list everything (opening / Clear state)
        self._build()
        self.refresh_data()

    # ------------------------------------------------------------ layout
    def _build(self):
        fcard = self.card()
        fl = QVBoxLayout(fcard)
        fl.setContentsMargins(20, 18, 20, 18)
        fl.setSpacing(14)
        t = QLabel("Filter Return Invoices")
        t.setStyleSheet("font-size: 16px;")
        fl.addWidget(t)

        row = QHBoxLayout()
        row.setSpacing(26)
        self.cmb_brand = self.searchable_combo("All Brands", [])
        row.addLayout(self.field("Brands", self.cmb_brand, 250))
        self.dt_start = self._date_edit()
        row.addLayout(self.field("Start Date", self.dt_start, 250))
        self.dt_end = self._date_edit()
        row.addLayout(self.field("End Date", self.dt_end, 250))
        row.addStretch()
        fl.addLayout(row)

        btns = QHBoxLayout()
        btns.setSpacing(8)
        btns.addWidget(self.button("Show", "show", self._show))
        btns.addWidget(self.button("Clear", "plain", self._clear))
        btns.addWidget(self.button("Print", "plain", self._print))
        btns.addStretch()
        fl.addLayout(btns)
        self.body.addWidget(fcard)

        tcard = self.card()
        tl = QVBoxLayout(tcard)
        tl.setContentsMargins(20, 18, 20, 12)
        tl.setSpacing(12)
        title = QLabel("Purchase Invoice Details")
        title.setStyleSheet("font-size: 22px;")
        tl.addWidget(title)
        self.tbl = self.table(
            HEADERS, stretch=(2,),
            widths={0: 170, 1: 170, 3: 110, 4: 150, 5: 150, 6: 170},
        )
        tl.addWidget(self.tbl, 1)
        self.lbl_count = QLabel("")
        self.lbl_count.setStyleSheet(f"font-size: 12px; color: {MUTED};")
        tl.addWidget(self.lbl_count)
        self.body.addWidget(tcard, 1)

    @staticmethod
    def _date_edit() -> QDateEdit:
        d = QDateEdit(QDate.currentDate())
        d.setCalendarPopup(True)
        d.setDisplayFormat("MM/dd/yyyy")
        d.setMinimumDate(QDate(2000, 1, 1))
        return d

    # -------------------------------------------------------------- data
    def refresh_data(self):
        try:
            brands = BrandWisePurchaseService.brands()
        except Exception as exc:
            QMessageBox.critical(self, "Brand Wise Purchase", f"Unable to load brands.\n\n{exc}")
            return
        self.fill_searchable(self.cmb_brand, "All Brands", [(n, bid) for bid, n in brands])
        self._load(self._filtered)

    def _load(self, filtered: bool):
        if filtered:
            args = (self.picked_data(self.cmb_brand),
                    self.dt_start.date().toPython(),
                    self.dt_end.date().toPython())
        else:
            args = (None, None, None)
        try:
            self.rows = BrandWisePurchaseService.purchases(*args)
        except Exception as exc:
            QMessageBox.critical(self, "Brand Wise Purchase", f"Unable to load the report.\n\n{exc}")
            return
        self._filtered = filtered
        self._fill()

    def _fill(self):
        tb = self.tbl
        tb.setRowCount(0)
        for r in self.rows:
            i = tb.rowCount()
            tb.insertRow(i)
            vals = [r["voucher"], _fmt_date(r["date"]), r["item"], _num(r["qty"]),
                    money(r["rate"]), money(r["discount"]), money(r["amount"])]
            for c, text in enumerate(vals):
                tb.setItem(i, c, self.cell(text))
        n = len(self.rows)
        self.lbl_count.setText(f"Showing {n} record{'s' if n != 1 else ''}")

    # ----------------------------------------------------------- actions
    def _show(self):
        if self.dt_start.date() > self.dt_end.date():
            QMessageBox.warning(self, "Brand Wise Purchase", "Start Date cannot be after End Date.")
            return
        self._load(True)

    def _clear(self):
        self.cmb_brand.setCurrentIndex(0)
        self.cmb_brand.setEditText("")
        self.dt_start.setDate(QDate.currentDate())
        self.dt_end.setDate(QDate.currentDate())
        self._load(False)

    def _note(self) -> str:
        if not self._filtered:
            return "All brands, all dates"
        brand = (self.cmb_brand.currentText().strip()
                 if self.cmb_brand.currentIndex() > 0 else "All Brands")
        return (f"Brand: {brand}  |  From {self.dt_start.date().toString('dd-MM-yyyy')} "
                f"to {self.dt_end.date().toString('dd-MM-yyyy')}")

    def _print(self):
        if not self.rows:
            QMessageBox.information(self, "Print", "There are no purchases to print.")
            return
        try:
            from ui.print_report import preview_report
            rows = [[r["voucher"], _fmt_date(r["date"]), r["supplier"], r["item"],
                     _num(r["qty"]), money(r["rate"]), money(r["discount"]), money(r["amount"])]
                    for r in self.rows]
            qty = sum(r["qty"] for r in self.rows)
            disc = sum(r["discount"] for r in self.rows)
            amt = sum(r["amount"] for r in self.rows)
            preview_report(
                self,
                title="Brand Wise Purchase",
                kicker="Purchase Report",
                headers=["Voucher No", "Date", "Supplier", "Item", "Qty", "Rate",
                         "Discount", "Amount"],
                rows=rows,
                stats=[("Lines", f"{len(rows):,}"), ("Qty", _num(qty)),
                       ("Amount", f"PKR {amt:,.0f}")],
                right_cols=[4, 5, 6, 7],
                center_cols=[1],
                tag_cols=[0],
                total_row=["", "", "", "TOTAL", _num(qty), "", money(disc), money(amt)],
                note=self._note(),
            )
        except Exception:
            import traceback
            err = traceback.format_exc()
            traceback.print_exc()
            QMessageBox.critical(self, "Print Error", err)
