"""
Shared building blocks for the Brands, Item Registration and Opening
Stock screens. Matches the Supplier screen look (cards, stat tiles,
filter bar, striped table).
"""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QAbstractItemView, QFrame, QGridLayout, QHBoxLayout, QHeaderView,
    QLabel, QMessageBox, QPushButton, QTableWidget, QTableWidgetItem,
    QVBoxLayout, QWidget,
)



class Theme:
    """Light mint palette that matches the sidebar and the Category / Unit screens."""
    PRIMARY = "#0F8A5F"
    PRIMARY_DARK = "#0B6E4C"
    PRIMARY_LIGHT = "#0F8A5F"
    BG_WINDOW = "#EEF6F2"
    BG_CARD = "#FFFFFF"
    BORDER = "#D9E9E2"
    TEXT_PRIMARY = "#10231C"
    TEXT_SECONDARY = "#4B6358"
    TEXT_DISABLED = "#9CA3AF"
    SUCCESS = "#0F8A5F"
    DANGER = "#B91C1C"


MASTER_STYLE = """
QWidget#masterRoot, QDialog#masterRoot { background-color: #EEF6F2; }
QWidget#masterRoot QLabel, QDialog#masterRoot QLabel { background: transparent; color: #10231C; }
QLineEdit, QComboBox, QDateEdit, QSpinBox, QDoubleSpinBox, QPlainTextEdit {
    background: #FFFFFF; color: #10231C; border: 1px solid #D9E9E2;
    border-radius: 8px; padding: 6px 10px; font-size: 13px;
    selection-background-color: #D1F0E3; selection-color: #064E3B; }
QLineEdit:focus, QComboBox:focus, QDateEdit:focus, QSpinBox:focus,
QDoubleSpinBox:focus, QPlainTextEdit:focus { border: 1px solid #0F8A5F; }
QComboBox QAbstractItemView { background: #FFFFFF; color: #10231C;
    selection-background-color: #E6F6EF; selection-color: #0F8A5F; }
QTableWidget { background: #FFFFFF; alternate-background-color: #F6FBF8;
    color: #10231C; border: 1px solid #D9E9E2; border-radius: 10px;
    gridline-color: #E8F1ED; font-size: 13px;
    selection-background-color: #D1F0E3; selection-color: #064E3B; }
QHeaderView::section { background: #FFFFFF; color: #4B6358; font-weight: 700;
    font-size: 11px; padding: 10px 8px; border: none;
    border-bottom: 1px solid #D9E9E2; }
QPushButton { background: #FFFFFF; color: #10231C; border: 1px solid #D9E9E2;
    border-radius: 8px; padding: 8px 16px; font-weight: 600; }
QPushButton:hover { background: #E6F6EF; }
QMessageBox, QInputDialog { background-color: #FFFFFF; }
QMessageBox QLabel, QInputDialog QLabel { background: transparent; color: #10231C; }
QMessageBox QPushButton, QInputDialog QPushButton { min-width: 70px; padding: 7px 22px; }
"""


def card_style(name: str = "card") -> str:
    return f"""
        QFrame#{name} {{
            background-color: {Theme.BG_CARD};
            border: 1px solid {Theme.BORDER};
            border-radius: 9px;
        }}
    """


def make_card(name: str = "card") -> QFrame:
    frame = QFrame()
    frame.setObjectName(name)
    frame.setStyleSheet(card_style(name))
    return frame


def style_primary(btn: QPushButton):
    btn.setCursor(Qt.PointingHandCursor)
    btn.setStyleSheet(f"""
        QPushButton {{
            background-color: {Theme.PRIMARY}; color: #FFFFFF;
            border: none; border-radius: 6px;
            padding: 8px 18px; font-weight: 700;
        }}
        QPushButton:hover {{ background-color: {Theme.PRIMARY_DARK}; }}
        QPushButton:disabled {{
            background-color: {Theme.BORDER}; color: {Theme.TEXT_DISABLED};
        }}
    """)


def style_danger(btn: QPushButton):
    btn.setCursor(Qt.PointingHandCursor)
    btn.setStyleSheet(f"""
        QPushButton {{
            background-color: transparent; color: {Theme.DANGER};
            border: 1px solid {Theme.DANGER}; border-radius: 6px;
            padding: 8px 14px; font-weight: 600;
        }}
        QPushButton:hover {{ background-color: {Theme.DANGER}; color: #FFFFFF; }}
    """)


def labeled(text: str, widget: QWidget, required: bool = False) -> QVBoxLayout:
    """Small caption above a form field."""
    box = QVBoxLayout()
    box.setSpacing(5)
    lbl = QLabel(text + (" *" if required else ""))
    lbl.setStyleSheet(
        f"color: {Theme.TEXT_SECONDARY}; font-size: 12px; font-weight: 600;"
    )
    box.addWidget(lbl)
    box.addWidget(widget)
    return box


