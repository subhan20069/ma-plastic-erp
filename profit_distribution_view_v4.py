"""
Profit Distribution screen (sidebar: Accounts > Profit Distribution), same as the reference web ERP
(all light):

  Filter Profit Distribution Period:  Start Date | End Date     [Calculate Profit] [Reset] [Print]
  Partner Distribution Worksheet (Period: dd-mm-yyyy To dd-mm-yyyy)                  [Add Partner]
      cards   TOTAL NET PROFIT (PERIOD) | TOTAL AMOUNT PAYED | REMAINING UNALLOCATED BALANCE
      table   S.# | SHAREHOLDER / PARTNER | SHARE (%) | PREVIOUS BALANCE | PROFIT SHARE | PAYED |
              REMAINING | ACTION                              last row "Total"
      Settlement Remarks / Notes                                    [Save & Record Distribution]
  Distribution History  (every saved settlement, with Print / Delete)

Calculate Profit fills the net profit of the chosen dates (gross profit - expenses). Every row:
Profit Share = Net Profit x Share % ; Remaining = Previous Balance + Profit Share - Payed.
Save & Record Distribution stores the settlement, Print opens the print preview of the worksheet.
"""

from datetime import date
from decimal import Decimal, InvalidOperation
import html

from PySide6.QtCore import QPointF, QRectF, QSize, Qt, QTimer
from PySide6.QtGui import (
    QBrush, QColor, QDoubleValidator, QFont, QIcon, QPainter, QPainterPath, QPalette, QPen,
    QPixmap, QPolygonF,
)
from PySide6.QtWidgets import (
    QComboBox, QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QMessageBox, QPushButton,
    QScrollArea, QTableWidgetItem, QToolButton, QVBoxLayout, QWidget,
)

from services.profit_distribution_service import ProfitDistributionService
from ui.views.account_level_view import _icon, _LightPage, _RatioTable
from ui.views.cash_payment_view import (
    BG, BLUE, GREEN, GREEN_DARK, MUTED, STYLE, _box, _date_edit, _fmt_date, _light_palette,
    _money, _py, _qd,
)

UI_VERSION = "light-v4"
AL = Qt.AlignmentFlag
HEAD_BG = "#EDF0F5"
ROW_ALT = "#F6F7F9"
TOTAL_BG = "#EDF0F5"
ROW_H = 63
HEAD_H = 52
TOTAL_H = 54
MAX_ROWS = 30

EXTRA_STYLE = f"""
QFrame#statCard {{ background: #F1F4F7; border: 1px solid #DCE1E6; }}
QLabel#statCap {{ color: #7A8791; font-size: 12px; font-weight: 600; }}
QLabel#wsTitle {{ color: #222222; font-size: 17px; }}
QLabel#period {{ color: {MUTED}; font-size: 12px; }}
QLabel#notesLabel {{ color: #333333; font-size: 13px; }}
QPushButton#btnCalc {{ background: {BLUE}; }}
QPushButton#btnCalc:hover {{ background: #166AA8; }}
QPushButton#btnGreen {{ background: {GREEN}; }}
QPushButton#btnGreen:hover {{ background: {GREEN_DARK}; }}
QPushButton#btnSave {{ background: {GREEN}; font-weight: 600; padding: 0 30px; }}
QPushButton#btnSave:hover {{ background: {GREEN_DARK}; }}
QPushButton#rowPrint, QPushButton#rowDelete {{ background: transparent; min-height: 28px;
        padding: 0 8px; font-size: 13px; font-weight: 600; }}
QPushButton#rowPrint {{ color: {BLUE}; }}
QPushButton#rowDelete {{ color: #E0533D; }}
QLineEdit#numIn {{ background: #FFFFFF; color: #222222; border: 1px solid #D5DADC; padding: 0 8px; }}
QLineEdit#roShare {{ background: #F6F7F8; color: #222222; border: 1px solid #DDDDDD; font-weight: 600; padding: 0 8px; }}
QLineEdit#roRemain {{ background: #FDEEEE; color: #A5141B; border: 1px solid #F3D4D4; font-weight: 700; padding: 0 8px; }}
"""

TABLE_STYLE = f"""
QTableWidget {{ background: #FFFFFF; border: 1px solid #DEE2E6; gridline-color: #DEE2E6; }}
QTableCornerButton::section {{ background: {HEAD_BG}; border: none; }}
QTableWidget::item {{ padding-left: 10px; padding-right: 10px; color: #7A7F85; }}
QHeaderView::section {{ background: {HEAD_BG}; color: #2B2F33; border: none; font-size: 12px;
                        font-weight: 700; padding: 0 8px;
                        border-right: 1px solid #DEE2E6; border-bottom: 2px solid #D5D9DE; }}
"""


