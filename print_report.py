"""
Print slip + Preview + Print for the Inventory list screens
(Category, Unit of Measure, Brands).

    preview_report(parent, title, kicker, headers, rows, stats=[("TOTAL", "10")])
    print_report(parent, title, kicker, headers, rows, stats=[("TOTAL", "10")])

The slip uses the same look as the sidebar: white paper, mint cards,
green accent (#0F8A5F), amber small headings and the green "M" logo tile.
Every page has a footer: printed by, company and "Page x of y".
"""

import html
from datetime import datetime

from PySide6.QtCore import QMarginsF, QPointF, QRectF, Qt
from PySide6.QtGui import (
    QAbstractTextDocumentLayout, QColor, QFont, QPageLayout, QPageSize,
    QPainter, QPen, QTextDocument,
)
from PySide6.QtWidgets import QMessageBox

from utils.session import session_manager

# --- palette (taken from the sidebar: NavStyle) ---------------------------
GREEN = "#0F8A5F"
GREEN_DARK = "#0B6E4C"
MINT = "#E6F6EF"
CARD = "#F6FBF8"
INK = "#10231C"
MUTED = "#4B6358"
AMBER = "#D97706"
LINE = "#D9E9E2"
RED = "#B91C1C"
CARD_COLORS = [GREEN, AMBER, "#2E6DA4", GREEN_DARK]


def _e(value) -> str:
    text = html.escape(str(value if value is not None else ""))
    return text if text.strip() else "&nbsp;"


# ----------------------------------------------------------------------------
# HTML building blocks (shared by the list slip and the voucher slip)
# ----------------------------------------------------------------------------
def _top_strip():
    return (
        "<table width='100%' cellspacing='0' cellpadding='0'><tr>"
        f"<td bgcolor='{GREEN}' style='font-size:4pt'>&nbsp;</td></tr></table>"
    )


def _letterhead(meta):
    """Logo tile + company name on the left, small detail table on the right."""
    company = session_manager.company_name
    initial = (company.strip()[:1] or "M").upper()
    meta_rows = "".join(
        f"<tr><td align='right' style='font-size:7.5pt;color:{MUTED};padding:1px 8px 1px 0'>{_e(k)}</td>"
        f"<td align='left' style='font-size:8.5pt;color:{INK};font-weight:bold;padding:1px 0'>{_e(v)}</td></tr>"
        for k, v in meta
    )
    return (
        "<table width='100%' cellspacing='0' cellpadding='0' style='margin-top:14px'><tr>"
        "<td valign='middle' width='60%'>"
        "<table cellspacing='0' cellpadding='0'><tr>"
        f"<td width='42' height='42' bgcolor='{GREEN}' align='center' valign='middle' "
        f"style='color:#FFFFFF;font-size:19pt;font-weight:bold'>{_e(initial)}</td>"
        "<td width='12'>&nbsp;</td>"
        "<td valign='middle'>"
        f"<span style='font-size:15pt;font-weight:bold;color:{INK}'>{_e(company)}</span><br>"
        f"<span style='font-size:8pt;color:{MUTED};letter-spacing:1px'>INVENTORY MANAGEMENT</span>"
        "</td></tr></table></td>"
        "<td valign='middle' align='right'>"
        f"<table cellspacing='0' cellpadding='0' align='right'>{meta_rows}</table></td>"
        "</tr></table>"
    )


def _divider():
    return (
        "<table width='100%' cellspacing='0' cellpadding='0' style='margin-top:12px'><tr>"
        f"<td bgcolor='{LINE}' style='font-size:1pt'>&nbsp;</td></tr></table>"
    )


def _title_block(kicker, title, note=""):
    note_html = (
        f"<br><span style='font-size:8.5pt;color:{MUTED}'>{_e(note)}</span>"
        if note else ""
    )
    return (
        "<table width='100%' cellspacing='0' cellpadding='0' style='margin-top:12px'><tr><td>"
        f"<span style='font-size:8pt;color:{AMBER};font-weight:bold;letter-spacing:2px'>"
        f"{_e(kicker.upper())}</span><br>"
        f"<span style='font-size:22pt;font-weight:bold;color:{INK}'>{_e(title)}</span>"
        f"{note_html}</td></tr></table>"
    )


