"""
Visual UI renderer and screenshot capturer for Invoice sub-modules.
Saves screenshots directly to the artifacts directory.
"""

import os
import sys

os.environ["QT_QPA_PLATFORM"] = "windows"
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from PySide6.QtWidgets import QApplication
from services.invoice_service import InvoiceService
from ui.views.invoice_view import InvoiceView
from ui.dialogs.invoice_slip_dialog import InvoiceSlipDialog

ARTIFACT_DIR = r"C:\Users\tt\.gemini\antigravity\brain\21621c0a-f817-40b8-b34c-e1112c0aab82"

def render_screens():
    app = QApplication.instance() or QApplication(sys.argv)

    # 1. Render Sub-Module 1: Invoices History & Records
    print("Rendering Sub-Module 1 (Invoices History)...")
    view = InvoiceView()
    view.resize(1260, 800)
    view.switch_to_submodule(0)
    view.show()
    for _ in range(5):
        app.processEvents()
    pix1 = view.grab()
    path1 = os.path.join(ARTIFACT_DIR, "invoice_history_submodule_preview.png")
    pix1.save(path1)
    print(f"Saved: {path1}")

    # 2. Render Sub-Module 2: Create New Invoice Form
    print("Rendering Sub-Module 2 (Create New Invoice)...")
    view.switch_to_submodule(1)
    view.form_submodule.customer_name_edit.setText("Al-Rehman Petroleum Traders")
    view.form_submodule.customer_phone_edit.setText("+92 321 7654321")
    view.form_submodule.customer_email_edit.setText("procurement@alrehmanpetro.pk")
    view.form_submodule.customer_address_edit.setText("Plot 42, Sector I-9 Industrial Area, Islamabad")
    app.processEvents()
    pix2 = view.grab()
    path2 = os.path.join(ARTIFACT_DIR, "invoice_create_submodule_preview.png")
    pix2.save(path2)
    print(f"Saved: {path2}")

    # 3. Render Sub-Module 2: Edit Existing Invoice Mode
    invoices = InvoiceService.get_invoices()
    if invoices:
        print(f"Rendering Sub-Module 2 (Edit Invoice Mode for ID: {invoices[0]['id']})...")
        view._open_edit_invoice_form(invoices[0]["id"])
        app.processEvents()
        pix3 = view.grab()
        path3 = os.path.join(ARTIFACT_DIR, "invoice_edit_submodule_preview.png")
        pix3.save(path3)
        print(f"Saved: {path3}")

    view.close()

    # 4. Render InvoiceSlipDialog
    print("Rendering InvoiceSlipDialog...")
    if invoices:
        inv_data = InvoiceService.get_invoice(invoices[0]["id"])
    else:
        inv_data = None

    slip = InvoiceSlipDialog(inv_data)
    slip.resize(960, 840)
    slip.show()
    app.processEvents()
    slip_pix = slip.grab()
    slip_path = os.path.join(ARTIFACT_DIR, "invoice_slip_preview.png")
    slip_pix.save(slip_path)
    print(f"Saved: {slip_path}")
    slip.close()

    print("All invoice visual previews successfully rendered!")

if __name__ == "__main__":
    render_screens()
