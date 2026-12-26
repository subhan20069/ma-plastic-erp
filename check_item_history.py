"""
Usage (from the ERP project folder):
    python check_item_history.py ITEM_CODE

Run it BEFORE and AFTER deleting the item with the "No" answer.
It prints how many history rows the item has in every table.
"""
import sys
from sqlalchemy import text
from database.connection import session_scope

TABLES = [
    "inventory_opening_stock", "inventory_stock_movements",
    "purchase_order_items", "goods_receipt_items", "purchase_invoice_items",
    "purchase_return_items", "sales_order_items", "delivery_challan_items",
    "sales_invoice_items", "invoice_items", "sales_return_items",
]

code = sys.argv[1] if len(sys.argv) > 1 else input("Item code: ").strip()
with session_scope() as s:
    row = s.execute(text(
        "SELECT id, name, quantity, is_deleted FROM inventory_products "
        "WHERE product_code = :c"), {"c": code}).first()
    if not row:
        print("Item row NOT found (it was fully deleted).")
        sys.exit()
    pid = row[0]
    print(f"Item: {row[1]} | stock={row[2]} | is_deleted={row[3]}")
    for t in TABLES:
        n = s.execute(text(f"SELECT COUNT(*) FROM {t} WHERE product_id=:p"),
                      {"p": pid}).scalar()
        print(f"  {t}: {n}")