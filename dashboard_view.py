"""
Dashboard for MA PLASTIC ERP - layout follows the approved screenshot.

  1. Header        : "Dashboard" + date
  2. Key figures   : net position, receivables, payables, cash
  3. Modules       : Accounts, Purchase, Sale, Inventory with live figures + "Open Module"

Read-only. The page scrolls when the window is small.
"""
import logging
import os
from datetime import date, datetime
from typing import Dict, List, Optional, Tuple

from PySide6.QtCore import QPointF, QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QFontDatabase, QIcon, QPainter, QPen, QPixmap
from PySide6.QtWidgets import (
    QFrame, QGraphicsDropShadowEffect, QGridLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea,
    QSizePolicy, QVBoxLayout, QWidget,
)

from config.settings import settings
from services.dashboard_finance_service import DashboardFinanceService
from utils.session import session_manager

logger = logging.getLogger(__name__)

# Dashboard typography: Inter if available (drop Inter .ttf files into assets/fonts),
# otherwise Segoe UI Variable / Segoe UI. Falls back automatically, nothing breaks.
FAMILIES = ["Inter", "Segoe UI Variable Display", "Segoe UI Variable Text", "Segoe UI",
            "Helvetica Neue", "Arial"]
_fonts_loaded = False


def _load_fonts():
    """Register any .ttf/.otf found in <project>/assets/fonts (e.g. Inter)."""
    global _fonts_loaded
    if _fonts_loaded:
        return
    _fonts_loaded = True
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    folder = os.path.join(root, "assets", "fonts")
    if os.path.isdir(folder):
        for name in os.listdir(folder):
            if name.lower().endswith((".ttf", ".otf")):
                QFontDatabase.addApplicationFont(os.path.join(folder, name))


_FAM = None


def _family() -> str:
    """First installed family of FAMILIES (resolved once, after QApplication exists)."""
    global _FAM
    if _FAM is None:
        _load_fonts()
        names = set(QFontDatabase.families())
        _FAM = next((f for f in FAMILIES if f in names), "Segoe UI")
    return _FAM


def _font_css(px: int, weight: int = 400) -> str:
    return f"font-family: '{_family()}'; font-size: {px}px; font-weight: {weight};"


def _font(px: int, weight: int = 400, spacing: float = 0.0) -> QFont:
    f = QFont(_family())
    f.setPixelSize(px)
    if spacing:
        f.setLetterSpacing(QFont.AbsoluteSpacing, spacing)
    return f


def _shadow(widget: QWidget, blur: int = 22, alpha: int = 22, dy: int = 3):
    fx = QGraphicsDropShadowEffect(widget)
    fx.setBlurRadius(blur)
    fx.setOffset(0, dy)
    fx.setColor(QColor(15, 23, 42, alpha))
    widget.setGraphicsEffect(fx)


BG = "#F1F5F4"
CARD_BG = "#FFFFFF"
BORDER = "#E6EBEF"
TEXT = "#0F172A"
MUTED = "#64748B"
GREEN = "#0F8A5F"
HERO = "#0B5D43"
NEG = "#9F1239"

def fmt(value: Optional[float]) -> str:
    if value is None:
        return "–"
    return f"{int(round(value)):,}"


def _label(text: str, px: int, color: str, bold: bool = False,
           weight=None, spacing: float = 0.0) -> QLabel:
    w = weight if weight is not None else (700 if bold else 400)
    lbl = QLabel(text)
    lbl.setFont(_font(px, w, spacing))  # keeps the letter spacing
    lbl.setStyleSheet(f"{_font_css(px, w)} color: {color}; background: transparent; border: none;")
    return lbl


