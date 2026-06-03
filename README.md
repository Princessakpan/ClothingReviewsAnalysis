# Dynamic SQL Server Database Manager (Customers & Products)

A production-ready desktop GUI application built using Python, `tkinter`, and `pyodbc`. This application acts as a dynamic administrative control panel to manage `Customers` and `Products` tables stored inside a Microsoft SQL Server database (`WOMENSCLOTHING`). 

Using database metadata introspection, the app automatically maps entry forms and data tables based on the underlying schema structure.

## Key Features

- **Object-Oriented Architecture:** Reusable `TableManager` abstraction manages tables modularly.
- **Dynamic Schema Detection:** Ingests database structures at runtime via `INFORMATION_SCHEMA.COLUMNS` to auto-generate form layouts.
- **Multi-Tab Notebook Interface:** Clean visual separation between your customer profiles and inventory records.
- **Data Integrity Safety Locks:** Automatically freezes Primary Key inputs to prevent key corruption, and implements protective confirmations before execution of deletions.
- **Robust SQL Parsing:** Brackets (`[...]`) are applied programmatically to ensure fields with white spaces (e.g., `Clothing ID`, `Review Text`) compile smoothly without syntax failures.

---

## Prerequisites

### 1. System Infrastructure
- **Python 3.8+** installed.
- **Microsoft ODBC Driver 17 for SQL Server** installed on your local host.
  - [Download Connection Drivers](https://microsoft.com)

### 2. Expected Database Setup
The app targets an explicit instance named `DESKTOP-RE1GC39\SQLEXPRESS` and targets a database catalog called `WOMENSCLOTHING` with at least two structural tables: `Customers` and `Products`.

---

## Installation & Setup

### Step 1: Clone the Repository
```bash
git clone https://github.com
cd womensclothing-db-manager
```

### Step 2: Install Python Packages
Install core tracking dependencies:
```bash
pip install -r requirements.txt
```

### Step 3: Connection String Verification
If your database server credentials change, simply modify the connection block inside `main.py`:
```python
conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=YOUR_SERVER_NAME;"  
    "DATABASE=WOMENSCLOTHING;"          
    "Trusted_Connection=yes;"
)
```

---

## Running the App

Run the root application loop from your terminal:
```bash
python main.py
```

### Workflow Instructions:
1. **Dynamic Form Layouts:** The app automatically builds columns based on your live metadata state.
2. **Editing Fields:** Click any entry row inside the database grid to extract and map values up to the side panel. Make modifications and click **Save/Update Changes**.
3. **Data Deletions:** Select a row and click **Delete False Record**. Confirm the dialog alert to execute a direct, permanent wipe of that row.
4. **Form Clearing:** Use **Clear Selection** to unlock and reset data inputs across fields instantly.
