"""
Clear ALL sales data (orders, invoices, challans, returns, customer payments)
so that only the records you add yourself remain.

Run from the project root (the folder that has main.py):

    python clear_sales_data.py          -> preview only, nothing is deleted
    python clear_sales_data.py --yes    -> backup to JSON, then delete

What it does, in order:
  1. Counts the rows in every sales table.
  2. Saves a JSON backup of those rows (sales_backup_<time>.json).
  3. Puts stock back for goods that were issued/received by those documents
     and removes those stock movements.
  4. Removes the ledger lines (trn_dtl) posted for those documents.
  5. Deletes the sales rows (children first).

It never touches customers, products, employees, payroll, purchases or
any ledger line that is not tied to a sales document number.
"""
import json
import sys
from datetime import datetime, date
from decimal import Decimal

from sqlalchemy import delete, select, update

from database.base import Base
from database.connection import session_scope
import models  # noqa: F401  (registers every table)

# children first
DELETE_ORDER = [
    "sales_return_items", "sales_returns",
    "customer_payments",
    "delivery_challan_items", "delivery_challans",
    "sales_invoice_items", "sales_invoices",
    "sales_approval_history",
    "sales_order_items", "sales_orders",
]
# tables whose *_number columns identify documents in ledger / stock
NUMBER_TABLES = ["sales_orders", "sales_invoices", "delivery_challans",
                 "sales_returns", "customer_payments"]


def _json(o):
    if isinstance(o, (datetime, date)):
        return o.isoformat()
    if isinstance(o, Decimal):
        return str(o)
    return str(o)


def main():
    do_it = "--yes" in sys.argv
    tables = {n: Base.metadata.tables[n] for n in DELETE_ORDER
              if n in Base.metadata.tables}

    with session_scope() as s:
        counts = {n: s.execute(select(t).with_only_columns(t.c.id)).all()
                  for n, t in tables.items()}
        print("Sales rows found:")
        for n in DELETE_ORDER:
            if n in counts:
                print(f"  {n:28s} {len(counts[n])}")

        # document numbers used as references
        numbers = set()
        for n in NUMBER_TABLES:
            t = tables.get(n)
            if t is None:
                continue
            cols = [c for c in t.c if c.name.endswith("_number") or c.name == "voucher_no"]
            for c in cols:
                for (v,) in s.execute(select(c)).all():
                    if v:
                        numbers.add(str(v))

        trn = Base.metadata.tables.get("trn_dtl")
        mov = Base.metadata.tables.get("inventory_stock_movements")
        prod = Base.metadata.tables.get("inventory_products")
        led_rows = mov_rows = []
        if trn is not None and numbers:
            led_rows = s.execute(select(trn.c.id).where(
                trn.c.voucher_no.in_(numbers) | trn.c.reference_no.in_(numbers))).all()
        if mov is not None and numbers:
            mov_rows = s.execute(select(mov).where(mov.c.reference.in_(numbers))).all()
        print(f"  ledger lines (trn_dtl)       {len(led_rows)}")
        print(f"  stock movements              {len(mov_rows)}")

        if not do_it:
            print("\nPreview only. Nothing was deleted.")
            print("Run:  python clear_sales_data.py --yes")
            return
        if input("\nType YES to delete all of the above: ").strip() != "YES":
            print("Cancelled.")
            return

        # 2. backup
        backup = {}
        for n, t in tables.items():
            backup[n] = [dict(r._mapping) for r in s.execute(select(t)).all()]
        if led_rows and trn is not None:
            backup["trn_dtl"] = [dict(r._mapping) for r in s.execute(
                select(trn).where(trn.c.voucher_no.in_(numbers) | trn.c.reference_no.in_(numbers))).all()]
        if mov_rows:
            backup["inventory_stock_movements"] = [dict(r._mapping) for r in mov_rows]
        fname = f"sales_backup_{datetime.now():%Y%m%d_%H%M%S}.json"
        with open(fname, "w", encoding="utf-8") as f:
            json.dump(backup, f, default=_json, indent=1)
        print(f"Backup saved: {fname}")

        # 3. stock back + remove movements
        if mov_rows and prod is not None:
            for r in mov_rows:
                m = r._mapping
                cur = s.execute(select(prod.c.quantity).where(prod.c.id == m["product_id"])).scalar() or 0
                if str(m["movement_type"]).upper() == "OUT":
                    new_q = cur + m["quantity"]
                else:
                    new_q = max(0, cur - m["quantity"])
                s.execute(update(prod).where(prod.c.id == m["product_id"]).values(quantity=new_q))
            s.execute(delete(mov).where(mov.c.id.in_([r._mapping["id"] for r in mov_rows])))

        # 4. ledger
        if led_rows and trn is not None:
            s.execute(delete(trn).where(trn.c.id.in_([r[0] for r in led_rows])))

        # 5. sales tables
        for n in DELETE_ORDER:
            if n in tables:
                s.execute(delete(tables[n]))
        print("Done. Sales data cleared.")


if __name__ == "__main__":
    main()