def table_item(text, align=None, color=None, user_id=None) -> QTableWidgetItem:
    item = QTableWidgetItem(str(text))
    if align:
        item.setTextAlignment(align | Qt.AlignmentFlag.AlignVCenter)
    if color:
        from PySide6.QtGui import QColor
        item.setForeground(QColor(color))
    if user_id is not None:
        item.setData(Qt.ItemDataRole.UserRole, user_id)
    return item


class MasterListView(QWidget):
    """
    Base list screen: heading + stat cards + filter bar + table + actions.
    Subclasses set the class attributes and implement the hooks below.
    """

    TITLE = ""
    SUBTITLE = ""
    ADD_TEXT = "+ Add"
    NOUN = "record"
    TABLE_TITLE = "Records"
    STATS = []                  # list of stat card captions
    HEADERS = []                # table column headers (first = ID)
    STRETCH_COLS = []           # columns that stretch
    RIGHT_COLS = []             # right aligned columns
    STATUS_COL = None           # column coloured Active / Inactive
    PRINT_ENABLED = False       # True -> Preview + Print buttons in the header

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("masterRoot")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setStyleSheet(MASTER_STYLE)
        self.records = []
        self._build()
        self.reload()

    # ----- hooks --------------------------------------------------------
    def add_filters(self, layout: QHBoxLayout):
        pass

    def fetch(self):
        raise NotImplementedError

    def row_values(self, rec) -> list:
        raise NotImplementedError

    def stat_values(self, records) -> list:
        return []

    def add_record(self):
        raise NotImplementedError

    def edit_record(self, record_id):
        raise NotImplementedError

    def delete_record(self, record_id):
        raise NotImplementedError

    # ----- layout -------------------------------------------------------
    def _build(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(22, 20, 22, 20)
        root.setSpacing(16)

        head = QHBoxLayout()
        titles = QVBoxLayout()
        t = QLabel(self.TITLE)
        t.setStyleSheet(
            f"font-size: 23px; font-weight: 700; color: {Theme.TEXT_PRIMARY};"
        )
        s = QLabel(self.SUBTITLE)
        s.setStyleSheet(f"font-size: 12px; color: {Theme.TEXT_SECONDARY};")
        titles.addWidget(t)
        titles.addWidget(s)
        head.addLayout(titles)
        head.addStretch()

        if self.PRINT_ENABLED:
            self.btn_preview = QPushButton("Preview")
            self.btn_preview.setMinimumHeight(38)
            self.btn_preview.setCursor(Qt.CursorShape.PointingHandCursor)
            self.btn_preview.setToolTip("See how the printed slip will look")
            self.btn_preview.clicked.connect(self._on_preview)
            head.addWidget(self.btn_preview)

            self.btn_print = QPushButton("Print")
            self.btn_print.setMinimumHeight(38)
            self.btn_print.setCursor(Qt.CursorShape.PointingHandCursor)
            self.btn_print.setToolTip("Print the records shown")
            self.btn_print.setStyleSheet(
                f"QPushButton {{ color: {Theme.PRIMARY}; border: 1px solid {Theme.PRIMARY}; }}"
                "QPushButton:hover { background: #E6F6EF; }"
            )
            self.btn_print.clicked.connect(self._on_print)
            head.addWidget(self.btn_print)

        self.btn_add = QPushButton(self.ADD_TEXT)
        self.btn_add.setMinimumHeight(38)
        style_primary(self.btn_add)
        self.btn_add.clicked.connect(self._on_add)
        head.addWidget(self.btn_add)
        root.addLayout(head)

        # stat cards
        grid = QGridLayout()
        grid.setSpacing(12)
        self.stat_labels = []
        for i, caption in enumerate(self.STATS):
            card = make_card("stat")
            lay = QVBoxLayout(card)
            lay.setContentsMargins(14, 12, 14, 12)
            lay.setSpacing(6)
            c = QLabel(caption)
            c.setStyleSheet(
                f"color: {Theme.TEXT_SECONDARY}; font-size: 10px; "
                "font-weight: 700; letter-spacing: 0.5px;"
            )
            v = QLabel("0")
            v.setStyleSheet(
                f"color: {Theme.TEXT_PRIMARY}; font-size: 22px; font-weight: 700;"
            )
            lay.addWidget(c)
            lay.addWidget(v)
            grid.addWidget(card, 0, i)
            self.stat_labels.append(v)
        root.addLayout(grid)

        # filter bar
        filt = make_card("filters")
        fl = QHBoxLayout(filt)
        fl.setContentsMargins(12, 10, 12, 10)
        fl.setSpacing(10)
        self.add_filters(fl)
        self.btn_refresh = QPushButton("Refresh")
        self.btn_refresh.setMinimumHeight(36)
        self.btn_refresh.clicked.connect(self.reload)
        fl.addWidget(self.btn_refresh)
        root.addWidget(filt)

        # table card
        tcard = make_card("tablecard")
        tl = QVBoxLayout(tcard)
        tl.setContentsMargins(12, 12, 12, 12)
        tl.setSpacing(10)

        th = QHBoxLayout()
        tt = QLabel(self.TABLE_TITLE)
        tt.setStyleSheet(
            f"font-size: 15px; font-weight: 700; color: {Theme.TEXT_PRIMARY};"
        )
        th.addWidget(tt)
        th.addStretch()
        self.lbl_count = QLabel("")
        self.lbl_count.setStyleSheet(
            f"color: {Theme.TEXT_SECONDARY}; font-size: 12px;"
        )
        th.addWidget(self.lbl_count)
        tl.addLayout(th)

        self.table = QTableWidget()
        self.table.setColumnCount(len(self.HEADERS))
        self.table.setHorizontalHeaderLabels(self.HEADERS)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setSortingEnabled(True)
        self.table.setMinimumHeight(300)
        hdr = self.table.horizontalHeader()
        hdr.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        for col in self.STRETCH_COLS:
            hdr.setSectionResizeMode(col, QHeaderView.ResizeMode.Stretch)
        self.table.doubleClicked.connect(self._on_edit)
        tl.addWidget(self.table)

        actions = QHBoxLayout()
        actions.setSpacing(10)
        self.btn_edit = QPushButton("Edit Selected")
        self.btn_edit.setMinimumHeight(36)
        self.btn_edit.clicked.connect(self._on_edit)
        actions.addWidget(self.btn_edit)
        self.btn_delete = QPushButton("Delete")
        self.btn_delete.setMinimumHeight(36)
        style_danger(self.btn_delete)
        self.btn_delete.clicked.connect(self._on_delete)
        actions.addWidget(self.btn_delete)
        actions.addStretch()
        tl.addLayout(actions)
        root.addWidget(tcard, 1)

    # ----- behaviour ----------------------------------------------------
    def refresh_data(self):
        self.reload()

    def reload(self, *args):
        try:
            self.records = self.fetch()
            for lbl, val in zip(self.stat_labels, self.stat_values(self.records)):
                lbl.setText(str(val))
            self._fill()
        except Exception as exc:
            QMessageBox.critical(
                self, f"{self.TITLE} Loading Error",
                f"Unable to load {self.NOUN}s.\n\n{exc}",
            )

    def _fill(self):
        self.table.setSortingEnabled(False)
        self.table.setRowCount(0)
        right = Qt.AlignmentFlag.AlignRight

        for rec in self.records:
            row = self.table.rowCount()
            self.table.insertRow(row)
            for col, value in enumerate(self.row_values(rec)):
                color = None
                align = right if col in self.RIGHT_COLS else None
                if col == self.STATUS_COL:
                    align = Qt.AlignmentFlag.AlignCenter
                    color = Theme.SUCCESS if value == "Active" else Theme.DANGER
                self.table.setItem(
                    row, col,
                    table_item(
                        value, align, color,
                        user_id=rec["id"] if col == 0 else None,
                    ),
                )

        self.table.setSortingEnabled(True)
        self.lbl_count.setText(f"{len(self.records)} {self.NOUN}s shown")

    def selected_id(self):
        row = self.table.currentRow()
        if row < 0:
            return None
        item = self.table.item(row, 0)
        return int(item.text()) if item else None

    def _require_selection(self):
        rid = self.selected_id()
        if rid is None:
            QMessageBox.information(
                self, f"Select {self.NOUN.title()}",
                f"Please select a {self.NOUN} first.",
            )
        return rid

    def _on_add(self):
        self.add_record()

    def _on_edit(self, *args):
        rid = self._require_selection()
        if rid is not None:
            self.edit_record(rid)

    def _on_delete(self):
        rid = self._require_selection()
        if rid is not None:
            self.delete_record(rid)

    # ----- print / preview ----------------------------------------------
    def print_note(self) -> str:
        """Optional line under the slip title, e.g. the filters in use."""
        return ""

    def _report_args(self):
        """Records currently shown (the ID column is left out of the slip)."""
        keep = [i for i, h in enumerate(self.HEADERS) if h.strip().lower() != "id"]
        pos = {old: new for new, old in enumerate(keep)}
        rows = [[vals[i] for i in keep]
                for vals in (self.row_values(r) for r in self.records)]
        stats = [(cap, lbl.text()) for cap, lbl in zip(self.STATS, self.stat_labels)]
        return dict(
            title=self.TITLE,
            kicker="Inventory Report",
            headers=[self.HEADERS[i] for i in keep],
            rows=rows,
            stats=stats,
            right_cols=[pos[c] for c in self.RIGHT_COLS if c in pos],
            status_col=pos.get(self.STATUS_COL) if self.STATUS_COL is not None else None,
            note=self.print_note(),
        )

    def _on_preview(self):
        from ui.print_report import preview_report
        preview_report(self, **self._report_args())

    def _on_print(self):
        from ui.print_report import print_report
        print_report(self, **self._report_args())
