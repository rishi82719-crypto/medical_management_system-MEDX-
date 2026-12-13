# 🩺 MEDX

**A Red & Green smart pharmacy console built with Streamlit, featuring a high-definition cursor-interactive 3D stage (capsule, tablet, and syrup bottle) and JSON-backed inventory, FEFO billing, expiry tracking, and customer purchase reports.**

**Live App:** https://medx-pharmacy-rishi-aditya.streamlit.app/

## Overview

**MEDX** upgrades a 12-feature terminal medical store system into a clean, sidebar-driven **Streamlit** web application while keeping full compatibility with `medical.json`. On the main counter, a cursor-reactive 3D WebGL stage lets you move your mouse to tilt, illuminate, orbit, and spin a glossy red-and-green capsule, an emerald-rimmed tablet, and a glass syrup bottle—with live stock inspection on click.

## Tech Stack

| Layer | Technology | Purpose |
| :--- | :--- | :--- |
| **UI Framework** | Streamlit | Sidebar navigation, forms, tables, metrics, and `.txt` downloads |
| **3D Cursor Stage** | Three.js (WebGL) + HTML5 Canvas fallback | High-definition cursor-driven capsule, tablet, and syrup models |
| **Backend Logic** | Python (`datetime`, `pathlib`, `json`) | Batch validation, FEFO sorting, discount billing, and reports |
| **Database** | `medical.json` | Lightweight local JSON storage for medicines and customers |

## All 12 Modules — Streamlit UI Examples

Every operation from the original terminal system is built into the MEDX Streamlit sidebar workspaces.

### 1. Add Medicine (`➕ Add / Restock / Delete`)

Fill in the **Add New Medicine** form and click **Add Medicine**. If the same medicine name and batch already exist with the same expiry date, MEDX automatically merges the stock (and optionally updates the MRP).

- **Example Input:** Name: `Paracetamol 500mg Tablet` | Batch: `PCM-201` | Quantity: `120` | MRP: `32.00` | Expiry: `2027-11-18`
- **UI Result:** Toast confirmation `Medicine 'Paracetamol 500mg Tablet' added successfully (ID: MED-A1B2).`

### 2. List All Medicines (`📦 Inventory`)

Displays the complete pharmacy stock in an interactive Streamlit table with live status badges (`🟢 In Stock`, `🟠 Near Expiry (<=30d)`, `🔴 Expired`, `🔴 Out of Stock`).

| ID | Name | Batch | Quantity | MRP | Expiry | Status |
| :--- | :--- | :--- | :---: | :---: | :--- | :--- |
| `MED-A1B2` | Paracetamol 500mg Tablet | `PCM-201` | 120 | 32.00 | 2027-11-18 | 🟢 In Stock |
| `MED-C3D4` | Benadryl Cough Syrup 100ml | `SYR-882` | 40 | 145.00 | 2026-12-31 | 🟠 Near Expiry (<=30d) |

### 3. Search Medicine (`📦 Inventory`)

Type any keyword (medicine name, batch number, or ID) into the search bar. Matching batches filter live and sort automatically by **nearest expiry date first**.

- **Example Search:** `para`
- **UI Result:** Instantly returns `Paracetamol 500mg Tablet (PCM-201)` ordered with the earliest-expiring batch at the top.

### 4. Sell Medicine (`🏥 Counter & POS`)

Uses **FEFO (First Expired, First Out)** so only non-expired, in-stock batches appear, ordered by nearest expiry. Choose a batch, set quantity and discount (`0%–20%`), optionally link a registered customer, and click **Complete Sale & Print Bill**.

- **Example Input:** Batch: `Paracetamol 500mg Tablet (PCM-201)` | Quantity: `5` | Discount: `10%` | Customer: `Aarav Sharma (9876543210)`
- **Generated Bill (displayed & downloadable as `.txt`):**

```text
------------- BILL -------------
Medicine : Paracetamol 500mg Tablet
Batch    : PCM-201
Quantity : 5
MRP      : 32.00
Subtotal : 160.00
Discount : 10.0% (-16.00)
--------------------------------
Total    : 144.00
--------------------------------
-----Thank You For Shopping-----
-------Keep Visiting Us---------
Customer : Aarav Sharma (9876543210)
```

### 5. Show Expired Medicines (`⚠️ Expiry Watch`)

Lists every batch whose expiry date is today or earlier under **🔴 Expired Medicines**, preventing accidental dispensing.