# ----------------------------------------------------------------------- icons
def _draw_icon(p: QPainter, kind: str):
    """Simple line icons on a 24 x 24 grid."""
    L = lambda a, b, c, d: p.drawLine(QPointF(a, b), QPointF(c, d))
    if kind == "scale":
        L(12, 4, 12, 19); L(7, 19, 17, 19); L(5, 7, 19, 7)
        L(5, 7, 2.5, 13); L(5, 7, 7.5, 13); L(19, 7, 16.5, 13); L(19, 7, 21.5, 13)
        p.drawArc(QRectF(2.5, 11, 5, 4), 180 * 16, 180 * 16)
        p.drawArc(QRectF(16.5, 11, 5, 4), 180 * 16, 180 * 16)
    elif kind == "clock":
        p.drawEllipse(QRectF(4, 4, 16, 16)); L(12, 8, 12, 12); L(12, 12, 15, 14)
    elif kind == "bars":
        L(4, 20, 20, 20)
        p.drawRoundedRect(QRectF(6, 11, 3, 9), 1, 1)
        p.drawRoundedRect(QRectF(10.5, 6, 3, 14), 1, 1)
        p.drawRoundedRect(QRectF(15, 13, 3, 7), 1, 1)
    elif kind == "bank":
        L(3, 9, 12, 4); L(12, 4, 21, 9); L(3, 9, 21, 9)
        L(6, 11, 6, 17); L(10, 11, 10, 17); L(14, 11, 14, 17); L(18, 11, 18, 17)
        L(4, 20, 20, 20)
    elif kind == "trend":
        L(4, 17, 9, 12); L(9, 12, 13, 15); L(13, 15, 20, 7)
        L(16, 7, 20, 7); L(20, 7, 20, 11); L(4, 20, 20, 20)
    elif kind == "calc":
        p.drawRoundedRect(QRectF(5, 3, 14, 18), 2, 2)
        p.drawRect(QRectF(8, 6, 8, 3))
        for x in (9, 12, 15):
            for y in (13, 17):
                p.drawPoint(QPointF(x, y))
    elif kind == "box":
        pts = [(12, 3), (20, 7.5), (20, 16.5), (12, 21), (4, 16.5), (4, 7.5), (12, 3)]
        for (a, b), (c, d) in zip(pts, pts[1:]):
            L(a, b, c, d)
        L(4, 7.5, 12, 12); L(12, 12, 20, 7.5); L(12, 12, 12, 21)
    elif kind == "plus":
        L(12, 6, 12, 18); L(6, 12, 18, 12)
    elif kind == "receipt":
        p.drawRoundedRect(QRectF(6, 3, 12, 18), 2, 2)
        L(9, 8, 15, 8); L(9, 12, 15, 12); L(9, 16, 13, 16)
    elif kind == "coin":
        p.drawEllipse(QRectF(4, 4, 16, 16)); p.drawEllipse(QRectF(8, 8, 8, 8))
    elif kind == "book":
        p.drawRoundedRect(QRectF(5, 4, 14, 16), 2, 2); L(9, 4, 9, 20)
    elif kind == "report":
        p.drawRoundedRect(QRectF(5, 3, 14, 18), 2, 2)
        L(9, 17, 9, 13); L(12, 17, 12, 9); L(15, 17, 15, 12)


def _paint_icon(p: QPainter, kind: str, color: str, size: float):
    p.setRenderHint(QPainter.Antialiasing)
    p.save()
    pen = QPen(QColor(color))
    pen.setWidthF(1.7)
    pen.setCapStyle(Qt.RoundCap)
    pen.setJoinStyle(Qt.RoundJoin)
    p.setPen(pen)
    p.setBrush(Qt.NoBrush)
    p.scale(size / 24.0, size / 24.0)
    _draw_icon(p, kind)
    p.restore()


def make_icon(kind: str, color: str, size: int = 16) -> QIcon:
    pm = QPixmap(size * 2, size * 2)
    pm.setDevicePixelRatio(2.0)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    _paint_icon(p, kind, color, size)
    p.end()
    return QIcon(pm)


