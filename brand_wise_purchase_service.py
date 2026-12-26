"""
Read-only queries for the Brands Wise Purchase screen (Purchase > Brand Wise Purchase).

Lists purchase-invoice lines (same source as the Purchase Invoice screen) filtered by
the brand of the item and an invoice date range. With no filter every line is listed.
Nothing is written to the database.
"""

from datetime import date
from typing import Any, Dict, List, Optional, Tuple

from database.connection import session_scope
from models import Product, PurchaseInvoice, PurchaseInvoiceItem
from models.brand import Brand


def _f(value) -> float:
    return float(value or 0)


class BrandWisePurchaseService:
    @staticmethod
    def brands() -> List[Tuple[int, str]]:
        with session_scope() as s:
            return [(r[0], r[1]) for r in
                    s.query(Brand.id, Brand.name).order_by(Brand.name.asc()).all()]

    @staticmethod
    def purchases(brand_id: Optional[int] = None, start: Optional[date] = None,
                  end: Optional[date] = None) -> List[Dict[str, Any]]:
        with session_scope() as s:
            q = (
                s.query(PurchaseInvoiceItem, PurchaseInvoice)
                .join(PurchaseInvoice, PurchaseInvoice.id == PurchaseInvoiceItem.purchase_invoice_id)
                .join(Product, Product.id == PurchaseInvoiceItem.product_id)
            )
            if brand_id:
                q = q.filter(Product.brand_id == brand_id)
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
