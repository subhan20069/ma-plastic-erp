"""
Level 1 and Level 2 account screens (sidebar: Accounts > Level1 / Level2).

Same screens as the reference web ERP:

  List page   "Level 1 Accounts"        Dashboard > Level 1 Accounts
      [Add Level1] [Print Table]
      A/C CODE | LEVEL1 TITLE | GROUP TITLE | ACTION  (pencil = edit, red x = delete)

  Add page    "Add Level1"              Dashboard > Level1 List > Add Level1
      Level1 Title *   |   Group Title *
      [Submit] [Cancel]

Level 2 is the same with Level 2 in place of Level 1: its parent select is
"Level1 Title" and its list shows the Level 1 title as well.
The A/C code (01-001-000-0000 style) is created automatically.
The pencil opens the same page as "Edit Level1" (title can be changed; the group /
parent is locked because the code is built from it).
"""

from PySide6.QtCore import QPointF, QSize, Qt, QTimer
from PySide6.QtGui import QColor, QIcon, QPainter, QPalette, QPen, QPixmap, QPolygonF
from PySide6.QtWidgets import (
    QAbstractItemView, QComboBox, QFrame, QGridLayout, QHBoxLayout, QHeaderView,
    QLabel, QLineEdit, QMessageBox, QPushButton, QStackedWidget, QTableWidget,
    QTableWidgetItem, QToolButton, QVBoxLayout, QWidget,
)

from services.account_level_service import AccountLevelService

BLUE = "#1B7FC4"
GREEN = "#4B9A0F"
GREEN_DARK = "#3D8209"
BG = "#EFF3F4"
LINE = "#E3E8EA"
TEXT = "#777777"
MUTED = "#6B7B80"
RED = "#D0021B"

STYLE = f"""
QWidget#lvlRoot, QStackedWidget#lvlStack, QWidget#lvlPage {{ background-color: {BG}; }}
QTableCornerButton::section {{ background: #FFFFFF; border: none; }}
QWidget#lvlRoot QLabel {{ background: transparent; }}
QLabel#pageTitle {{ color: {BLUE}; font-size: 17px; font-weight: 600; }}
QLabel#crumb {{ color: {MUTED}; font-size: 12px; }}
QLabel#fieldLabel {{ color: {BLUE}; font-size: 14px; }}
QFrame#lvlCard {{ background: #FFFFFF; border: 1px solid {LINE}; }}
QPushButton {{ border: none; border-radius: 2px; font-size: 12px; padding: 0 26px;
               min-height: 36px; color: #FFFFFF; }}
QPushButton#btnAdd {{ background: {GREEN}; }}
QPushButton#btnAdd:hover {{ background: {GREEN_DARK}; }}
QPushButton#btnPrint, QPushButton#btnSubmit {{ background: {BLUE}; }}
QPushButton#btnPrint:hover, QPushButton#btnSubmit:hover {{ background: #166AA8; }}
QPushButton#btnSubmit {{ font-size: 14px; font-weight: 600; min-height: 42px; min-width: 44px; }}
QPushButton#btnCancel {{ background: #DDDDDD; color: #222222; font-size: 14px;
                         min-height: 42px; min-width: 38px; }}
QPushButton#btnCancel:hover {{ background: #CFCFCF; }}
QLineEdit, QComboBox {{ background: #FFFFFF; color: #333333; border: 1px solid #D5DADC;
                        border-radius: 2px; padding: 0 12px; min-height: 40px; font-size: 13px; }}
QLineEdit:focus, QComboBox:focus {{ border: 1px solid {BLUE}; }}
QComboBox:disabled {{ background: #F3F5F6; color: #666666; }}
QComboBox QAbstractItemView {{ background: #FFFFFF; color: #333333; border: 1px solid #D5DADC;
    selection-background-color: {BLUE}; selection-color: #FFFFFF; }}
QTableWidget {{ background: #FFFFFF; color: {TEXT}; border: 1px solid {LINE};
                gridline-color: {LINE}; font-size: 14px; outline: 0; }}
QTableWidget::item {{ padding-left: 16px; }}
QHeaderView::section {{ background: #FFFFFF; color: #222222; font-size: 13px; font-weight: 700;
                        padding: 14px 16px; border: none;
                        border-right: 1px solid {LINE}; border-bottom: 1px solid {LINE}; }}
QToolButton {{ border: none; background: transparent; }}
"""