class IconWidget(QWidget):
    def __init__(self, kind: str, color: str, size: int = 22, bg: Optional[str] = None,
                 box: Optional[int] = None, parent=None):
        super().__init__(parent)
        self._kind, self._color, self._size, self._bg = kind, color, size, bg
        side = box or size
        self.setFixedSize(side, side)

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        if self._bg:
            p.setPen(Qt.NoPen)
            p.setBrush(QColor(self._bg))
            p.drawRoundedRect(QRectF(0, 0, self.width(), self.height()), 10, 10)
        p.translate((self.width() - self._size) / 2, (self.height() - self._size) / 2)
        _paint_icon(p, self._kind, self._color, self._size)


# --------------------------------------------------------------------- widgets
class StatCard(QFrame):
    """One key figure: caption + tinted icon on top, big number, note at the bottom."""

    def __init__(self, caption: str, note: str, icon: str, tint: str, icon_color: str,
                 primary: bool = False, parent=None):
        super().__init__(parent)
        bg, cap, val, sub = ((HERO, "#D6EEE4", "#FFFFFF", "#D6EEE4") if primary
                             else (CARD_BG, "#475569", TEXT, MUTED))
        self._sub = sub
        border = HERO if primary else BORDER
        self.setObjectName("statCard")
        self.setMinimumHeight(112)
        self.setMaximumHeight(150)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        fill = ("qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #0E7455, stop:1 #084A36)"
                if primary else bg)
        self.setStyleSheet(
            f"QFrame#statCard {{ background: {fill}; border: 1px solid {border}; border-radius: 16px; }}"
            " QFrame#statCard QLabel { background: transparent; border: none; }")
        _shadow(self, 20, 34 if primary else 18)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(18, 14, 18, 14)
        lay.setSpacing(0)

        top = QHBoxLayout()
        top.setSpacing(8)
        top.addWidget(_label(caption.upper(), 11, cap, weight=700, spacing=0.8))
        top.addStretch(1)
        if primary:
            top.addWidget(IconWidget(icon, "#FFFFFF", 18, bg=QColor(255, 255, 255, 40), box=32))
        else:
            top.addWidget(IconWidget(icon, icon_color, 18, bg=tint, box=32))
        lay.addLayout(top)
        lay.addStretch(1)

        self.value = _label("0", 32, val, weight=800, spacing=-0.6)
        lay.addWidget(self.value)
        lay.addSpacing(2)
        self.note = _label(note, 12, sub, weight=600)
        lay.addWidget(self.note)

    def set_value(self, text: str, note: Optional[str] = None, note_color: Optional[str] = None):
        self.value.setText(text)
        if note is not None:
            self.note.setText(note)
        color = note_color or self._sub
        self.note.setStyleSheet(
            f"{_font_css(12, 600)} color: {color}; background: transparent; border: none;")


# (label, key in the figures dict, optional small text under the label)
Metric = Tuple[str, str, Optional[str]]


