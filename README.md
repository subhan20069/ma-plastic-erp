# ModernOil ERP System

A high-performance enterprise desktop application built with **PySide6 (Qt6)**, **SQLAlchemy ORM**, and **MySQL**, implementing the **NAMO System Blueprint** for robust Double-Entry Accounting.

---

## 1. Technology Stack

- **Frontend (UI)**: Python 3 + PySide6 (Qt6)
- **Backend Logic**: Python 3
- **Database**: MySQL (Database name: `modernoil_v2`)
- **ORM**: SQLAlchemy 2.x
- **Architecture**: Service-Repository pattern, NAMO Double-Entry Accounting Blueprint

---

## 2. Key Architecture & Features

### 2.1 PySide6 Frontend Architecture
- **`MainWindow` (`ui/main_window.py`)**: Utilizes `QStackedWidget` for instantaneous view switching between modules (Customers, Sales, Purchases, Inventory, Accounting).
- **Background Pre-Warming (`_prewarm_next_page()`)**: Employs `QTimer.singleShot` to pre-load upcoming views during application idle time, ensuring 0ms navigation lag.
- **Global Text Selection (`ui/components.py`)**: `enable_global_text_selection()` globally enables text copying from all labels and tables across the application.
- **Centralized Styling Engine (`ui/theme.py`)**: Provides a cohesive, modern dark-slate theme with polished colors, rounded corners, responsive hover states, and clear typography.

### 2.2 NAMO Double-Entry Accounting Blueprint
- **`chart_of_accounts` (`models/account.py`)**: Master list of accounts. Every Customer is automatically registered as a dedicated subsidiary ledger under `1110 - Accounts Receivable (Control)`.
- **`trn_dtl` (`models/transaction.py`)**: The single source of truth for financial movements. When an opening balance is configured, the system automatically posts balancing journal entries (`DR` Customer Ledger, `CR` Opening Balance Equity `3100`).
- **MySQL VIEW `transactions` (`TransactionView`)**:
  Separates high-speed writes from analytical reads. The application queries this VIEW for real-time running balances, trial balances, and statement calculations.
- **Eager Loading Performance**: `CustomerService` uses SQLAlchemy `joinedload(Customer.account)` to eliminate the N+1 query problem.

---

## 3. Customer CRUD Module

1. **Dashboard KPI Metrics**:
   - Total Registered Customers
   - Active Invoicing Accounts
   - Total Accounts Receivable Balance (calculated directly from `transactions` VIEW)
   - Total Approved Credit Lines
2. **Instant Search & Filters**:
   - Real-time search across Customer Name, Code, Company, Phone, Email, Tax ID, and City.
   - Filter by status (All, Active Only, Inactive Only).
3. **Registration & Edit Form (`CustomerDialog`)**:
   - Basic Info (Customer Code, Name, Company, Status)
   - Contact Info (Phone, Email, City, Street Address, Tax ID / NTN)
   - Financial Terms (Credit Limit, Opening Balance)
   - Visual Live Preview of linked Chart of Accounts ledger assignment
4. **Customer Statement & Ledger View (`CustomerDetailDialog`)**:
   - Inspects financial journal entries directly from the MySQL VIEW `transactions` with Debit, Credit, and calculated Running Balances.
5. **Double-Entry Delete Protection**:
   - Safeguards financial audit trails: if accounting transactions exist, hard delete is blocked and safe deactivation is applied instead.

---

## 4. Directory Structure

```
erp/
├── config.py                 # Application and MySQL database settings
├── main.py                   # Desktop application entry point
├── database/
│   ├── __init__.py
│   ├── connection.py         # SQLAlchemy engine and session factory
│   └── init_db.py            # Table initialization, VIEW creation, and initial seeding
├── models/
│   ├── __init__.py
│   ├── base.py               # DeclarativeBase and TimestampMixin
│   ├── account.py            # chart_of_accounts model
│   ├── customer.py           # customers master model
│   └── transaction.py        # trn_dtl base table and transactions VIEW model
├── services/
│   ├── __init__.py
│   ├── account_service.py    # Chart of Accounts business logic
│   └── customer_service.py   # Customer CRUD & accounting integration
├── ui/
│   ├── __init__.py
│   ├── theme.py              # Centralized stylesheet & design tokens
│   ├── components.py         # Global text selection patch, StatCard, SearchBar, Badges
│   ├── main_window.py        # QStackedWidget window with idle pre-warming
│   ├── dialogs/
│   │   ├── __init__.py
│   │   ├── customer_dialog.py        # Customer Create/Edit form dialog
│   │   └── customer_detail_dialog.py # Customer Ledger statement dialog
│   └── views/
│       ├── __init__.py
│       ├── customer_view.py          # Customer management data grid & KPI cards
│       └── placeholder_view.py       # Module placeholders for pre-warming
└── tests/
    └── test_erp.py           # Pytest suite for DB, double-entry logic, and PySide6 UI
```

---

## 5. Running the Application

### Prerequisites
Make sure MySQL is running locally on port `3306` (e.g., via XAMPP or MySQL Windows Service).

### Launching
Run the application:
```bash
python main.py
```

### Running Tests
Execute the automated test suite:
```bash
pytest tests/test_erp.py -v -s
```