# ----------------------------------------------------------------------
# small drawn icons (no icon files needed)
# ----------------------------------------------------------------------
def _icon(kind: str) -> QIcon:
    s = 36
    pm = QPixmap(s, s)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    if kind == "edit":
        dark, amber = QColor("#1F2A37"), QColor("#F2B01E")
        pen = QPen(dark, 7)
        pen.setCapStyle(Qt.PenCapStyle.FlatCap)
        p.setPen(pen)
        p.drawLine(QPointF(14, 22), QPointF(27, 9))
        pen = QPen(amber, 3)
        p.setPen(pen)
        p.drawLine(QPointF(13, 15), QPointF(20, 22))          # band between body and tip
        p.setPen(QPen(dark, 2))
        p.setBrush(dark)
        p.drawPolygon(QPolygonF([QPointF(5, 31), QPointF(9, 20), QPointF(16, 27)]))
    else:
        pen = QPen(QColor("#E8582C"), 5)
        pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        p.setPen(pen)
        p.drawLine(QPointF(9, 9), QPointF(27, 27))
        p.drawLine(QPointF(27, 9), QPointF(9, 27))
    p.end()
    return QIcon(pm)


class _LightPage(QWidget):
    """Plain page that paints its own light background (the app theme cannot override this)."""

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(BG))
        p.end()


class _RatioTable(QTableWidget):
    """Table whose columns keep fixed proportions of the width (ACTION column fixed)."""

    def __init__(self, headers, ratios, action_width, parent=None):
        super().__init__(0, len(headers), parent)
        self._ratios = ratios
        self._action_w = action_width
        self.setHorizontalHeaderLabels(headers)
        self.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setShowGrid(True)
        self.verticalHeader().setVisible(False)
        self.verticalHeader().setDefaultSectionSize(44)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        hdr = self.horizontalHeader()
        hdr.setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        hdr.setStretchLastSection(False)
        hdr.setDefaultAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        hdr.setHighlightSections(False)
        hdr.setMinimumHeight(46)

    def fit(self):
        n = self.columnCount()
        total = self.viewport().width()
        if total <= 0:
            return
        avail = total - self._action_w
        used = 0
        for c, r in enumerate(self._ratios):
            w = int(avail * r)
            self.setColumnWidth(c, w)
            used += w
        self.setColumnWidth(n - 1, total - used)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.fit()


