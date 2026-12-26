SALES MODULE - INSTALL (3 steps)

1. Is zip ko project ke root folder (jahan main.py hai) mein extract karein,
   "Replace/Merge" select karein. Ye 4 nayi files add karta hai:
     services/sales_service.py
     ui/views/sales_view.py
     ui/dialogs/sales_order_dialog.py
     ui/dialogs/sales_slip_dialog.py

2. Project root mein terminal kholein aur chalayen:
     python apply_sales_patch.py
   Ye main_window.py, session.py aur models ko patch karta hai
   (har file ka backup *.bak_sales ban jata hai).

3. App chalayen. Sidebar mein "Invoices / Billing" ke neeche "Sales" hoga.

Flow:
  Draft -> Verified -> Approved (Owner/Admin) -> Confirmed (Sales Invoice + GL)
        -> Dispatched (Delivery Challan + stock minus)

Roles (services/sales_service.py -> ACTION_ROLES mein badal sakte hain):
  Create / Verify / Confirm : Admin, Finance Manager, Accountant
  Approve                   : Admin (owner) only
  Dispatch                  : Admin, Finance Manager
  Cancel                    : Admin
