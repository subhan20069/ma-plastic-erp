"""
Suppliers screen (sidebar: Purchase > Supplier).

Same layout as the reference web ERP "Suppliers" screen:

  List page : [Add Supplier] [Print Table]
              Table: ID | NAME | CITY | EMAIL | ACTION (edit, delete)
  Add page  : Supplier Name * | Company Name
              Mobile         | City
              Email          | NTN
              Address
              [Save Supplier] [Cancel]

"Print Table" opens the professional print preview (same look as the other
printed lists).  Everything is saved through the existing SupplierService, so
supplier codes, the linked ledger account and the delete / deactivate rule
(suppliers with purchases are deactivated, not deleted) stay as they were.
"""

import html

from PySide6.QtCore import QSize, Qt
from PySide6.QtWidgets import (
    QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QMessageBox,
    QSizePolicy, QToolButton, QVBoxLayout, QWidget,
)

from services.supplier_service import SupplierService
from ui.views.customer_view import (
    BLUE, INK, INPUT_QSS, _btn, _caption, _icon,
)
from ui.views.report_common import ACCENT, MUTED, ReportPage

HEADERS = ["ID", "NAME", "CITY", "EMAIL", "ACTION"]
COL_ACTION = 4


class SupplierView(ReportPage):
    def __init__(self, parent=None):
        super().__init__("Suppliers", "Suppliers", parent, section="Dashboard")
        self.rows = []
        self._edit_id = None
        self._edit_rec = None
        # title + breadcrumb labels created by ReportPage (head row is body item 0)
        head = self.body.itemAt(0).layout()
        self._title = head.itemAt(0).widget()
        self._crumb = head.itemAt(2).widget()
        self._build()
        self.refresh_data()

    # ------------------------------------------------------------ layout
    def _build(self):
        # ---------------- list card: buttons + table
        tcard = self.card()
        tl = QVBoxLayout(tcard)
        tl.setContentsMargins(20, 18, 20, 12)
        tl.setSpacing(14)

        btns = QHBoxLayout()
        btns.setSpacing(12)
        btns.addWidget(self.button("Add Supplier", "add", self._add))
        btns.addWidget(self.button("Print Table", "show", self._print))
        btns.addStretch()
        tl.addLayout(btns)

        self.tbl = self.table(
            HEADERS, stretch=(1,),
            widths={0: 90, 2: 250, 3: 300, 4: 110},
        )
        tl.addWidget(self.tbl, 1)
        self.lbl_count = QLabel("")
        self.lbl_count.setStyleSheet(f"font-size: 12px; color: {MUTED};")
        tl.addWidget(self.lbl_count)
        self.body.addWidget(tcard, 1)
        self._list_cards = (tcard,)

        # ---------------- add / edit form
        # The form card sits directly on the page (no extra container widget), so
        # nothing can paint a dark background behind it.
        self.form_page = self._build_form()
        self.form_page.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Maximum)
        self.body.addWidget(self.form_page)
        self.body.addStretch(0)           # empty space under the form is the page colour
        self.form_page.hide()

    def _build_form(self) -> QFrame:
        card = self.card()
        lay = QVBoxLayout(card)
        lay.setContentsMargins(28, 26, 28, 26)
        lay.setSpacing(22)

        def edit(placeholder: str) -> QLineEdit:
            e = QLineEdit()
            e.setPlaceholderText(placeholder)
            e.setStyleSheet(INPUT_QSS)
            return e

        self.txt_name = edit("Enter Supplier Name")
        self.txt_company = edit("Enter Company Name")
        self.txt_mobile = edit("Enter Mobile Number")
        self.txt_city = edit("Enter City Name")
        self.txt_email = edit("Enter Email Address")
        self.txt_ntn = edit("Enter NTN Number")
        self.txt_address = edit("Enter Address")

        g = QGridLayout()
        g.setHorizontalSpacing(30)
        g.setVerticalSpacing(8)
        cells = [
            [("Supplier Name", True, self.txt_name), ("Company Name", False, self.txt_company)],
            [("Mobile", False, self.txt_mobile), ("City", False, self.txt_city)],
            [("Email", False, self.txt_email), ("NTN", False, self.txt_ntn)],
            [("Address", False, self.txt_address), None],
        ]
        for r, pair in enumerate(cells):
            for c, cell in enumerate(pair):
                if cell is None:
                    continue
                cap, req, widget = cell
                g.addWidget(_caption(cap, req), r * 2, c)
                g.addWidget(widget, r * 2 + 1, c)
        g.setColumnStretch(0, 1)
        g.setColumnStretch(1, 1)
        lay.addLayout(g)

        br = QHBoxLayout()
        br.setSpacing(12)
        self.btn_save = _btn("Save Supplier", BLUE, "#FFFFFF", "#17669F", 150)
        self.btn_save.clicked.connect(lambda _=False: self._save())
        b_cancel = _btn("Cancel", "#E5E7EB", INK, "#D1D5DB", 95)
        b_cancel.clicked.connect(lambda _=False: self._show_list())
        br.addWidget(self.btn_save)
        br.addWidget(b_cancel)
        br.addStretch()
        lay.addLayout(br)
        return card

    # ------------------------------------------------------- header text
    def _set_head(self, title: str, trail: list):
        """trail = breadcrumb parts after 'Dashboard'; the last one is highlighted."""
        self._title.setText(title)
        parts = ["Dashboard"] + [html.escape(p) for p in trail[:-1]]
        parts.append(f"<span style='color:{ACCENT}'>{html.escape(trail[-1])}</span>")
        self._crumb.setText("  &gt;  ".join(parts))

    # -------------------------------------------------------------- data
    def refresh_data(self):
        try:
            suppliers = SupplierService.get_all_suppliers(active_filter=True)
        except Exception as exc:
            QMessageBox.critical(self, "Suppliers", f"Unable to load suppliers.\n\n{exc}")
            return
        self.rows = sorted(suppliers, key=lambda s: s["id"])
        self._fill()

    def _fill(self):
        tb = self.tbl
        tb.setRowCount(0)
        for r in self.rows:
            i = tb.rowCount()
            tb.insertRow(i)
            for c, text in enumerate([r["id"], r["name"], r["city"], r["email"]]):
                tb.setItem(i, c, self.cell(text))
            tb.setCellWidget(i, COL_ACTION, self._actions_cell(r))
        n = len(self.rows)
        self.lbl_count.setText(f"Showing {n} supplier{'s' if n != 1 else ''}")

    def _actions_cell(self, r) -> QWidget:
        w = QWidget()
        w.setStyleSheet("background: transparent;")
        lay = QHBoxLayout(w)
        lay.setContentsMargins(10, 0, 10, 0)
        lay.setSpacing(8)
        for kind, color, tip, slot in (
            ("edit", "#10231C", "Edit supplier", self._edit),
            ("delete", "#DC4C2C", "Delete supplier", self._delete),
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
    def _clear_form(self):
        for e in (self.txt_name, self.txt_company, self.txt_mobile, self.txt_city,
                  self.txt_email, self.txt_ntn, self.txt_address):
            e.clear()

    def _open_form(self, title: str, trail: list, button: str):
        self._set_head(title, trail)
        self.btn_save.setText(button)
        for w in self._list_cards:
            w.hide()
        self.form_page.show()
        self.txt_name.setFocus()

    def _show_list(self):
        self._edit_id = None
        self._edit_rec = None
        self.form_page.hide()
        for w in self._list_cards:
            w.show()
        self._set_head("Suppliers", ["Suppliers"])

    def _add(self):
        self._edit_id = None
        self._edit_rec = None
        self._clear_form()
        self._open_form("Add Supplier", ["Suppliers List", "Add Supplier"], "Save Supplier")

    def _edit(self, r):
        try:
            s = SupplierService.get_supplier_by_id(r["id"])
        except Exception as exc:
            QMessageBox.critical(self, "Edit Supplier", f"Unable to open the supplier.\n\n{exc}")
            return
        if not s:
            QMessageBox.warning(self, "Edit Supplier", "This supplier no longer exists.")
            self.refresh_data()
            return
        self._edit_id = s["id"]
        self._edit_rec = s                       # keeps code / notes / status as they are
        self.txt_name.setText(s["name"])
        self.txt_company.setText(s["company_name"])
        self.txt_mobile.setText(s["phone"])
        self.txt_city.setText(s["city"])
        self.txt_email.setText(s["email"])
        self.txt_ntn.setText(s["tax_id"])
        self.txt_address.setText(s["address"])
        self._open_form("Edit Supplier", ["Suppliers List", "Edit Supplier"], "Update Supplier")

    def _save(self):
        name = self.txt_name.text().strip()
        if not name:
            QMessageBox.warning(self, "Supplier", "Please fill the required field(s): Supplier Name.")
            self.txt_name.setFocus()
            return
        data = {
            "name": name,
            "company_name": self.txt_company.text().strip(),
            "phone": self.txt_mobile.text().strip(),
            "city": self.txt_city.text().strip(),
            "email": self.txt_email.text().strip(),
            "tax_id": self.txt_ntn.text().strip(),
            "address": self.txt_address.text().strip(),
        }
        try:
            if self._edit_id is None:
                ok, msg, _sid = SupplierService.create_supplier(data)
            else:
                old = self._edit_rec
                data["notes"] = old["notes"]
                data["is_active"] = old["is_active"]
                ok, msg = SupplierService.update_supplier(self._edit_id, data)
        except Exception as exc:
            QMessageBox.critical(self, "Supplier", f"Unable to save the supplier.\n\n{exc}")
            return
        if not ok:
            QMessageBox.warning(self, "Supplier", msg)
            return
        self._show_list()
        self.refresh_data()

    def _delete(self, r):
        ask = QMessageBox.question(
            self, "Delete supplier",
            f"Delete supplier '{r['name']}'?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if ask != QMessageBox.StandardButton.Yes:
            return
        try:
            ok, msg = SupplierService.delete_supplier(r["id"])
        except Exception as exc:
            QMessageBox.critical(self, "Delete Supplier", str(exc))
            return
        if not ok and "deactivated" in msg.lower():
            QMessageBox.information(
                self, "Delete Supplier",
                f"'{r['name']}' already has purchases, so it was removed from the list "
                "but kept in the records (purchase history is not lost).")
        elif not ok:
            QMessageBox.warning(self, "Delete Supplier", msg)
            return
        self.refresh_data()

    def _print(self):
        if not self.rows:
            QMessageBox.information(self, "Print", "There are no suppliers to print.")
            return
        try:
            from ui.print_report import preview_report
            rows = [[r["id"], r["name"], r["company_name"], r["phone"], r["city"],
                     r["email"], r["tax_id"]] for r in self.rows]
            preview_report(
                self,
                title="Suppliers",
                kicker="Supplier List",
                headers=["ID", "Name", "Company", "Mobile", "City", "Email", "NTN"],
                rows=rows,
                stats=[("Suppliers", f"{len(rows):,}")],
                serial=False,
                note="All active suppliers",
            )
        except Exception:
            import traceback
            err = traceback.format_exc()
            traceback.print_exc()
            QMessageBox.critical(self, "Print Error", err)
