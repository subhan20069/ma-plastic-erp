"""
Brands Screen
ModernOil HR & Financial ERP
"""

from PySide6.QtWidgets import QComboBox, QLineEdit, QMessageBox

from services.brand_service import BrandService
from ui.dialogs.inventory_masters import BrandDialog
from ui.views.master_common import MasterListView


class BrandView(MasterListView):
    TITLE = "Brands"
    SUBTITLE = "Manage product brands used in item registration."
    ADD_TEXT = "+ Add Brand"
    NOUN = "brand"
    TABLE_TITLE = "Brand Records"
    STATS = ["TOTAL BRANDS", "ACTIVE BRANDS", "INACTIVE BRANDS"]
    HEADERS = ["ID", "Brand Name", "Description", "Items", "Status"]
    STRETCH_COLS = [1, 2]
    RIGHT_COLS = [3]
    STATUS_COL = 4
    PRINT_ENABLED = True

    def add_filters(self, layout):
        self.txt_search = QLineEdit()
        self.txt_search.setPlaceholderText("Search brand name or description...")
        self.txt_search.setMinimumHeight(36)
        self.txt_search.textChanged.connect(self.reload)
        layout.addWidget(self.txt_search, 1)

        self.cmb_status = QComboBox()
        self.cmb_status.addItems(["All Brands", "Active", "Inactive"])
        self.cmb_status.setMinimumHeight(36)
        self.cmb_status.setMinimumWidth(145)
        self.cmb_status.currentIndexChanged.connect(self.reload)
        layout.addWidget(self.cmb_status)

    def fetch(self):
        idx = self.cmb_status.currentIndex()
        active = True if idx == 1 else False if idx == 2 else None
        return BrandService.get_all_brands(
            self.txt_search.text(), active
        )

    def print_note(self):
        parts = []
        term = self.txt_search.text().strip()
        if term:
            parts.append(f'Search: "{term}"')
        if self.cmb_status.currentIndex() > 0:
            parts.append(f"Status: {self.cmb_status.currentText()}")
        return "Filtered by  " + "  |  ".join(parts) if parts else ""

    def stat_values(self, records):
        everything = BrandService.get_all_brands()
        active = sum(1 for b in everything if b["is_active"])
        return [len(everything), active, len(everything) - active]

    def row_values(self, b):
        return [
            b["id"], b["name"], b["description"], b["item_count"],
            "Active" if b["is_active"] else "Inactive",
        ]

    def add_record(self):
        if BrandDialog(parent=self).exec():
            self.reload()

    def edit_record(self, brand_id):
        if BrandDialog(brand_id, parent=self).exec():
            self.reload()

    def delete_record(self, brand_id):
        brand = BrandService.get_brand(brand_id)
        if not brand:
            self.reload()
            return

        answer = QMessageBox.question(
            self, "Delete Brand",
            f"Delete brand '{brand['name']}'?\n\n"
            "If items use this brand it will be deactivated instead.",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No,
        )
        if answer != QMessageBox.Yes:
            return

        try:
            result = BrandService.delete_brand(brand_id)
            if result == "deactivated":
                QMessageBox.information(
                    self, "Brand Deactivated",
                    "This brand is used by items, so it was deactivated "
                    "instead of deleted.",
                )
            self.reload()
        except Exception as exc:
            QMessageBox.warning(self, "Cannot Delete", str(exc))