def _stat_cards(stats):
    """Mint summary cards with a coloured bar on the left."""
    if not stats:
        return ""
    cells = ""
    for i, (cap, val) in enumerate(stats):
        color = CARD_COLORS[i % len(CARD_COLORS)]
        cells += (
            f"<td width='{100 // len(stats)}%'>"
            "<table width='100%' cellspacing='0' cellpadding='0'><tr>"
            f"<td width='4' bgcolor='{color}'>&nbsp;</td>"
            f"<td bgcolor='{CARD}' style='padding:8px 12px'>"
            f"<span style='font-size:7pt;color:{MUTED};letter-spacing:1px'>{_e(str(cap).upper())}</span><br>"
            f"<span style='font-size:16pt;font-weight:bold;color:{INK}'>{_e(val)}</span>"
            "</td></tr></table></td>"
        )
    return (
        "<table width='100%' cellspacing='8' cellpadding='0' style='margin-top:10px'>"
        f"<tr>{cells}</tr></table>"
    )


# ----------------------------------------------------------------------------
# HTML slip - list report
# ----------------------------------------------------------------------------
def build_report_html(
    title, kicker, headers, rows, stats=None, right_cols=(), center_cols=(),
    tag_cols=(), status_col=None, total_row=None, serial=True, note="",
    compact=False,
) -> str:
    """Return the slip as Qt rich-text HTML (tables only - Qt has no flexbox)."""
    now = datetime.now()
    pad, fs, hfs = ("6px 5px", "8.5pt", "7pt") if compact else ("8px", "9.5pt", "8pt")
    hpad = pad if compact else "9px 8px"

    headers = list(headers)
    rows = [list(r) for r in rows]
    right, center, tags = set(right_cols), set(center_cols), set(tag_cols)
    if total_row is not None:
        total_row = list(total_row)
    if serial:
        headers = ["#"] + headers
        rows = [[i + 1] + r for i, r in enumerate(rows)]
        right = {c + 1 for c in right}
        center = {c + 1 for c in center} | {0}
        tags = {c + 1 for c in tags}
        status_col = status_col + 1 if status_col is not None else None
        if total_row is not None:
            total_row = [""] + total_row

    def align(c):
        return "right" if c in right else "center" if c in center else "left"

    out = [
        _top_strip(),
        _letterhead([
            ("Date", now.strftime("%d %B %Y")),
            ("Time", now.strftime("%I:%M %p")),
            ("Printed by", session_manager.user_name),
        ]),
        _divider(),
        _title_block(kicker, title, note),
        _stat_cards(stats),
    ]

    # data table (header repeats on every page)
    head = "".join(
        f"<th align='{align(c)}' bgcolor='{MINT}' style='padding:{hpad};color:{GREEN_DARK};"
        f"font-size:{hfs};letter-spacing:1px;border-bottom:2px solid {GREEN}'>{_e(h.upper())}</th>"
        for c, h in enumerate(headers)
    )
    body = ""
    for n, r in enumerate(rows):
        bg = CARD if n % 2 else "#FFFFFF"
        tds = ""
        for c, v in enumerate(r):
            style = (f"padding:{pad};font-size:{fs};color:{INK};"
                     f"border-bottom:1px solid {LINE}")
            text = _e(v)
            if c == 0 and serial:
                style = style.replace(INK, MUTED)
            elif c in tags and str(v).strip():
                text = (f"<span style='background-color:{MINT};color:{GREEN_DARK};"
                        f"font-weight:bold'>&nbsp;{text}&nbsp;</span>")
            elif status_col is not None and c == status_col:
                key = str(v).strip().lower()
                color = (GREEN if key in ("active", "in stock")
                         else AMBER if key == "low stock" else RED)
                text = f"<b style='color:{color}'>{text}</b>"
            tds += f"<td align='{align(c)}' bgcolor='{bg}' style='{style}'>{text}</td>"
        body += f"<tr>{tds}</tr>"
    if total_row is not None:
        tds = "".join(
            f"<td align='{align(c)}' bgcolor='{MINT}' style='padding:{hpad};"
            f"font-size:{fs};font-weight:bold;color:{INK};"
            f"border-top:2px solid {GREEN}'>{_e(v)}</td>"
            for c, v in enumerate(total_row)
        )
        body += f"<tr>{tds}</tr>"
    if not rows:
        body = (f"<tr><td colspan='{len(headers)}' align='center' "
                f"style='padding:20px;color:{MUTED}'>No records found.</td></tr>")

    out.append(
        "<table width='100%' cellspacing='0' cellpadding='0' style='margin-top:12px'>"
        f"<thead><tr>{head}</tr></thead>{body}</table>"
    )
    out.append(
        f"<p style='font-size:8.5pt;color:{MUTED};margin-top:10px'>"
        f"Total records: <b style='color:{INK}'>{len(rows)}</b>"
        f" &nbsp;&nbsp;|&nbsp;&nbsp; *** End of report ***</p>"
    )
    return "".join(out)


