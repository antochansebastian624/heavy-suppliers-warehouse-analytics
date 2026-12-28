# Heavy Equipment Suppliers & Warehouse ERP Analytics — Phase 1: Data Foundation & Exploration

## Project Overview
This project builds a reproducible **Data Foundation & Preparation pipeline** in Python (`pandas`) for a 12-table heavy machinery spare parts ERP and warehouse dataset (~607,000 total records). It transforms raw transactional exports across sales, procurement, inventory, and finance into validated, analysis-ready datasets and baseline executive KPIs.

---

## Key Objectives & Workflow

1. **Data Profiling & Structure Analysis**
   - Inspected row counts, column schemas, data types, duplicate records, and missing value distributions across all 12 source CSV tables.
   - Confirmed 0 missing values across 11 tables and isolated 2,370 null values in `purchase_orders_header.received_date` (corresponding to open/unreceived purchase orders).

2. **Data Cleaning & Quality Standardization**
   - Removed duplicate rows and standardized date columns (`order_date`, `delivery_date`, `received_date`) into proper `datetime` formats.
   - Parsed text-formatted physical attributes into numeric features (converting `branches.warehouse_capacity` from `"45230 sqft"` into a numeric `warehouse_capacity_sqft` field).

3. **Data Validation & Referential Integrity**
   - Executed foreign-key orphan checks across parent-child relationships to ensure reliable joins:
     - Sales Orders missing valid `customer_id`: **0**
     - Sales Order Lines missing valid `product_id`: **0**
     - Purchase Orders missing valid `supplier_id`: **0**

4. **Data Integration & Feature Engineering**
   - Merged `sales_orders_lines`, `sales_orders_header`, `products`, and `branches` into a unified **`sales_fact`** analytical table (`130,402` line items).
   - Engineered business metrics:
     - **`cogs`**: `quantity × unit_cost`
     - **`gross_profit`**: `line_total - cogs`
     - **`fulfillment_days`**: `(delivery_date - order_date)` in days

5. **Automated Data Dictionary Generation**
   - Programmatically generated **`data_dictionary.csv`**, documenting every table name, column name, data type, and null count across all 12 source tables for downstream analytics and BI modeling.

---

## Dataset Summary (12 ERP Tables)

| Table Name | Rows | Columns | Nulls | Role in Schema |
| :--- | :---: | :---: | :---: | :--- |
| `branches` | 6 | 13 | 0 | Warehouse & service center master |
| `customers` | 500 | 15 | 0 | B2B customer & credit profile master |
| `products` | 30 | 23 | 0 | Heavy machinery spare parts catalog |
| `suppliers` | 8 | 12 | 0 | Equipment suppliers & duty rate master |
| `inventory_master` | 180 | 8 | 0 | Current stock & reorder thresholds (30 SKUs × 6 branches) |
| `stock_ledger` | 237,230 | 9 | 0 | Granular `IN` / `OUT` warehouse movements |
| `sales_orders_header` | 20,000 | 11 | 0 | Sales order headers & fulfillment dates |
| `sales_orders_lines` | 130,402 | 9 | 0 | Line-item sales quantities & pricing |
| `invoices` | 18,033 | 10 | 0 | Customer billing & GST records |
| `payments` | 19,257 | 5 | 0 | Customer payment receipts |
| `purchase_orders_header` | 24,000 | 10 | 2,370 | Purchase order headers |
| `purchase_orders_lines` | 155,495 | 9 | 0 | Line-item procurement quantities & costs |

---

## First Executive KPIs (Active Orders)

| Metric | Result |
| :--- | ---: |
| **Total Net Revenue (Excl. GST)** | ₹22,958,987,430.00 |
| **Total Gross Profit** | ₹4,950,006,740.00 |
| **Gross Margin (%)** | 21.56% |
| **Total Active Orders** | 18,033 |
| **Average Delivery Time** | 8.1 days |