class AccountLevelView(QWidget):
    LEVEL = 1

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("lvlRoot")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(STYLE)
        self.rows = []
        self.edit_id = None

        self.stack = QStackedWidget()
        self.stack.setObjectName("lvlStack")
        self.stack.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.addWidget(self.stack)
        self.stack.addWidget(self._build_list_page())
        self.stack.addWidget(self._build_form_page())

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(BG))
        p.end()

    # ------------------------------------------------------------ labels
    @property
    def n(self) -> int:
        return self.LEVEL

    def _headers(self):
        n = self.n
        if n == 1:
            return ["A/C CODE", "LEVEL1 TITLE", "GROUP TITLE", "ACTION"]
        return ["A/C CODE", f"LEVEL{n} TITLE", f"LEVEL{n - 1} TITLE", "GROUP TITLE", "ACTION"]

    # ------------------------------------------------------- page header
    def _header(self, title: str, crumb_html: str):
        row = QHBoxLayout()
        t = QLabel(title)
        t.setObjectName("pageTitle")
        row.addWidget(t)
        row.addStretch()
        c = QLabel(crumb_html)
        c.setObjectName("crumb")
        c.setTextFormat(Qt.TextFormat.RichText)
        c.setTextInteractionFlags(Qt.TextInteractionFlag.LinksAccessibleByMouse)
        pal = c.palette()
        pal.setColor(QPalette.ColorRole.Link, QColor(MUTED))
        c.setPalette(pal)
        c.linkActivated.connect(self._crumb_clicked)
        row.addWidget(c)
        return row, t, c

    @staticmethod
    def _link(href: str, text: str) -> str:
        return f"<a href='{href}' style='color:{MUTED};text-decoration:none'>{text}</a>"

    def _crumb_list(self) -> str:
        sep = " &nbsp;&gt;&nbsp; "
        return (self._link("dash", "Dashboard") + sep
                + f"<span style='color:{BLUE}'>Level {self.n} Accounts</span>")

    def _crumb_form(self, last: str) -> str:
        sep = " &nbsp;&gt;&nbsp; "
        return (self._link("dash", "Dashboard") + sep
                + self._link("list", f"Level{self.n} List") + sep
                + f"<span style='color:{BLUE}'>{last}</span>")

    def _crumb_clicked(self, href: str):
        if href == "list":
            self._show_list()
        elif href == "dash":
            win = self.window()
            if hasattr(win, "navigate_to"):
                win.navigate_to("dashboard")

    # --------------------------------------------------------- list page
    def _build_list_page(self) -> QWidget:
        n = self.n
        page = _LightPage()
        page.setObjectName("lvlPage")
        page.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        lay = QVBoxLayout(page)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(14)
        head, _t, _c = self._header(f"Level {n} Accounts", self._crumb_list())
        lay.addLayout(head)

        card = QFrame()
        card.setObjectName("lvlCard")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(16, 16, 16, 16)
        cl.setSpacing(22)

        btns = QHBoxLayout()
        btns.setSpacing(12)
        b_add = QPushButton(f"Add Level{n}")
        b_add.setObjectName("btnAdd")
        b_add.clicked.connect(lambda _=False: self._open_add())
        b_print = QPushButton("Print Table")
        b_print.setObjectName("btnPrint")
        b_print.clicked.connect(lambda _=False: self._print())
        for b in (b_add, b_print):
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            btns.addWidget(b)
        btns.addStretch()
        cl.addLayout(btns)

        headers = self._headers()
        ratios = [0.33, 0.39, 0.28] if n == 1 else [0.24, 0.30, 0.28, 0.18]
        self.tbl = _RatioTable(headers, ratios, 120)
        self.tbl.setMinimumHeight(300)
        cl.addWidget(self.tbl, 1)

        lay.addWidget(card, 1)
        return page

    # --------------------------------------------------------- form page
    def _build_form_page(self) -> QWidget:
        n = self.n
        page = _LightPage()
        page.setObjectName("lvlPage")
        page.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        lay = QVBoxLayout(page)
        lay.setContentsMargins(24, 20, 24, 20)
        lay.setSpacing(14)
        head, self.form_title, self.form_crumb = self._header(
            f"Add Level{n}", self._crumb_form(f"Add Level{n}"))
        lay.addLayout(head)

        card = QFrame()
        card.setObjectName("lvlCard")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(16, 42, 16, 22)
        cl.setSpacing(32)

        grid = QGridLayout()
        grid.setHorizontalSpacing(30)
        grid.setVerticalSpacing(10)
        parent_label = "Group Title" if n == 1 else f"Level{n - 1} Title"
        self.placeholder = "Select Group" if n == 1 else f"Select Level{n - 1}"
        grid.addWidget(self._field_label(f"Level{n} Title"), 0, 0)
        grid.addWidget(self._field_label(parent_label), 0, 1)
        self.txt_title = QLineEdit()
        self.txt_title.setPlaceholderText(f"Enter Level{n} Title")
        self.txt_title.setMaxLength(150)
        self.txt_title.returnPressed.connect(self._submit)
        self.cmb_parent = QComboBox()
        grid.addWidget(self.txt_title, 1, 0)
        grid.addWidget(self.cmb_parent, 1, 1)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        cl.addLayout(grid)

        btns = QHBoxLayout()
        btns.setSpacing(14)
        b_submit = QPushButton("Submit")
        b_submit.setObjectName("btnSubmit")
        b_submit.clicked.connect(lambda _=False: self._submit())
        b_cancel = QPushButton("Cancel")
        b_cancel.setObjectName("btnCancel")
        b_cancel.clicked.connect(lambda _=False: self._show_list())
        for b in (b_submit, b_cancel):
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            btns.addWidget(b)
        btns.addStretch()
        cl.addLayout(btns)

        lay.addWidget(card)
        lay.addStretch(1)
        return page

    @staticmethod
    def _field_label(text: str) -> QLabel:
        lbl = QLabel(f"{text} <span style='color:{RED}'>*</span>")
        lbl.setObjectName("fieldLabel")
        lbl.setTextFormat(Qt.TextFormat.RichText)
        return lbl

    # -------------------------------------------------------------- data
    def showEvent(self, event):
        super().showEvent(event)
        if self.stack.currentIndex() == 0:
            QTimer.singleShot(0, self.reload)

    def refresh_data(self):
        if self.stack.currentIndex() == 0:
            self.reload()

    def reload(self, select_id=None):
        try:
            self.rows = AccountLevelService.list_level(self.n)
        except Exception as exc:
            QMessageBox.critical(self, f"Level {self.n} Accounts", f"Unable to load.\n\n{exc}")
            return
        tb = self.tbl
        tb.setRowCount(0)
        action_col = tb.columnCount() - 1
        target = None
        for r in self.rows:
            i = tb.rowCount()
            tb.insertRow(i)
            vals = [r["code"], r["title"]]
            if self.n > 1:
                vals.append(r["parent_title"])
            vals.append(r["group"])
            for c, text in enumerate(vals):
                it = QTableWidgetItem(text)
                it.setTextAlignment(Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
                tb.setItem(i, c, it)
            tb.setCellWidget(i, action_col, self._actions_cell(r["id"]))
            if r["id"] == select_id:
                target = i
        tb.fit()
        if target is not None:
            tb.scrollToItem(tb.item(target, 0), QAbstractItemView.ScrollHint.PositionAtCenter)

    def _actions_cell(self, acc_id: int) -> QWidget:
        w = QWidget()
        w.setStyleSheet("background: transparent;")
        lay = QHBoxLayout(w)
        lay.setContentsMargins(14, 0, 0, 0)
        lay.setSpacing(10)
        for kind, tip, slot in (("edit", "Edit", self._open_edit),
                                ("delete", "Delete", self._delete)):
            b = QToolButton()
            b.setIcon(_icon(kind))
            b.setIconSize(QSize(16, 16))
            b.setToolTip(tip)
            b.setAutoRaise(True)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.clicked.connect(lambda _=False, s=slot, i=acc_id: s(i))
            lay.addWidget(b)
        lay.addStretch()
        return w

    # ----------------------------------------------------------- actions
    def _fill_parent_combo(self) -> bool:
        """Group list (Level 1) or Level 1 list (Level 2). False if there is nothing to pick."""
        self.cmb_parent.clear()
        self.cmb_parent.addItem(self.placeholder, None)
        if self.n == 1:
            choices = [(title, no) for no, title in AccountLevelService.group_choices()]
        else:
            choices = [(title, pid) for pid, title in AccountLevelService.parent_choices(self.n)]
        for text, data in choices:
            self.cmb_parent.addItem(text, data)
        return len(choices) > 0

    def _open_add(self):
        n = self.n
        try:
            has_parents = self._fill_parent_combo()
        except Exception as exc:
            QMessageBox.critical(self, f"Add Level{n}", f"Unable to open.\n\n{exc}")
            return
        if not has_parents:
            QMessageBox.information(self, f"Add Level{n}",
                                    f"Please add a Level{n - 1} account first.")
            return
        self.edit_id = None
        self.txt_title.clear()
        self.cmb_parent.setEnabled(True)
        self.form_title.setText(f"Add Level{n}")
        self.form_crumb.setText(self._crumb_form(f"Add Level{n}"))
        self.stack.setCurrentIndex(1)
        self.txt_title.setFocus()

    def _open_edit(self, acc_id: int):
        n = self.n
        try:
            acc = AccountLevelService.get(acc_id)
            if not acc:
                self.reload()
                return
            self._fill_parent_combo()
        except Exception as exc:
            QMessageBox.critical(self, f"Edit Level{n}", f"Unable to open.\n\n{exc}")
            return
        key = acc["group_no"] if n == 1 else acc["parent_id"]
        self.cmb_parent.setCurrentIndex(max(self.cmb_parent.findData(key), 0))
        self.cmb_parent.setEnabled(False)        # the code is built from it
        self.edit_id = acc_id
        self.txt_title.setText(acc["title"])
        self.form_title.setText(f"Edit Level{n}")
        self.form_crumb.setText(self._crumb_form(f"Edit Level{n}"))
        self.stack.setCurrentIndex(1)
        self.txt_title.setFocus()

    def _show_list(self):
        self.edit_id = None
        self.stack.setCurrentIndex(0)
        self.reload()

    def _submit(self):
        n = self.n
        title = self.txt_title.text().strip()
        if not title:
            QMessageBox.warning(self, "Required", f"Please enter Level{n} Title.")
            self.txt_title.setFocus()
            return
        try:
            if self.edit_id:
                ok, msg = AccountLevelService.rename(self.edit_id, title)
                new_id = self.edit_id
            else:
                pick = self.cmb_parent.currentData()
                if pick is None:
                    what = "Group Title" if n == 1 else f"Level{n - 1} Title"
                    QMessageBox.warning(self, "Required", f"Please select {what}.")
                    return
                if n == 1:
                    ok, msg, new_id = AccountLevelService.add(1, title, group_no=pick)
                else:
                    ok, msg, new_id = AccountLevelService.add(n, title, parent_id=pick)
        except Exception as exc:
            QMessageBox.critical(self, "Submit", f"Unable to save.\n\n{exc}")
            return
        if not ok:
            QMessageBox.warning(self, "Cannot Save", msg)
            return
        self.edit_id = None
        self.stack.setCurrentIndex(0)
        self.reload(select_id=new_id)

    def _delete(self, acc_id: int):
        try:
            acc = AccountLevelService.get(acc_id)
        except Exception as exc:
            QMessageBox.critical(self, "Delete", f"Unable to delete.\n\n{exc}")
            return
        if not acc:
            self.reload()
            return
        ask = QMessageBox.question(
            self, "Delete", f"Delete {acc['code']} - {acc['title']}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if ask != QMessageBox.StandardButton.Yes:
            return
        try:
            ok, msg = AccountLevelService.delete(acc_id)
        except Exception as exc:
            QMessageBox.critical(self, "Delete", f"Unable to delete.\n\n{exc}")
            return
        if not ok:
            QMessageBox.warning(self, "Cannot Delete", msg)
            return
        self.reload()

    def _print(self):
        """Prints the table exactly as shown (same columns, no ACTION)."""
        try:
            from ui.print_report import preview_report
            headers = [h.title() if h != "A/C CODE" else "A/C Code"
                       for h in self._headers()[:-1]]
            rows = []
            for r in self.rows:
                row = [r["code"], r["title"]]
                if self.n > 1:
                    row.append(r["parent_title"])
                row.append(r["group"])
                rows.append(row)
            preview_report(
                self,
                title=f"Level {self.n} Accounts",
                kicker="Accounts",
                headers=headers,
                rows=rows,
                serial=False,
                landscape=False,
            )
        except Exception:
            import traceback
            QMessageBox.critical(self, "Print Error", traceback.format_exc())


class AccountLevel1View(AccountLevelView):
    LEVEL = 1


class AccountLevel2View(AccountLevelView):
    LEVEL = 2