# ----------------------------------------------------------------------------
# HTML slip - single voucher (e.g. Stock Adjustment voucher)
# ----------------------------------------------------------------------------
def build_voucher_html(
    title, kicker, meta, headers, rows, stats=None, remarks="",
    right_cols=(), center_cols=(), type_col=None, positive_types=("ADD",),
    totals=(), grand_total=None, signatures=("Prepared By", "Approved By"),
) -> str:
    """
    One voucher: letterhead with the voucher details, summary cards, a
    remarks box, the line-item table, totals and signature lines.

    meta        [(label, value)] shown top right (Voucher No, Date ...)
    totals      [(label, value)] small lines above the grand total
    grand_total (label, value) highlighted last line
    type_col    column index shown as a coloured tag (ADD green / other red)
    """
    headers = ["#"] + list(headers)
    rows = [[i + 1] + list(r) for i, r in enumerate(rows)]
    right = {c + 1 for c in right_cols}
    center = {c + 1 for c in center_cols} | {0}
    tcol = type_col + 1 if type_col is not None else None
    positive = {str(x).upper() for x in positive_types}

    def align(c):
        return "right" if c in right else "center" if c in center else "left"

    out = [
        _top_strip(),
        _letterhead(meta),
        _divider(),
        _title_block(kicker, title),
        _stat_cards(stats),
    ]

    if remarks:
        out.append(
            "<table width='100%' cellspacing='8' cellpadding='0' style='margin-top:2px'><tr><td>"
            "<table width='100%' cellspacing='0' cellpadding='0'><tr>"
            f"<td width='4' bgcolor='{AMBER}'>&nbsp;</td>"
            f"<td bgcolor='{CARD}' style='padding:8px 12px'>"
            f"<span style='font-size:7pt;color:{MUTED};letter-spacing:1px'>REMARKS / REASON</span><br>"
            f"<span style='font-size:9.5pt;color:{INK}'>{_e(remarks)}</span>"
            "</td></tr></table></td></tr></table>"
        )

    head = "".join(
        f"<th align='{align(c)}' bgcolor='{MINT}' style='padding:9px 6px;color:{GREEN_DARK};"
        f"font-size:7.5pt;letter-spacing:1px;border-bottom:2px solid {GREEN}'>{_e(h.upper())}</th>"
        for c, h in enumerate(headers)
    )
    body = ""
    for n, r in enumerate(rows):
        bg = CARD if n % 2 else "#FFFFFF"
        tds = ""
        for c, v in enumerate(r):
            style = (f"padding:7px 6px;font-size:8.5pt;color:{INK};"
                     f"border-bottom:1px solid {LINE}")
            text = _e(v)
            if c == 0:
                style = style.replace(INK, MUTED)
            elif tcol is not None and c == tcol:
                good = str(v).strip().upper() in positive
                fg, back = (GREEN_DARK, MINT) if good else (RED, "#FDECEC")
                text = (f"<span style='background-color:{back};color:{fg};"
                        f"font-weight:bold'>&nbsp;{text}&nbsp;</span>")
            tds += f"<td align='{align(c)}' bgcolor='{bg}' style='{style}'>{text}</td>"
        body += f"<tr>{tds}</tr>"
    out.append(
        "<table width='100%' cellspacing='0' cellpadding='0' style='margin-top:8px'>"
        f"<thead><tr>{head}</tr></thead>{body}</table>"
    )

    # totals (right aligned block)
    tot = ""
    for label, value in totals:
        tot += (
            f"<tr><td align='right' style='padding:3px 10px;font-size:9pt;color:{MUTED}'>{_e(label)}</td>"
            f"<td align='right' width='130' style='padding:3px 8px;font-size:9pt;color:{INK}'>{_e(value)}</td></tr>"
        )
    if grand_total:
        tot += (
            f"<tr><td align='right' bgcolor='{MINT}' style='padding:8px 10px;font-size:10pt;"
            f"font-weight:bold;color:{GREEN_DARK};border-top:2px solid {GREEN}'>{_e(grand_total[0])}</td>"
            f"<td align='right' width='130' bgcolor='{MINT}' style='padding:8px 8px;font-size:10pt;"
            f"font-weight:bold;color:{INK};border-top:2px solid {GREEN}'>{_e(grand_total[1])}</td></tr>"
        )
    if tot:
        out.append(
            "<table width='100%' cellspacing='0' cellpadding='0' style='margin-top:12px'><tr>"
            "<td>&nbsp;</td><td width='320' align='right'>"
            f"<table width='100%' cellspacing='0' cellpadding='0'>{tot}</table></td></tr></table>"
        )

    # signature lines
    if signatures:
        w = 100 // len(signatures)
        cells = "".join(
            f"<td width='{w}%' align='center' style='padding-top:46px'>"
            "<table width='80%' cellspacing='0' cellpadding='0'><tr>"
            f"<td align='center' style='border-top:1px solid {MUTED};padding-top:5px;"
            f"font-size:8.5pt;color:{MUTED}'>{_e(label)}</td></tr></table></td>"
            for label in signatures
        )
        out.append(
            f"<table width='100%' cellspacing='0' cellpadding='0' style='margin-top:20px'><tr>{cells}</tr></table>"
        )
    return "".join(out)