# ---------------------------------------------------------------- small helpers
def _glyph(kind: str, color: str = "#FFFFFF") -> QIcon:
    """Tiny line icons for the buttons / card titles."""
    s = 40
    pm = QPixmap(s, s)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    c = QColor(color)
    pen = QPen(c, 4)
    pen.setCapStyle(Qt.PenCapStyle.RoundCap)
    pen.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
    p.setPen(pen)
    if kind == "search":
        p.drawEllipse(QRectF(6, 6, 20, 20))
        p.drawLine(QPointF(23, 23), QPointF(34, 34))
    elif kind == "print":
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawRect(QRectF(11, 5, 18, 10))
        p.drawRoundedRect(QRectF(4, 15, 32, 13), 3, 3)
        p.drawRect(QRectF(11, 24, 18, 12))
    elif kind == "plus":
        p.drawLine(QPointF(20, 6), QPointF(20, 34))
        p.drawLine(QPointF(6, 20), QPointF(34, 20))
    elif kind == "check":
        p.setBrush(c)
        p.drawEllipse(QRectF(4, 4, 32, 32))
        p.setPen(QPen(QColor(GREEN), 4, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap,
                      Qt.PenJoinStyle.RoundJoin))
        p.drawPolyline(QPolygonF([QPointF(12, 21), QPointF(18, 27), QPointF(29, 14)]))
    elif kind == "filter":
        p.setBrush(c)
        p.drawPolygon(QPolygonF([QPointF(5, 7), QPointF(35, 7), QPointF(23, 21),
                                 QPointF(23, 34), QPointF(17, 30), QPointF(17, 21)]))
    elif kind == "pie":
        p.setBrush(c)
        p.drawPie(QRectF(5, 7, 28, 28), 90 * 16, 270 * 16)
        p.drawPie(QRectF(9, 3, 28, 28), 0, 85 * 16)
    p.end()
    return QIcon(pm)


def _num(text) -> Decimal:
    t = str(text or "").replace(",", "").strip()
    if t in ("", "-", "."):
        return Decimal("0.00")
    try:
        return Decimal(t).quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError):
        return Decimal("0.00")


def _plain(v) -> str:
    return f"{Decimal(v or 0):.2f}"


def _rs(v) -> str:
    return f"Rs. {Decimal(v or 0):,.2f}"


def _item(text, align, bold=False, color=None, bg=None):
    it = QTableWidgetItem(text)
    it.setTextAlignment(align | AL.AlignVCenter)
    it.setFlags(Qt.ItemFlag.ItemIsEnabled)
    if color:
        it.setForeground(QBrush(QColor(color)))
    if bold:
        f = QFont()
        f.setBold(True)
        it.setFont(f)
    if bg:
        it.setBackground(QBrush(QColor(bg)))
    return it


def _plain_widget(bg: str = "#FFFFFF") -> QWidget:
    """Cell holder with an explicit light colour (the app theme would make it dark navy)."""
    w = QWidget()
    w.setObjectName("pdCell")
    w.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
    w.setStyleSheet(f"QWidget#pdCell {{ background: {bg}; }}")
    return w


def _light_combo_popup(combo: QComboBox) -> None:
    """The drop-down list of a combo box is its own window: make it light as well."""
    view = combo.view()
    view.setStyleSheet("QListView { background: #FFFFFF; color: #333333; border: none; outline: 0; }"
                       "QListView::item { min-height: 28px; padding-left: 8px; }"
                       "QListView::item:selected { background: #1B7FC4; color: #FFFFFF; }")
    view.setPalette(_light_palette())
    frame = view.window()
    if frame is not None:
        frame.setStyleSheet("background: #FFFFFF; border: 1px solid #D5DADC;")


def _wrap(widget: QWidget) -> QWidget:
    """Cell content with the same inner spacing the reference uses."""
    box = QWidget()
    box.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
    box.setStyleSheet("background: transparent;")
    lay = QHBoxLayout(box)
    lay.setContentsMargins(8, 11, 8, 11)
    lay.addWidget(widget)
    return box