- **Example Output:** `MED-Z9K1 | Cough Relief Drops | Batch CRD-09 | Qty: 8 | MRP: 60.00 | Expiry: 2026-11-30`

### 6. Show Near-Expiry Medicines (`⚠️ Expiry Watch`)

Displays all active batches expiring within the **next 30 days** under **🟠 Near-Expiry (Next 30 Days)**, sorted from soonest to latest.

- **Example Output:** `MED-C3D4 | Benadryl Cough Syrup 100ml | Batch SYR-882 | Qty: 40 | MRP: 145.00 | Expiry: 2026-12-31`

### 7. Update Stock (`➕ Add / Restock / Delete`)

Select any non-expired batch from the dropdown, enter the quantity to add, optionally toggle **Update MRP?**, and submit. Expired batches are automatically blocked from restocking.

- **Example Input:** Batch: `Paracetamol 500mg Tablet (PCM-201)` | Add Quantity: `30` | New MRP: `35.00`
- **UI Result:** `Stock updated for 'Paracetamol 500mg Tablet' (Batch PCM-201). New quantity: 145.`

### 8. Delete Medicine (`➕ Add / Restock / Delete`)

Select a batch under **Delete Medicine Batch**, check the confirmation box, and click **Delete Batch** to permanently remove it from `medical.json`.

- **Example Input:** Select `Benadryl Cough Syrup 100ml (Batch SYR-882)` → Check confirmation → Click **Delete Batch**
- **UI Result:** Toast confirmation `Deleted 'Benadryl Cough Syrup 100ml' (Batch SYR-882) successfully!`

### 9. Add Customer (`👥 Customer Hub`)

Register a new customer using their name and numeric phone number. Duplicate phone numbers are automatically prevented.

- **Example Input:** Name: `Aarav Sharma` | Phone: `9876543210`
- **UI Result:** `Customer 'Aarav Sharma' added successfully (ID: CUS-X9Y8).`

### 10. List Customers (`👥 Customer Hub`)

Displays all registered customers in the **Customer Directory** table alongside their total purchase count.

| ID | Name | Phone | Purchases |
| :--- | :--- | :--- | :---: |
| `CUS-X9Y8` | Aarav Sharma | `9876543210` | 2 |
| `CUS-M4P2` | Priya Verma | `9123456789` | 1 |

### 11. View Customer (`👥 Customer Hub`)

Select any customer from the dropdown to inspect their **Customer ID**, **Total Purchases**, **Total Spent**, and complete purchase history table.

- **Example Selection:** `Aarav Sharma (9876543210) — CUS-X9Y8`
- **UI Result:** Metric cards (`Total Purchases: 1` | `Total Spent: 144.00`) + itemized purchase history table.

### 12. Print Customer Details (`👥 Customer Hub`)

Generates a formatted purchase report that you can preview inside Streamlit, save directly to disk as `customer_<phone>.txt`, or download with one click.

```text
======================================================================
MEDX PHARMACY - CUSTOMER PURCHASE REPORT
Generated on : 2026-12-13 15:48:00
======================================================================
Customer ID  : CUS-X9Y8
Name         : Aarav Sharma
Phone        : 9876543210
---------------------------------------------------------------------------
Date                 Medicine             Batch      Qty   MRP        Paid
---------------------------------------------------------------------------
2026-12-13 15:42:10  Paracetamol 500mg T  PCM-201    5     32.00      144.00
---------------------------------------------------------------------------
Total purchases: 1    Total spent: 144.00
======================================================================
```

## Quick Start (Run Locally)

### 1. Clone the repository

```bash
git clone [https://github.com/rishi82719-crypto/medical_management_system-MEDX-.git](https://github.com/rishi82719-crypto/medical_management_system-MEDX-.git)
cd medical_management_system-MEDX-
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the app

```bash
streamlit run final.py
```

Open the local URL printed in your terminal (usually `http://localhost:8501`). If `medical.json` is empty, click **Load Sample Pharmacy Data** in the sidebar to populate demo batches and customers.

## Project Structure

```text
medical_management_system-MEDX-/
├── final.py                # MEDX Streamlit UI & 3D cursor stage
├── medical_management.py   # Original terminal-based CLI version
├── medical.json            # Local JSON database for medicines & customers
├── requirements.txt        # Python dependencies
├── customer_<phone>.txt    # Generated customer purchase reports (on export)
└── README.md               # Project documentation
```