class ModuleCard(QFrame):
    """One module with its live figures. Click opens the module."""

    clicked = Signal(str)

    def __init__(self, title: str, color: str, tint: str, icon: str, open_key: str,
                 metrics: List[Metric], parent=None):
        super().__init__(parent)
        self._key = open_key
        self._values: Dict[str, QLabel] = {}
        self.setObjectName("modCard")
        self.setCursor(Qt.PointingHandCursor)
        self.setMinimumHeight(176)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setStyleSheet(
            f"QFrame#modCard {{ background-color: {CARD_BG}; border: 1px solid {BORDER};"
            " border-radius: 14px; }"
            f" QFrame#modCard:hover {{ border: 1px solid {color}; }}"
            " QFrame#modCard QLabel { background: transparent; border: none; }")
        _shadow(self, 20, 16)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 18, 20, 16)
        lay.setSpacing(0)

        head = QHBoxLayout()
        head.setSpacing(8)
        dot = QLabel()
        dot.setFixedSize(8, 8)
        dot.setStyleSheet(f"background-color: {color}; border-radius: 4px;")
        head.addWidget(dot)
        head.addWidget(_label(title, 17, TEXT, weight=800, spacing=-0.2))
        head.addStretch(1)
        head.addWidget(IconWidget(icon, color, 18, bg=tint, box=34))
        lay.addLayout(head)
        lay.addSpacing(10)

        accent = QFrame()
        accent.setFixedHeight(3)
        accent.setStyleSheet(f"background-color: {color}; border: none; border-radius: 1px;")
        lay.addWidget(accent)

        for i, (name, key, sub) in enumerate(metrics):
            if i:
                line = QFrame()
                line.setFixedHeight(1)
                line.setStyleSheet(f"background-color: {BORDER}; border: none;")
                lay.addWidget(line)
            row = QHBoxLayout()
            row.setContentsMargins(0, 8, 0, 8)
            row.setSpacing(14)
            left = QVBoxLayout()
            left.setSpacing(1)
            left.addStretch(1)
            left.addWidget(_label(name, 13, "#334155", weight=600))
            if sub:
                left.addWidget(_label(sub, 11, "#94A3B8", weight=500))
            left.addStretch(1)
            row.addLayout(left)
            row.addStretch(1)
            val = _label("–", 17, TEXT, weight=800)
            row.addWidget(val, 0, Qt.AlignVCenter)
            self._values[key] = val
            lay.addLayout(row, 1)

        foot = QFrame()
        foot.setFixedHeight(1)
        foot.setStyleSheet(f"background-color: {BORDER}; border: none;")
        lay.addWidget(foot)
        lay.addSpacing(8)
        lay.addWidget(_label("Open Module  →", 13, color, weight=800, spacing=0.2))

    def set_values(self, values: Dict[str, str]):
        for key, text in values.items():
            if key in self._values:
                self._values[key].setText(text)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self.rect().contains(event.position().toPoint()):
            self.clicked.emit(self._key)
        super().mouseReleaseEvent(event)



# ----------------------------------------------------------------------- footer
def _find_logo() -> Optional[str]:
    """assets/logo.png (or .jpg/.jpeg/.svg) in the project folder, if present."""
    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    for name in ("logo.png", "logo.jpg", "logo.jpeg", "logo.webp", "logo.svg"):
        path = os.path.join(root, "assets", name)
        if os.path.isfile(path):
            return path
    return None


def _load_company() -> Dict[str, str]:
    """Company details of the logged-in user. Never raises."""
    info = {"name": session_manager.company_name or settings.ORGANIZATION,
            "address": "", "phone": "", "email": "", "currency": ""}
    try:
        from database.connection import session_scope
        from models.company import Company
        cid = session_manager.company_id
        with session_scope() as s:
            c = s.query(Company).filter_by(id=cid).first() if cid else s.query(Company).first()
            if c:
                info.update(name=c.name or info["name"], address=c.address or "",
                            phone=c.phone or "", email=c.email or "",
                            currency=c.currency or "")
    except Exception:
        logger.exception("Company details could not be loaded")
    return info


