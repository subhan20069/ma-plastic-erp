"""
MA PLASTIC HR & Financial ERP - Desktop Application Entry Point.
Built on PySide6 (Qt6), SQLAlchemy ORM, and MySQL.
Orchestrates secure authentication lifecycle: Login -> Main ERP -> Logout -> Login.
"""
import sys
import logging
from PySide6.QtWidgets import QApplication
from config.settings import settings
from database.init_db import init_database
from ui.styles.theme import Theme
from ui.login_window import LoginWindow
from ui.main_window import MainWindow

# Setup enterprise logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("ModernOil")

class AppController:
    """Manages the full lifecycle transitions between Login and Main Windows."""
    def __init__(self):
        self.login_window = None
        self.main_window = None

    def start(self):
        self.show_login()

    def show_login(self):
        if self.main_window:
            self.main_window.close()
            self.main_window = None

        self.login_window = LoginWindow()
        self.login_window.login_successful.connect(self.show_main)
        self.login_window.show()

    def show_main(self):
        if self.login_window:
            self.login_window.close()
            self.login_window = None

        self.main_window = MainWindow()
        self.main_window.logout_requested.connect(self.show_login)
        self.main_window.show()

def main():
    logger.info("Starting MA PLASTIC HR & Financial ERP Application...")

    # 1. Initialize MySQL Database & Seed Data
    try:
        init_database()
        logger.info("Database schema and master records initialized.")
    except Exception as e:
        logger.error(f"Database initialization notice: {e}")

    # ITEM_MASTER_PATCH: add brand_id / purchase_rate columns if missing
    try:
        from database.migrations import ensure_item_master_columns
        ensure_item_master_columns()
    except Exception as e:
        logger.error(f"Item master migration notice: {e}")

    # CHART_OF_ACCOUNT_PATCH: add chart_of_accounts.opening_date if missing
    try:
        from database.migrations import ensure_account_columns
        ensure_account_columns()
    except Exception as e:
        logger.error(f"Chart of account migration notice: {e}")

    # CASH_PAYMENT_PATCH: add journal_entries.attachment_path if missing
    try:
        from database.migrations import ensure_voucher_columns
        ensure_voucher_columns()
    except Exception as e:
        logger.error(f"Cash payment migration notice: {e}")

    # CUSTOMER_SCREEN_PATCH: add concern_person / strn columns if missing
    try:
        from database.migrations import ensure_customer_columns
        ensure_customer_columns()
    except Exception as e:
        logger.error(f"Customer migration notice: {e}")

    # 2. Initialize Qt Application
    app = QApplication(sys.argv)
    app.setApplicationName(settings.APP_NAME)
    app.setOrganizationName(settings.ORGANIZATION)

    # 3. Apply Central Enterprise Dark Theme
    app.setStyleSheet(Theme.get_stylesheet())

    # 4. Launch Application Controller
    controller = AppController()
    controller.start()

    logger.info("Application loop executing.")
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