# ----------------------------------------------------------------------------
# drawing (footer on every page)
# ----------------------------------------------------------------------------
def _paint_pages(printer, doc_html, left_text, mid_text):
    from PySide6.QtPrintSupport import QPrinter

    doc = QTextDocument()
    doc.setDocumentMargin(0)
    doc.setHtml(doc_html)
    doc.documentLayout().setPaintDevice(printer)

    page = printer.pageRect(QPrinter.Unit.DevicePixel)
    dpi = printer.resolution()
    footer_h = dpi * 0.5
    body = QRectF(0, 0, page.width(), page.height() - footer_h)
    doc.setPageSize(body.size())
    pages = max(1, doc.pageCount())

    painter = QPainter(printer)
    try:
        for i in range(pages):
            if i:
                printer.newPage()
            painter.save()
            painter.translate(0, -i * body.height())
            view = QRectF(0, i * body.height(), body.width(), body.height())
            painter.setClipRect(view)
            ctx = QAbstractTextDocumentLayout.PaintContext()
            ctx.clip = view
            doc.documentLayout().draw(painter, ctx)
            painter.restore()

            painter.save()
            top = page.height() - footer_h
            painter.setPen(QPen(QColor(LINE), max(1.0, dpi / 96.0)))
            painter.drawLine(QPointF(0, top + dpi * 0.04),
                             QPointF(page.width(), top + dpi * 0.04))
            font = QFont("Arial")
            font.setPointSizeF(8)
            painter.setFont(font)
            painter.setPen(QColor(MUTED))
            rect = QRectF(0, top + dpi * 0.1, page.width(), footer_h - dpi * 0.1)
            painter.drawText(rect, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop, left_text)
            painter.drawText(rect, Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop, mid_text)
            painter.drawText(rect, Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignTop,
                             f"Page {i + 1} of {pages}")
            painter.restore()
    finally:
        painter.end()


