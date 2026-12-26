"""
Read-only queries for the Item Wise Purchase screen (Purchase > Item Wise Purchase).

  invoices() : every purchase-invoice line (voucher, date, supplier, qty, rate, discount, amount)
  returns()  : every purchase-return line   (voucher PRV-n, same columns)
  summary()  : per item - purchase qty / amount (purchase invoices) and return qty / amount
               (Purchase Return), net = purchase - return

Same rules as the Item Wise Sale screen. Nothing is written to the database.
"""

from datetime import date
from typing import Any, Dict, List, Optional, Tuple

from sqlalchemy import func

from database.connection import session_scope
from models import Product, PurchaseInvoice, PurchaseInvoiceItem
from models.purchase_return_voucher import PurchaseReturnVoucher, PurchaseReturnVoucherItem


def _f(value) -> float:
    return float(value or 0)


class ItemWisePurchaseService:
    # ------------------------------------------------------------ lookups
    @staticmethod
    def items() -> List[Tuple[int, str]]:
        """(product id, name) for the Item drop-down."""
        with session_scope() as s:
            q = s.query(Product.id, Product.name)
            if hasattr(Product, "is_deleted"):
                q = q.filter(Product.is_deleted.is_(False))
            return [(r[0], r[1]) for r in q.order_by(Product.name.asc()).all()]

    # ------------------------------------------------------------- detail
    @staticmethod
    def invoices(product_id: Optional[int] = None, start: Optional[date] = None,
                 end: Optional[date] = None) -> List[Dict[str, Any]]:
        with session_scope() as s:
            q = (
                s.query(PurchaseInvoiceItem, PurchaseInvoice)
                .join(PurchaseInvoice, PurchaseInvoice.id == PurchaseInvoiceItem.purchase_invoice_id)
            )
            if product_id:
                q = q.filter(PurchaseInvoiceItem.product_id == product_id)
            if start:
                q = q.filter(PurchaseInvoice.invoice_date >= start)
            if end:
                q = q.filter(PurchaseInvoice.invoice_date <= end)
            q = q.order_by(PurchaseInvoice.invoice_date.desc(), PurchaseInvoice.id.desc(),
                           PurchaseInvoiceItem.id.asc())
            return [
                {
                    "voucher": inv.invoice_number,
                    "date": inv.invoice_date,
                    "supplier": inv.supplier_name,
                    "item": it.product_name,
                    "qty": it.quantity or 0,
                    "rate": _f(it.unit_price),
                    "discount": _f(it.discount_amount),
                    "amount": _f(it.line_total),
                }
                for it, inv in q.all()
            ]

    @staticmethod
    def returns(product_id: Optional[int] = None, start: Optional[date] = None,
                end: Optional[date] = None) -> List[Dict[str, Any]]:
        V, I = PurchaseReturnVoucher, PurchaseReturnVoucherItem
        with session_scope() as s:
            q = s.query(I, V).join(V, V.id == I.return_id)
            if product_id:
                q = q.filter(I.product_id == product_id)
            if start:
                q = q.filter(V.return_date >= start)
            if end:
                q = q.filter(V.return_date <= end)
            q = q.order_by(V.return_date.desc(), V.id.desc(), I.id.asc())
            return [
                {
                    "voucher": v.voucher_number,
                    "date": v.return_date,
                    "supplier": v.supplier_name or "N/A",
                    "item": it.product_name,
                    "qty": it.quantity or 0,
                    "rate": _f(it.unit_price),
                    "discount": _f(it.discount_amount),
                    "amount": _f(it.line_total),
                }
                for it, v in q.all()
            ]

    # ------------------------------------------------------------ summary
    @staticmethod
    def summary(product_id: Optional[int] = None, start: Optional[date] = None,
                end: Optional[date] = None) -> List[Dict[str, Any]]:
        with session_scope() as s:
            rows: Dict[int, Dict[str, Any]] = {}

            def row(pid: int, name: str) -> Dict[str, Any]:
                if pid not in rows:
                    rows[pid] = {"item": name, "purchase_qty": 0, "return_qty": 0,
                                 "purchase_amount": 0.0, "return_amount": 0.0}
                return rows[pid]

            # every item is listed, even with no movement (shows 0)
            pq = s.query(Product.id, Product.name)
            if hasattr(Product, "is_deleted"):
                pq = pq.filter(Product.is_deleted.is_(False))
            if product_id:
                pq = pq.filter(Product.id == product_id)
            for pid, name in pq.order_by(Product.id.asc()).all():
                row(pid, name)

            # purchases
            P = PurchaseInvoiceItem
            iq = (
                s.query(P.product_id, P.product_name,
                        func.coalesce(func.sum(P.quantity), 0),
                        func.coalesce(func.sum(P.line_total), 0))
                .join(PurchaseInvoice, PurchaseInvoice.id == P.purchase_invoice_id)
            )
            if product_id:
                iq = iq.filter(P.product_id == product_id)
            if start:
                iq = iq.filter(PurchaseInvoice.invoice_date >= start)
            if end:
                iq = iq.filter(PurchaseInvoice.invoice_date <= end)
            for pid, name, qty, amt in iq.group_by(P.product_id, P.product_name).all():
                r = row(pid, name)
                r["purchase_qty"] += int(qty or 0)
                r["purchase_amount"] += _f(amt)

            # returns (Purchase Return screen)
            R, V = PurchaseReturnVoucherItem, PurchaseReturnVoucher
            rq = (
                s.query(R.product_id, R.product_name,
                        func.coalesce(func.sum(R.quantity), 0),
                        func.coalesce(func.sum(R.line_total), 0))
                .join(V, V.id == R.return_id)
            )
            if product_id:
                rq = rq.filter(R.product_id == product_id)
            if start:
                rq = rq.filter(V.return_date >= start)
            if end:
                rq = rq.filter(V.return_date <= end)
            for pid, name, qty, amt in rq.group_by(R.product_id, R.product_name).all():
                r = row(pid, name)
                r["return_qty"] += int(qty or 0)
                r["return_amount"] += _f(amt)

            out = []
            for r in rows.values():
                r["net_qty"] = r["purchase_qty"] - r["return_qty"]
                r["net_amount"] = r["purchase_amount"] - r["return_amount"]
                out.append(r)
            return out