def _line_edit(placeholder="0.00", align=AL.AlignRight, readonly=False, name="numIn",
               negative=False) -> QLineEdit:
    e = QLineEdit()
    e.setObjectName(name)
    e.setPlaceholderText(placeholder)
    e.setAlignment(align | AL.AlignVCenter)
    e.setFixedHeight(40)
    if readonly:
        e.setReadOnly(True)
        e.setFocusPolicy(Qt.FocusPolicy.NoFocus)
    else:
        v = QDoubleValidator(-999999999.0 if negative else 0.0, 999999999.0, 2, e)
        v.setNotation(QDoubleValidator.Notation.StandardNotation)
        e.setValidator(v)
    return e


class ProfitDistributionView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("cpRoot")                  # styled by the Cash Payment stylesheet
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setPalette(_light_palette())
        self.setStyleSheet(STYLE + EXTRA_STYLE)
        self.net_profit = Decimal("0.00")
        self.partners = []          # [(id, name)]
        self.rows = []              # worksheet rows (dicts of widgets)
        self.history = []
        self._busy = False
        self._first = True
        self._build()
        import logging
        logging.getLogger("ModernOil").info("Profit Distribution screen %s loaded from %s",
                                            UI_VERSION, __file__)

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(BG))
        p.end()

    @staticmethod
    def _defaults():
        """Start = first day of the month three months back, End = today (as in the reference)."""
        today = date.today()
        m = today.month - 3
        y = today.year
        if m < 1:
            m += 12
            y -= 1
        return date(y, m, 1), today

    # ------------------------------------------------------------------ build
    def _build(self):
        content = _LightPage()
        lay = QVBoxLayout(content)
        lay.setContentsMargins(24, 20, 24, 24)
        lay.setSpacing(16)

        row = QHBoxLayout()
        t = QLabel("Profit Distribution")
        t.setObjectName("pageTitle")
        row.addWidget(t)
        row.addStretch()
        c = QLabel(f"<a href='dash' style='color:{MUTED};text-decoration:none'>Dashboard</a>"
                   f" &nbsp;&gt;&nbsp; <span style='color:{BLUE}'>Profit Distribution</span>")
        c.setObjectName("crumb")
        c.setTextFormat(Qt.TextFormat.RichText)
        c.setTextInteractionFlags(Qt.TextInteractionFlag.LinksAccessibleByMouse)
        pal = c.palette()
        pal.setColor(QPalette.ColorRole.Link, QColor(MUTED))
        c.setPalette(pal)
        c.linkActivated.connect(self._crumb_clicked)
        row.addWidget(c)
        lay.addLayout(row)

        # ---- filter card
        fcard = QFrame()
        fcard.setObjectName("cpCard")
        fl = QVBoxLayout(fcard)
        fl.setContentsMargins(16, 22, 16, 18)
        fl.setSpacing(22)
        trow = QHBoxLayout()
        trow.setSpacing(8)
        ficon = QLabel()
        ficon.setPixmap(_glyph("filter", "#333333").pixmap(QSize(16, 16)))
        trow.addWidget(ficon)
        ft = QLabel("Filter Profit Distribution Period")
        ft.setObjectName("cardTitle")
        trow.addWidget(ft)
        trow.addStretch()
        fl.addLayout(trow)

        first, last = self._defaults()
        self.dt_start = _date_edit()
        self.dt_start.setDate(_qd(first))
        self.dt_end = _date_edit()
        self.dt_end.setDate(_qd(last))
        grid = QGridLayout()
        grid.setHorizontalSpacing(30)
        grid.setVerticalSpacing(8)
        for col, (text, w) in enumerate((("Start Date", self.dt_start), ("End Date", self.dt_end))):
            lab = QLabel(text)
            lab.setObjectName("filterLabel")
            grid.addWidget(lab, 0, col)
            w.setFixedWidth(290)
            grid.addWidget(w, 1, col)
        grid.setColumnStretch(2, 1)
        fl.addLayout(grid)

        btns = QHBoxLayout()
        btns.setSpacing(3)
        b_calc = QPushButton("  Calculate Profit")
        b_calc.setObjectName("btnCalc")
        b_calc.setIcon(_glyph("search"))
        b_calc.setIconSize(QSize(15, 15))
        b_calc.clicked.connect(lambda _=False: self._calculate(True))
        b_reset = QPushButton("Reset")
        b_reset.setObjectName("btnPrint")
        b_reset.clicked.connect(lambda _=False: self._reset())
        b_print = QPushButton("  Print")
        b_print.setObjectName("btnPrint")
        b_print.setIcon(_glyph("print", "#222222"))
        b_print.setIconSize(QSize(15, 15))
        b_print.clicked.connect(lambda _=False: self._print_worksheet())
        for b in (b_calc, b_reset, b_print):
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            btns.addWidget(b)
        btns.addStretch()
        fl.addLayout(btns)
        lay.addWidget(fcard)

        # ---- worksheet card
        wcard = QFrame()
        wcard.setObjectName("cpCard")
        wl = QVBoxLayout(wcard)
        wl.setContentsMargins(16, 22, 16, 22)
        wl.setSpacing(22)

        head = QHBoxLayout()
        head.setSpacing(8)
        picon = QLabel()
        picon.setPixmap(_glyph("pie", "#222222").pixmap(QSize(18, 18)))
        head.addWidget(picon)
        wt = QLabel("Partner Distribution Worksheet")
        wt.setObjectName("wsTitle")
        head.addWidget(wt)
        self.lbl_period = QLabel("")
        self.lbl_period.setObjectName("period")
        self.lbl_period.setTextFormat(Qt.TextFormat.RichText)
        head.addWidget(self.lbl_period)
        head.addStretch()
        b_add = QPushButton("  Add Partner")
        b_add.setObjectName("btnGreen")
        b_add.setIcon(_glyph("plus"))
        b_add.setIconSize(QSize(15, 15))
        b_add.setCursor(Qt.CursorShape.PointingHandCursor)
        b_add.clicked.connect(lambda _=False: self._add_row())
        head.addWidget(b_add)
        wl.addLayout(head)

        cards = QHBoxLayout()
        cards.setSpacing(30)
        self.val_net = self._stat_card(cards, "TOTAL NET PROFIT (PERIOD)", BLUE, "#1D5C3F")
        self.val_paid = self._stat_card(cards, "TOTAL AMOUNT PAYED", "#4B9A0F", "#3BA55C")
        self.val_unalloc = self._stat_card(cards, "REMAINING UNALLOCATED BALANCE", "#E8603C", "#DC3545")
        wl.addLayout(cards)

        self.tbl = _RatioTable(
            ["S.#", "SHAREHOLDER / PARTNER", "SHARE (%)", "PREVIOUS BALANCE", "PROFIT SHARE",
             "PAYED", "REMAINING", "ACTION"],
            [0.050, 0.270, 0.100, 0.150, 0.140, 0.140, 0.150], 110)
        self.tbl.setStyleSheet(TABLE_STYLE)
        for c_, al in enumerate((AL.AlignHCenter, AL.AlignLeft, AL.AlignLeft, AL.AlignLeft,
                                 AL.AlignRight, AL.AlignRight, AL.AlignRight, AL.AlignHCenter)):
            h = self.tbl.horizontalHeaderItem(c_)
            h.setTextAlignment(al | AL.AlignVCenter)
        self.tbl.horizontalHeader().setFixedHeight(HEAD_H)
        self.tbl.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.tbl.insertRow(0)                               # the "Total" row, always last
        self._style_total_row()
        wl.addWidget(self.tbl)

        bottom = QHBoxLayout()
        bottom.setSpacing(20)
        nbox = QVBoxLayout()
        nbox.setSpacing(8)
        nl = QLabel("Settlement Remarks / Notes")
        nl.setObjectName("notesLabel")
        nbox.addWidget(nl)
        self.ed_notes = QLineEdit()
        self.ed_notes.setPlaceholderText("E.g. August 2026 Profit Settlement To Partners")
        self.ed_notes.setFixedHeight(44)
        self.ed_notes.setMaxLength(250)
        nbox.addWidget(self.ed_notes)
        bottom.addLayout(nbox, 2)
        bottom.addStretch(1)
        b_save = QPushButton("  Save && Record Distribution")
        b_save.setObjectName("btnSave")
        b_save.setIcon(_glyph("check"))
        b_save.setIconSize(QSize(16, 16))
        b_save.setCursor(Qt.CursorShape.PointingHandCursor)
        b_save.setFixedHeight(44)
        b_save.clicked.connect(lambda _=False: self._save())
        bottom.addWidget(b_save, 0, AL.AlignBottom)
        wl.addLayout(bottom)
        lay.addWidget(wcard)

        # ---- history card
        hcard = QFrame()
        hcard.setObjectName("cpCard")
        hl = QVBoxLayout(hcard)
        hl.setContentsMargins(16, 22, 16, 22)
        hl.setSpacing(18)
        ht = QLabel("Distribution History")
        ht.setObjectName("wsTitle")
        hl.addWidget(ht)
        self.htbl = _RatioTable(
            ["#", "NO", "PERIOD", "NET PROFIT", "PAYED", "REMAINING", "REMARKS", "ACTION"],
            [0.04, 0.09, 0.20, 0.13, 0.12, 0.13, 0.29], 150)
        self.htbl.setStyleSheet(TABLE_STYLE)
        self.htbl.horizontalHeader().setFixedHeight(HEAD_H)
        self.htbl.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        for c_, al in enumerate((AL.AlignLeft, AL.AlignLeft, AL.AlignLeft, AL.AlignRight,
                                 AL.AlignRight, AL.AlignRight, AL.AlignLeft, AL.AlignHCenter)):
            self.htbl.horizontalHeaderItem(c_).setTextAlignment(al | AL.AlignVCenter)
        hl.addWidget(self.htbl)
        lay.addWidget(hcard)
        lay.addStretch(1)

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidget(content)
        outer.addWidget(scroll)

        self._set_period_label()
        self._add_row()
        self._add_row()

    def _stat_card(self, parent_layout, caption, value_color, bar_color) -> QLabel:
        card = QFrame()
        card.setObjectName("statCard")
        card.setStyleSheet(f"QFrame#statCard {{ border-left: 4px solid {bar_color}; }}")
        cl = QVBoxLayout(card)
        cl.setContentsMargins(16, 18, 16, 18)
        cl.setSpacing(4)
        cap = QLabel(caption)
        cap.setObjectName("statCap")
        cap.setAlignment(AL.AlignCenter)
        val = QLabel("Rs. 0.00")
        val.setAlignment(AL.AlignCenter)
        val.setStyleSheet(f"color: {value_color}; font-size: 19px; background: transparent;")
        cl.addWidget(cap)
        cl.addWidget(val)
        parent_layout.addWidget(card, 1)
        return val

    def _crumb_clicked(self, href: str):
        if href == "dash":
            win = self.window()
            if hasattr(win, "navigate_to"):
                win.navigate_to("dashboard")

    # ----------------------------------------------------------------- period
    def _range(self):
        s, e = _py(self.dt_start.date()), _py(self.dt_end.date())
        return (e, s) if e < s else (s, e)

    def _set_period_label(self):
        s, e = self._range()
        self.lbl_period.setText(f"&nbsp;&nbsp;(Period: <b>{_fmt_date(s)}</b> To <b>{_fmt_date(e)}</b>)")

    def _calculate(self, announce=False) -> bool:
        s, e = self._range()
        try:
            res = ProfitDistributionService.net_profit(s, e)
        except Exception as exc:
            _box(self, QMessageBox.Icon.Critical, "Profit Distribution", f"Unable to calculate.\n\n{exc}")
            return False
        self.net_profit = res["net"]
        self._set_period_label()
        self._recalc()
        return True

    def _reset(self):
        first, last = self._defaults()
        self.dt_start.setDate(_qd(first))
        self.dt_end.setDate(_qd(last))
        self._clear_worksheet()
        self._calculate()

    # --------------------------------------------------------------- worksheet
    def _style_total_row(self):
        i = self.tbl.rowCount() - 1
        self.tbl.setRowHeight(i, TOTAL_H)
        self.tbl.setSpan(i, 0, 1, 2)
        self.tbl.setItem(i, 0, _item("Total", AL.AlignHCenter, True, "#555555", TOTAL_BG))
        for c_ in range(1, 8):
            if c_ == 1:
                self.tbl.setItem(i, c_, _item("", AL.AlignLeft, False, None, TOTAL_BG))
            else:
                al = AL.AlignLeft if c_ in (2, 3) else AL.AlignRight
                self.tbl.setItem(i, c_, _item("", al, True, "#555555", TOTAL_BG))

    def _fit_height(self):
        n = len(self.rows)
        h = HEAD_H + n * ROW_H + TOTAL_H + 4
        self.tbl.setMinimumHeight(h)
        self.tbl.setMaximumHeight(h)
        self.tbl.fit()

    def _add_row(self):
        if len(self.rows) >= MAX_ROWS:
            _box(self, QMessageBox.Icon.Information, "Profit Distribution",
                 f"You can add up to {MAX_ROWS} partners.")
            return
        idx = len(self.rows)
        tb = self.tbl
        tb.insertRow(idx)
        tb.setRowHeight(idx, ROW_H)
        bg = ROW_ALT if idx % 2 else "#FFFFFF"
        tb.setItem(idx, 0, _item(str(idx + 1), AL.AlignHCenter, False, "#7A7F85", bg))
        for c_ in range(1, 8):
            tb.setItem(idx, c_, _item("", AL.AlignLeft, False, None, bg))

        combo = QComboBox()
        combo.setFixedHeight(40)
        combo.setCursor(Qt.CursorShape.PointingHandCursor)
        _light_combo_popup(combo)
        self._fill_combo(combo)
        share = _line_edit(align=AL.AlignHCenter)
        prev = _line_edit("0.00", AL.AlignRight, name="numIn", negative=True)
        prev.setText("0.00")
        profit = _line_edit("0.00", AL.AlignRight, readonly=True, name="roShare")
        profit.setText("0.00")
        paid = _line_edit()
        remain = _line_edit("0.00", AL.AlignRight, readonly=True, name="roRemain")
        remain.setText("0.00")

        tb.setCellWidget(idx, 1, _wrap(combo))
        tb.setCellWidget(idx, 2, _wrap(share))
        tb.setCellWidget(idx, 3, _wrap(prev))
        tb.setCellWidget(idx, 4, _wrap(profit))
        tb.setCellWidget(idx, 5, _wrap(paid))
        tb.setCellWidget(idx, 6, _wrap(remain))

        rec = {"combo": combo, "share": share, "prev": prev, "profit": profit,
               "paid": paid, "remain": remain, "del": None}
        self.rows.append(rec)
        if idx > 0:                                   # the first row cannot be removed
            btn = QToolButton()
            btn.setIcon(_icon("delete"))
            btn.setIconSize(QSize(18, 18))
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setToolTip("Remove this partner")
            btn.clicked.connect(lambda _=False, r=rec: self._remove_row(r))
            holder = _plain_widget(ROW_ALT if idx % 2 else "#FFFFFF")
            hl = QHBoxLayout(holder)
            hl.setContentsMargins(0, 0, 0, 0)
            hl.setAlignment(AL.AlignCenter)
            hl.addWidget(btn)
            tb.setCellWidget(idx, 7, holder)
            rec["del"] = holder

        combo.currentIndexChanged.connect(lambda _=0, r=rec: self._partner_changed(r))
        for w in (share, prev, paid):
            w.textChanged.connect(lambda _t="": self._recalc())
        self._fit_height()
        self._recalc()

    def _remove_row(self, rec):
        if rec not in self.rows:
            return
        i = self.rows.index(rec)
        if i == 0:
            return
        self.rows.pop(i)
        self.tbl.removeRow(i)
        for n in range(len(self.rows)):
            bg = ROW_ALT if n % 2 else "#FFFFFF"
            self.tbl.setItem(n, 0, _item(str(n + 1), AL.AlignHCenter, False, "#7A7F85", bg))
            for c_ in range(1, 8):
                self.tbl.setItem(n, c_, _item("", AL.AlignLeft, False, None, bg))
        self._fit_height()
        self._recalc()

    def _clear_worksheet(self):
        while len(self.rows) > 2:
            self._remove_row(self.rows[-1])
        for rec in self.rows:
            rec["combo"].setCurrentIndex(0)
            rec["share"].clear()
            rec["paid"].clear()
            rec["prev"].setText("0.00")
        self.ed_notes.clear()
        self._recalc()

    def _fill_combo(self, combo: QComboBox, keep=None):
        combo.blockSignals(True)
        combo.clear()
        combo.addItem("-- Select Shareholder / Partner --", None)
        for pid, name in self.partners:
            combo.addItem(name, pid)
        if keep is not None:
            i = combo.findData(keep)
            combo.setCurrentIndex(i if i >= 0 else 0)
        combo.blockSignals(False)

    def _load_partners(self):
        try:
            self.partners = ProfitDistributionService.partner_choices()
        except Exception as exc:
            self.partners = []
            _box(self, QMessageBox.Icon.Critical, "Profit Distribution",
                 f"Unable to load the partners.\n\n{exc}")
        for rec in self.rows:
            self._fill_combo(rec["combo"], rec["combo"].currentData())

    def _partner_changed(self, rec):
        pid = rec["combo"].currentData()
        if pid is not None:
            for other in self.rows:
                if other is not rec and other["combo"].currentData() == pid:
                    _box(self, QMessageBox.Icon.Warning, "Profit Distribution",
                         "This Shareholder / Partner is already in the list.")
                    rec["combo"].blockSignals(True)
                    rec["combo"].setCurrentIndex(0)
                    rec["combo"].blockSignals(False)
                    pid = None
                    break
        try:
            prev = ProfitDistributionService.previous_balance(pid) if pid is not None else 0
        except Exception:
            prev = 0
        rec["prev"].setText(_plain(prev))
        self._recalc()

    def _recalc(self):
        if self._busy:
            return
        self._busy = True
        try:
            tot_pct = tot_prev = tot_share = tot_paid = tot_rem = Decimal("0.00")
            for rec in self.rows:
                calc = ProfitDistributionService.calculate_line(
                    self.net_profit, _num(rec["share"].text()),
                    _num(rec["prev"].text()), _num(rec["paid"].text()))
                rec["profit"].setText(_plain(calc["profit_share"]))
                rec["remain"].setText(_plain(calc["remaining"]))
                tot_pct += _num(rec["share"].text())
                tot_prev += _num(rec["prev"].text())
                tot_share += calc["profit_share"]
                tot_paid += _num(rec["paid"].text())
                tot_rem += calc["remaining"]
            i = self.tbl.rowCount() - 1
            pct_color = "#E0533D" if tot_pct > 100 else "#555555"
            self.tbl.setItem(i, 2, _item(f"{tot_pct:.2f}%", AL.AlignLeft, True, pct_color, TOTAL_BG))
            for c_, v in ((3, tot_prev), (4, tot_share), (5, tot_paid), (6, tot_rem)):
                al = AL.AlignLeft if c_ == 3 else AL.AlignRight
                self.tbl.setItem(i, c_, _item(f"{v:,.2f}", al, True, "#555555", TOTAL_BG))
            self.val_net.setText(_rs(self.net_profit))
            self.val_paid.setText(_rs(tot_paid))
            self.val_unalloc.setText(_rs(self.net_profit - tot_share))
        finally:
            self._busy = False

    def _lines(self):
        out = []
        for rec in self.rows:
            out.append({"account_id": rec["combo"].currentData(),
                        "share_percent": _num(rec["share"].text()),
                        "previous_balance": _num(rec["prev"].text()),
                        "paid": _num(rec["paid"].text())})
        return out

    # -------------------------------------------------------------------- save
    def _save(self):
        if not self._calculate():
            return
        s, e = self._range()
        ok, msg, _id = ProfitDistributionService.save(
            s, e, self.net_profit, self.ed_notes.text(), self._lines())
        if not ok:
            _box(self, QMessageBox.Icon.Warning, "Profit Distribution", msg)
            return
        _box(self, QMessageBox.Icon.Information, "Profit Distribution",
             f"{msg}\nThe distribution has been recorded.")
        self._clear_worksheet()
        self._load_history()

    # ------------------------------------------------------------------- print
    def _preview(self, title_note, rows, totals, stats):
        try:
            from ui.print_report import preview_report
            preview_report(
                self,
                title="Profit Distribution",
                kicker="Accounts",
                headers=["S.#", "Shareholder / Partner", "Share (%)", "Previous Balance",
                         "Profit Share", "Payed", "Remaining"],
                rows=rows,
                stats=stats,
                right_cols=[2, 3, 4, 5, 6],
                total_row=["", "Total"] + totals,
                serial=False,
                landscape=False,
                note=title_note,
            )
        except Exception:
            import traceback
            _box(self, QMessageBox.Icon.Critical, "Print Error", traceback.format_exc())

    def _print_worksheet(self):
        if not self._calculate():
            return
        rows, n = [], 0
        t_pct = t_prev = t_share = t_paid = t_rem = Decimal("0.00")
        for rec in self.rows:
            pid = rec["combo"].currentData()
            if pid is None:
                continue
            n += 1
            pct, prev, paid = _num(rec["share"].text()), _num(rec["prev"].text()), _num(rec["paid"].text())
            calc = ProfitDistributionService.calculate_line(self.net_profit, pct, prev, paid)
            rows.append([str(n), rec["combo"].currentText(), f"{pct:.2f}%", _money(prev),
                         _money(calc["profit_share"]), _money(paid), _money(calc["remaining"])])
            t_pct += pct
            t_prev += prev
            t_share += calc["profit_share"]
            t_paid += paid
            t_rem += calc["remaining"]
        if not rows:
            _box(self, QMessageBox.Icon.Information, "Print",
                 "Please select at least one Shareholder / Partner to print.")
            return
        s, e = self._range()
        note = f"Period: {_fmt_date(s)} To {_fmt_date(e)}"
        if self.ed_notes.text().strip():
            note += f"  |  {self.ed_notes.text().strip()}"
        stats = [("TOTAL NET PROFIT (PERIOD)", _rs(self.net_profit)),
                 ("TOTAL AMOUNT PAYED", _rs(t_paid)),
                 ("REMAINING UNALLOCATED BALANCE", _rs(self.net_profit - t_share))]
        self._preview(note, rows,
                      [f"{t_pct:.2f}%", _money(t_prev), _money(t_share), _money(t_paid), _money(t_rem)],
                      stats)

    def _print_saved(self, dist_id: int):
        d = ProfitDistributionService.get(dist_id)
        if not d:
            _box(self, QMessageBox.Icon.Warning, "Print", "Record not found.")
            return
        rows = [[str(n), ln["title"], f"{ln['share_percent']:.2f}%", _money(ln["previous_balance"]),
                 _money(ln["profit_share"]), _money(ln["paid"]), _money(ln["remaining"])]
                for n, ln in enumerate(d["lines"], 1)]
        t = lambda k: sum((ln[k] for ln in d["lines"]), Decimal("0.00"))  # noqa: E731
        note = f"{d['number']}  |  Period: {_fmt_date(d['start'])} To {_fmt_date(d['end'])}"
        if d["remarks"]:
            note += f"  |  {d['remarks']}"
        stats = [("TOTAL NET PROFIT (PERIOD)", _rs(d["net_profit"])),
                 ("TOTAL AMOUNT PAYED", _rs(d["paid"])),
                 ("REMAINING UNALLOCATED BALANCE", _rs(d["net_profit"] - t("profit_share")))]
        self._preview(note, rows,
                      [f"{t('share_percent'):.2f}%", _money(t("previous_balance")),
                       _money(t("profit_share")), _money(t("paid")), _money(t("remaining"))],
                      stats)

    # ----------------------------------------------------------------- history
    def _load_history(self):
        try:
            self.history = ProfitDistributionService.history()
        except Exception as exc:
            self.history = []
            _box(self, QMessageBox.Icon.Critical, "Profit Distribution", f"Unable to load.\n\n{exc}")
        tb = self.htbl
        tb.clearSpans()
        tb.clearContents()
        tb.setRowCount(0)
        for n, r in enumerate(self.history, 1):
            i = tb.rowCount()
            tb.insertRow(i)
            tb.setRowHeight(i, 52)
            period = f"{_fmt_date(r['start'])} To {_fmt_date(r['end'])}"
            vals = [(str(n), AL.AlignLeft), (r["number"], AL.AlignLeft), (period, AL.AlignLeft),
                    (_money(r["net_profit"]), AL.AlignRight), (_money(r["paid"]), AL.AlignRight),
                    (_money(r["remaining"]), AL.AlignRight), (r["remarks"], AL.AlignLeft)]
            for c_, (txt, al) in enumerate(vals):
                tb.setItem(i, c_, _item(txt, al))
            holder = _plain_widget()
            hl = QHBoxLayout(holder)
            hl.setContentsMargins(0, 0, 0, 0)
            hl.setSpacing(4)
            hl.setAlignment(AL.AlignCenter)
            bp = QPushButton("Print")
            bp.setObjectName("rowPrint")
            bp.setCursor(Qt.CursorShape.PointingHandCursor)
            bp.clicked.connect(lambda _=False, d=r["id"]: self._print_saved(d))
            bd = QPushButton("Delete")
            bd.setObjectName("rowDelete")
            bd.setCursor(Qt.CursorShape.PointingHandCursor)
            bd.clicked.connect(lambda _=False, d=r["id"], no=r["number"]: self._delete_saved(d, no))
            hl.addWidget(bp)
            hl.addWidget(bd)
            tb.setCellWidget(i, 7, holder)
        if not self.history:
            tb.insertRow(0)
            tb.setRowHeight(0, 54)
            tb.setSpan(0, 0, 1, 8)
            tb.setItem(0, 0, _item("No distributions recorded yet", AL.AlignHCenter, False, "#888888"))
        h = HEAD_H + sum(tb.rowHeight(r) for r in range(tb.rowCount())) + 4
        tb.setMinimumHeight(h)
        tb.setMaximumHeight(h)
        tb.fit()

    def _delete_saved(self, dist_id: int, number: str):
        ans = _box(self, QMessageBox.Icon.Question, "Delete Distribution",
                   f"Delete {number}?\nThis cannot be undone.",
                   QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                   QMessageBox.StandardButton.No)
        if ans != QMessageBox.StandardButton.Yes:
            return
        ok, msg = ProfitDistributionService.delete(dist_id)
        if not ok:
            _box(self, QMessageBox.Icon.Warning, "Profit Distribution", msg)
        self._load_history()

    # -------------------------------------------------------------------- data
    def showEvent(self, event):
        super().showEvent(event)
        if self._first:                     # later visits are refreshed by the main window
            self._first = False
            QTimer.singleShot(0, self.refresh_data)

    def refresh_data(self):
        self._first = False
        self._load_partners()
        self._calculate()
        self._load_history()
        self._fit_height()