class CompanyFooter(QFrame):
    """Bottom of the dashboard: logo + company details + app / user info."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("companyFooter")
        self.setStyleSheet(
            f"QFrame#companyFooter {{ background-color: {CARD_BG}; border: 1px solid {BORDER};"
            " border-radius: 16px; }"
            " QFrame#companyFooter QLabel { background: transparent; border: none; }")
        _shadow(self, 20, 14)
        self._lay = QHBoxLayout(self)
        self._lay.setContentsMargins(26, 22, 26, 22)
        self._lay.setSpacing(22)
        self.reload()

    def _clear(self):
        while self._lay.count():
            item = self._lay.takeAt(0)
            w = item.widget()
            if w:
                w.deleteLater()

    def _detail(self, caption: str, text: str) -> QWidget:
        box = QWidget()
        v = QVBoxLayout(box)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(2)
        v.addWidget(_label(caption.upper(), 10, MUTED, weight=700, spacing=0.8))
        val = _label(text or "–", 13, TEXT, weight=600)
        val.setWordWrap(True)
        v.addWidget(val)
        return box

    def reload(self):
        self._clear()
        c = _load_company()

        # logo (image if assets/logo.* exists, otherwise a letter badge)
        logo = QLabel()
        logo.setFixedSize(84, 84)
        logo.setAlignment(Qt.AlignCenter)
        path = _find_logo()
        pm = QPixmap(path) if path else QPixmap()
        if not pm.isNull():
            logo.setPixmap(pm.scaled(84, 84, Qt.KeepAspectRatio, Qt.SmoothTransformation))
            logo.setStyleSheet(f"background: #FFFFFF; border: 1px solid {BORDER};"
                               " border-radius: 14px; padding: 4px;")
        else:
            logo.setText((c["name"] or "M").strip()[:1].upper())
            logo.setFont(_font(36, 800))
            logo.setStyleSheet(f"{_font_css(36, 800)} color: #FFFFFF; background-color: {HERO};"
                               " border-radius: 18px;")
        self._lay.addWidget(logo, 0, Qt.AlignTop)

        # name + tagline
        ident = QVBoxLayout()
        ident.setSpacing(3)
        ident.addWidget(_label(c["name"], 20, TEXT, weight=800, spacing=-0.3))
        ident.addWidget(_label(f"{settings.APP_NAME}  ·  v{settings.APP_VERSION}", 12, MUTED,
                               weight=500))
        user = session_manager.user_name
        if user:
            ident.addSpacing(6)
            ident.addWidget(_label(f"Logged in as {user}  ({session_manager.user_role})", 12,
                                   GREEN, weight=700))
        ident.addStretch(1)
        self._lay.addLayout(ident, 3)

        # details grid
        grid = QGridLayout()
        grid.setHorizontalSpacing(30)
        grid.setVerticalSpacing(14)
        grid.addWidget(self._detail("Address", c["address"]), 0, 0)
        grid.addWidget(self._detail("Phone", c["phone"]), 0, 1)
        grid.addWidget(self._detail("Email", c["email"]), 1, 0)
        grid.addWidget(self._detail("Currency", c["currency"]), 1, 1)
        grid.setColumnStretch(0, 3)
        grid.setColumnStretch(1, 2)
        self._lay.addLayout(grid, 4)

# ------------------------------------------------------------------------ view
class DashboardView(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        _load_fonts()
        self.setObjectName("dashRoot")
        self.setAttribute(Qt.WA_StyledBackground, True)
        self.setStyleSheet(f"QWidget#dashRoot {{ background-color: {BG}; }}")
        self._setup_ui()
        self.refresh_data()

    def _setup_ui(self):
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll.setStyleSheet(
            "QScrollArea { background: transparent; border: none; }"
            " QScrollBar:vertical { width: 10px; background: transparent; }"
            " QScrollBar::handle:vertical { background: #CBD5E1; border-radius: 5px; min-height: 30px; }"
            " QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0; }")
        outer.addWidget(scroll)

        content = QWidget()
        content.setObjectName("dashContent")
        content.setStyleSheet(f"QWidget#dashContent {{ background-color: {BG}; }}")
        scroll.setWidget(content)
        root = QVBoxLayout(content)
        root.setContentsMargins(26, 22, 26, 26)
        root.setSpacing(20)

        today = date.today().strftime("%A, %d %B %Y")

        # ---- header: title block left, date chip right
        head = QHBoxLayout()
        left = QVBoxLayout()
        left.setSpacing(2)
        left.addWidget(_label("Dashboard", 30, TEXT, weight=800, spacing=-0.7))
        left.addWidget(_label("Overview of accounts, purchase, sale and inventory", 13, MUTED,
                              weight=500))
        head.addLayout(left)
        head.addStretch(1)
        chip = QLabel("📅  " + today)
        chip.setStyleSheet(
            f"{_font_css(13, 700)} color: #1E293B; background-color: #FFFFFF;"
            f" border: 1px solid {BORDER}; border-radius: 12px; padding: 7px 14px;")
        head.addWidget(chip, 0, Qt.AlignTop)
        root.addLayout(head)

        # ---- 1. key figures
        kpis = QHBoxLayout()
        kpis.setSpacing(12)
        self.kpi: Dict[str, StatCard] = {}
        for key, caption, note, icon, tint, icol, primary in (
                ("net", "Net Position", "Receivables + Cash − Payables", "scale", "", "", True),
                ("receivables", "Receivables", "Total from customers", "clock", "#FFF1D6", "#D98A12", False),
                ("payables", "Payables", "Total to suppliers", "bars", "#E3EBFA", "#4F73C9", False),
                ("cash", "Cash", "Cash & bank balance", "bank", "#E2F5EC", "#0F8A5F", False)):
            card = StatCard(caption, note, icon, tint, icol, primary)
            self.kpi[key] = card
            kpis.addWidget(card, 1)
        root.addLayout(kpis, 2)

        # ---- 2. modules
        mods = QVBoxLayout()
        mods.setSpacing(8)
        mh = QHBoxLayout()
        mh.addWidget(_label("Modules", 16, TEXT, weight=800, spacing=-0.1))
        mh.addStretch(1)
        self.updated_lbl = _label("", 12, MUTED, weight=600)
        mh.addWidget(self.updated_lbl)
        mods.addLayout(mh)
        self.mod_cards: Dict[str, ModuleCard] = {}
        specs = [
            ("accounts", "Accounts", "#9B59B6", "#F1E8FB", "calc", "accounts_ledger", [
                ("Total Accounts", "accounts", None),
                ("Vouchers This Month", "vouchers", None),
                ("Account Vouchers", "vouchers_total", None)]),
            ("purchase", "Purchase", "#5B7FD1", "#E3EBFA", "bars", "purchase_invoice", [
                ("Total Purchases", "count", None),
                ("Total Suppliers", "suppliers", None),
                ("Payable Due", "due", "Outstanding to suppliers")]),
            ("sale", "Sale", "#0F8A5F", "#E2F5EC", "trend", "sale_invoice", [
                ("Invoices This Month", "invoices", None),
                ("Customers", "customers", None),
                ("Receivable Due", "due", "Outstanding from customers")]),
            ("inventory", "Inventory", "#D08A2E", "#FBEFDC", "box", "stock_report", [
                ("Total Items", "items", None),
                ("Stock Value (Cost)", "value", None),
                ("Low Stock Items", "low", None)]),
        ]
        grid = QGridLayout()
        grid.setHorizontalSpacing(12)
        for i, (key, title, color, tint, icon, open_key, metrics) in enumerate(specs):
            card = ModuleCard(title, color, tint, icon, open_key, metrics)
            card.clicked.connect(self._go)
            self.mod_cards[key] = card
            grid.addWidget(card, 0, i)
            grid.setColumnStretch(i, 1)
        mods.addLayout(grid, 1)
        root.addLayout(mods, 5)

        # ---- 3. company footer (logo + details) at the very bottom, reached by scrolling
        self.footer = CompanyFooter()
        root.addWidget(self.footer)
        copy = _label(f"© {date.today().year} {settings.ORGANIZATION}. All rights reserved.",
                      11, "#94A3B8", weight=500)
        copy.setAlignment(Qt.AlignCenter)
        root.addWidget(copy)

    # -- behaviour -----------------------------------------------------------
    def _go(self, key: str):
        win = self.window()
        if hasattr(win, "navigate_to"):
            win.navigate_to(key)

    def refresh_data(self):
        try:
            m = DashboardFinanceService.get_metrics()
        except Exception:
            logger.exception("Dashboard data could not be loaded")
            m = {"receivables": 0, "payables": 0, "cash": 0, "net": 0, "modules": {}}

        self.kpi["net"].set_value(fmt(m["net"]))
        self.kpi["receivables"].set_value(fmt(m["receivables"]))
        self.kpi["payables"].set_value(fmt(m["payables"]))
        self.kpi["cash"].set_value(fmt(m["cash"]))

        if hasattr(self, "footer"):
            self.footer.reload()
        self.updated_lbl.setText("Updated " + datetime.now().strftime("%I:%M %p").lstrip("0"))
        mods = m.get("modules") or {}
        for key, card in self.mod_cards.items():
            data = mods.get(key) or {}
            card.set_values({k: fmt(v) for k, v in data.items()})