def _paint(printer, doc_html, left_text, mid_text):
    try:
        _paint_pages(printer, doc_html, left_text, mid_text)
    except Exception:
        # safe fallback: plain print without the footer
        from PySide6.QtPrintSupport import QPrinter
        doc = QTextDocument()
        doc.setDocumentMargin(0)
        doc.setHtml(doc_html)
        doc.setPageSize(printer.pageRect(QPrinter.Unit.Point).size())
        doc.print_(printer)


def _make_printer(landscape):
    from PySide6.QtPrintSupport import QPrinter

    printer = QPrinter(QPrinter.PrinterMode.HighResolution)
    printer.setPageSize(QPageSize(QPageSize.PageSizeId.A4))
    printer.setPageOrientation(
        QPageLayout.Orientation.Landscape if landscape
        else QPageLayout.Orientation.Portrait
    )
    printer.setPageMargins(QMarginsF(12, 12, 12, 12), QPageLayout.Unit.Millimeter)
    return printer


def _footer_texts():
    left = f"Printed by: {session_manager.user_name}  |  {datetime.now():%d-%b-%Y %I:%M %p}"
    return left, session_manager.company_name


# ----------------------------------------------------------------------------
# public API
# ----------------------------------------------------------------------------
def show_print_preview(parent, title, doc_html, landscape=False):
    """Preview window (zoom, page navigation and its own Print button)."""
    try:
        from PySide6.QtPrintSupport import QPrintPreviewDialog
    except Exception as exc:
        QMessageBox.warning(parent, "Preview", f"Print preview is not available.\n\n{exc}")
        return

    printer = _make_printer(landscape)
    left, mid = _footer_texts()
    dlg = QPrintPreviewDialog(printer, parent)
    dlg.setWindowTitle(f"Print Preview - {title}")
    dlg.paintRequested.connect(lambda p: _paint(p, doc_html, left, mid))
    dlg.resize(1050, 720)
    dlg.exec()


def print_now(parent, title, doc_html, landscape=False):
    """Open the system print dialog and print straight away."""
    try:
        from PySide6.QtPrintSupport import QPrintDialog
    except Exception as exc:
        QMessageBox.warning(parent, "Print", f"Printing is not available.\n\n{exc}")
        return

    printer = _make_printer(landscape)
    printer.setDocName(title)
    dlg = QPrintDialog(printer, parent)
    dlg.setWindowTitle(f"Print - {title}")
    if dlg.exec() == QPrintDialog.DialogCode.Accepted:
        left, mid = _footer_texts()
        try:
            _paint(printer, doc_html, left, mid)
        except Exception as exc:
            QMessageBox.critical(parent, "Print Error", f"Could not print.\n\n{exc}")


def _build(parent, title, kicker, headers, rows, stats, right_cols, center_cols,
           tag_cols, status_col, total_row, serial, landscape, note, compact=False):
    if not rows:
        QMessageBox.information(parent, "Print", "There are no records to print.")
        return None, False
    if landscape is None:
        landscape = len(headers) > 7
    doc_html = build_report_html(
        title, kicker, headers, rows, stats, right_cols, center_cols,
        tag_cols, status_col, total_row, serial, note, compact,
    )
    return doc_html, landscape


def preview_report(
    parent, title, kicker, headers, rows, stats=None, right_cols=(),
    center_cols=(), tag_cols=(), status_col=None, total_row=None,
    serial=True, landscape=None, note="", compact=False,
):
    """Build the slip and open the Preview window."""
    doc_html, landscape = _build(parent, title, kicker, headers, rows, stats,
                                 right_cols, center_cols, tag_cols, status_col,
                                 total_row, serial, landscape, note, compact)
    if doc_html:
        show_print_preview(parent, title, doc_html, landscape)


def print_report(
    parent, title, kicker, headers, rows, stats=None, right_cols=(),
    center_cols=(), tag_cols=(), status_col=None, total_row=None,
    serial=True, landscape=None, note="", compact=False,
):
    """Build the slip and print it directly (system print dialog)."""
    doc_html, landscape = _build(parent, title, kicker, headers, rows, stats,
                                 right_cols, center_cols, tag_cols, status_col,
                                 total_row, serial, landscape, note, compact)
    if doc_html:
        print_now(parent, title, doc_html, landscape)
