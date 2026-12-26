# 🏭 MA Plastic ERP — Enterprise Resource Planning System

A comprehensive desktop **Enterprise Resource Planning (ERP)** solution designed for manufacturing and trading businesses. Built with **Python**, **SQLAlchemy**, and **MySQL**, this system streamlines core business operations including Accounting, Inventory, Sales, Purchase, and Human Resources.

---

## 🚀 Key Modules & Features

### 1. 💰 Financial & Accounting Management
- Multi-level **Chart of Accounts** with structured ledger tracking.
- Automated voucher entries, profit distribution, and financial reporting.
- Real-time tracking of receivables, payables, and cash flow.

### 2. 🛒 Sales & Billing Module
- Customer management, sales invoicing, and order processing.
- Brand-wise and item-wise sales analytics.
- Printable invoices and receipts.

### 3. 📦 Purchase & Inventory Control
- Supplier management and purchase order tracking.
- Brand-wise and item-master stock management.
- Real-time inventory updates on every purchase and sale transaction.

### 4. 👥 Human Resource (HR) & Payroll
- Employee records, attendance tracking, and role management.
- User authentication and role-based access control.

---

## 🛠️ Tech Stack

- **Language:** Python 3.x
- **Database:** MySQL
- **ORM:** SQLAlchemy & PyMySQL
- **GUI Framework:** PyQt / Desktop UI

---

## ⚙️ Installation & Setup Guide

### 1. Clone the Repository
```bash
git clone https://github.com
cd ma-plastic-erp
```

### 2. Install Required Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Database Environment
1. Create a MySQL database (e.g., `modernoil_erp` or `ma_plastic_erp`).
2. Rename `.env.example` to `.env` and update your MySQL credentials:
   ```env
   DB_HOST=127.0.0.1
   DB_PORT=3306
   DB_USER=root
   DB_PASSWORD=your_password
   DB_NAME=your_database_name
   ```

### 4. Run the Application
```bash
python main.py
```

---

## 👨‍💻 Author

**Subhan Ali**  
- GitHub: [@subhan20069](https://github.com)
