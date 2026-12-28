import os
import warnings
import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")


# ==============================================================================
# 0. LOAD ALL 12 DATASETS
# ==============================================================================
DATA_DIR = "."  # Update path if files are in a subfolder

files = {
    "branches": "branches.csv",
    "customers": "customers.csv",
    "products": "products.csv",
    "suppliers": "suppliers.csv",
    "inventory": "inventory_master.csv",
    "stock_ledger": "stock_ledger.csv",
    "so_header": "sales_orders_header.csv",
    "so_lines": "sales_orders_lines.csv",
    "invoices": "invoices.csv",
    "payments": "payments.csv",
    "po_header": "purchase_orders_header.csv",
    "po_lines": "purchase_orders_lines.csv",
}
DATA_DIR = r"C:\Users\Sonia joseph\Documents\HeavySuppliersWarehouseDatasets"

dfs = {
    name: pd.read_csv(os.path.join(DATA_DIR, fname))
    for name, fname in files.items()
}

# ==============================================================================
# 1. DATA PROFILING & STRUCTURE ANALYSIS
# ==============================================================================
print("=" * 80)
print("1. DATA PROFILING & STRUCTURE ANALYSIS (ALL 12 TABLES)")
print("=" * 80)

profile_records = []
for name, df in dfs.items():
    null_cols = df.isnull().sum()
    null_summary = {col: int(cnt) for col, cnt in null_cols.items() if cnt > 0}
    profile_records.append({
        "table": name,
        "rows": df.shape[0],
        "columns": df.shape[1],
        "duplicate_rows": int(df.duplicated().sum()),
        "total_nulls": int(df.isnull().sum().sum()),
        "columns_with_nulls": str(null_summary) if null_summary else "None",
        "memory_mb": round(df.memory_usage(deep=True).sum() / (1024**2), 3),
    })

profile_df = pd.DataFrame(profile_records)
print(profile_df.to_string(index=False))

# ==============================================================================
# 2. DATA CLEANING & QUALITY IMPROVEMENT
# ==============================================================================
print("\n" + "=" * 80)
print("2. DATA CLEANING & QUALITY IMPROVEMENT")
print("=" * 80)

# 2.1 Trim whitespace & drop exact duplicate rows across all 12 tables
for name, df in dfs.items():
    str_cols = df.select_dtypes(include=["object"]).columns
    for col in str_cols:
        df[col] = df[col].astype(str).str.strip().replace({"nan": np.nan, "None": np.nan})
    dfs[name] = df.drop_duplicates().copy()

# 2.2 Parse Date Columns
date_cols_map = {
    "customers": ["customer_since", "last_purchase_date"],
    "products": ["last_purchase_date"],
    "stock_ledger": ["movement_date"],
    "so_header": ["order_date", "delivery_date"],
    "invoices": ["invoice_date", "due_date"],
    "payments": ["payment_date"],
    "po_header": ["order_date", "expected_delivery_date", "received_date"],
}
for table, cols in date_cols_map.items():
    for col in cols:
        dfs[table][col] = pd.to_datetime(dfs[table][col], errors="coerce")

# 2.3 Domain-Specific Parsing & Type Normalization
# Branches: Parse 'warehouse_capacity' ("45230 sqft" -> 45230.0) & boolean service center
dfs["branches"]["warehouse_capacity_sqft"] = (
    dfs["branches"]["warehouse_capacity"]
    .str.replace("sqft", "", case=False, regex=False)
    .str.strip()
    .astype(float)
)
dfs["branches"]["has_service_center"] = dfs["branches"]["service_center_available"].map({"Yes": 1, "No": 0})

# Customers & Suppliers: Pad 6-digit pincodes as strings
dfs["customers"]["pincode"] = dfs["customers"]["pincode"].astype(str).str.zfill(6)
dfs["suppliers"]["pincode"] = dfs["suppliers"]["pincode"].astype(str).str.zfill(6)

# Products: Parse 'dimensions_cm' ("40x25x25") into length, width, height, and cubic volume
dims = dfs["products"]["dimensions_cm"].str.split("x", expand=True).astype(float)
dfs["products"]["length_cm"] = dims[0]
dfs["products"]["width_cm"] = dims[1]
dfs["products"]["height_cm"] = dims[2]
dfs["products"]["volume_cm3"] = dims[0] * dims[1] * dims[2]

# ==============================================================================
# 3. DATA VALIDATION & CONSISTENCY CHECKS
# ==============================================================================
print("\n" + "=" * 80)
print("3. DATA VALIDATION & CONSISTENCY CHECKS")
print("=" * 80)

# 3.1 Primary Key Uniqueness
pk_checks = {
    "branches": "branch_id",
    "customers": "customer_id",
    "products": "product_id",
    "suppliers": "supplier_id",
    "stock_ledger": "movement_id",
    "so_header": "so_id",
    "invoices": "invoice_id",
    "payments": "payment_id",
    "po_header": "po_id",
}
for table, pk in pk_checks.items():
    print(f"PK Unique Check [{table}.{pk}]: {dfs[table][pk].is_unique}")

# 3.2 Referential Integrity (Foreign Key Orphans)
fk_checks = [
    ("so_header", "customer_id", "customers", "customer_id"),
    ("so_header", "branch_id", "branches", "branch_id"),
    ("so_lines", "so_id", "so_header", "so_id"),
    ("so_lines", "product_id", "products", "product_id"),
    ("invoices", "so_id", "so_header", "so_id"),
    ("payments", "invoice_id", "invoices", "invoice_id"),
    ("po_header", "supplier_id", "suppliers", "supplier_id"),
    ("po_header", "branch_id", "branches", "branch_id"),
    ("po_lines", "po_id", "po_header", "po_id"),
    ("po_lines", "product_id", "products", "product_id"),
    ("inventory", "product_id", "products", "product_id"),
    ("inventory", "branch_id", "branches", "branch_id"),
    ("stock_ledger", "product_id", "products", "product_id"),
    ("stock_ledger", "branch_id", "branches", "branch_id"),
]
for child_t, child_k, parent_t, parent_k in fk_checks:
    orphans = (~dfs[child_t][child_k].isin(dfs[parent_t][parent_k])).sum()
    print(f"FK Orphan Check [{child_t}.{child_k} -> {parent_t}.{parent_k}]: {orphans} orphans")

# 3.3 Stock Ledger Reconciliation vs. Inventory Master
# Check if the latest running_balance in stock_ledger matches current_stock in inventory_master
latest_ledger = (
    dfs["stock_ledger"]
    .sort_values(["product_id", "branch_id", "movement_date"])
    .groupby(["product_id", "branch_id"], as_index=False)
    .last()[["product_id", "branch_id", "running_balance"]]
)
inv_recon = dfs["inventory"].merge(latest_ledger, on=["product_id", "branch_id"], how="left")
inv_recon["stock_variance"] = inv_recon["current_stock"] - inv_recon["running_balance"]
print(f"\nInventory vs. Stock Ledger Mismatches: {(inv_recon['stock_variance'] != 0).sum()} of {len(inv_recon)} SKUs")
print(inv_recon[["product_id", "branch_id", "opening_stock", "running_balance", "current_stock", "stock_variance"]].head(5).to_string(index=False))

# ==============================================================================
# 4. DATA INTEGRATION & DATASET MERGING
# ==============================================================================
print("\n" + "=" * 80)
print("4. DATA INTEGRATION & DATASET MERGING")
print("=" * 80)

# 4.1 Sales Fact Mart (SO Lines + SO Header + Customer + Product + Branch)
sales_fact = (
    dfs["so_lines"]
    .merge(dfs["so_header"], on="so_id", how="left", suffixes=("_line", "_header"))
    .merge(
        dfs["customers"][["customer_id", "customer_type", "industry_segment", "payment_terms", "credit_limit", "customer_rating"]],
        on="customer_id",
        how="left",
        suffixes=("", "_cust_master"),
    )
    .merge(
        dfs["products"][["product_id", "product_name", "category", "machine_type", "brand", "unit_cost", "criticality_level"]],
        on="product_id",
        how="left",
    )
    .merge(
        dfs["branches"][["branch_id", "branch_name", "city", "state", "region", "warehouse_type"]],
        on="branch_id",
        how="left",
    )
)

# 4.2 Procurement Fact Mart (PO Lines + PO Header + Supplier + Product + Branch)
procurement_fact = (
    dfs["po_lines"]
    .merge(dfs["po_header"], on="po_id", how="left")
    .merge(
        dfs["suppliers"][["supplier_id", "supplier_name", "supplier_type", "city", "province", "region", "lead_time_days", "reliability_score", "import_duty_rate"]],
        on="supplier_id",
        how="left",
        suffixes=("", "_supplier"),
    )
    .merge(
        dfs["products"][["product_id", "product_name", "category", "brand", "criticality_level"]],
        on="product_id",
        how="left",
    )
    .merge(
        dfs["branches"][["branch_id", "branch_name", "region"]],
        on="branch_id",
        how="left",
        suffixes=("_supplier", "_branch"),
    )
)

# 4.3 Accounts Receivable (AR) Fact Table (Invoices + Aggregated Payments)
payments_agg = (
    dfs["payments"]
    .groupby("invoice_id", as_index=False)
    .agg(
        total_paid=("payment_amount", "sum"),
        payment_count=("payment_id", "count"),
        first_payment_date=("payment_date", "min"),
        last_payment_date=("payment_date", "max"),
    )
)
ar_fact = dfs["invoices"].merge(payments_agg, on="invoice_id", how="left")
ar_fact["total_paid"] = ar_fact["total_paid"].fillna(0.0)
ar_fact["payment_count"] = ar_fact["payment_count"].fillna(0).astype(int)

# 4.4 Stock Movement Ledger Enriched (Stock Ledger + Product + Branch)
ledger_fact = (
    dfs["stock_ledger"]
    .merge(dfs["products"][["product_id", "product_name", "category", "unit_cost", "unit_price"]], on="product_id", how="left")
    .merge(dfs["branches"][["branch_id", "branch_name", "region"]], on="branch_id", how="left")
)

# 4.5 Inventory Master Enriched (Inventory + Product + Branch + Ledger Activity Summary)
ledger_summary = (
    dfs["stock_ledger"]
    .groupby(["product_id", "branch_id", "movement_type"], as_index=False)["quantity"]
    .sum()
    .pivot(index=["product_id", "branch_id"], columns="movement_type", values="quantity")
    .reset_index()
    .rename(columns={"IN": "total_units_in", "OUT": "total_units_out"})
)

inventory_fact = (
    dfs["inventory"]
    .merge(dfs["products"][["product_id", "product_name", "category", "unit_cost", "unit_price", "lead_time_days"]], on="product_id", how="left")
    .merge(dfs["branches"][["branch_id", "branch_name", "region"]], on="branch_id", how="left")
    .merge(ledger_summary, on=["product_id", "branch_id"], how="left")
)
inventory_fact[["total_units_in", "total_units_out"]] = inventory_fact[["total_units_in", "total_units_out"]].fillna(0)

print(f"Integrated Sales Fact Shape:       {sales_fact.shape}")
print(f"Integrated Procurement Fact Shape: {procurement_fact.shape}")
print(f"Integrated AR Fact Shape:          {ar_fact.shape}")
print(f"Integrated Stock Ledger Shape:     {ledger_fact.shape}")
print(f"Integrated Inventory Fact Shape:   {inventory_fact.shape}")

# ==============================================================================
# 5. FEATURE ENGINEERING FOR ANALYTICS
# ==============================================================================
print("\n" + "=" * 80)
print("5. FEATURE ENGINEERING FOR ANALYTICS")
print("=" * 80)

# 5.1 Sales & Margin Features
sales_fact["line_cogs"] = sales_fact["quantity"] * sales_fact["unit_cost"]
sales_fact["line_gross_profit"] = sales_fact["line_total"] - sales_fact["line_cogs"]
sales_fact["line_gross_margin_pct"] = np.where(
    sales_fact["line_total"] > 0,
    (sales_fact["line_gross_profit"] / sales_fact["line_total"]) * 100,
    0.0,
)
sales_fact["fulfillment_days"] = (sales_fact["delivery_date"] - sales_fact["order_date"]).dt.days
sales_fact["order_year"] = sales_fact["order_date"].dt.year
sales_fact["order_month"] = sales_fact["order_date"].dt.to_period("M").astype(str)

# 5.2 Procurement, Import Duty & Supplier Lead Time Features
procurement_fact["estimated_import_duty"] = procurement_fact["line_total"] * (procurement_fact["import_duty_rate"] / 100.0)
procurement_fact["landed_line_cost"] = procurement_fact["line_total"] + procurement_fact["estimated_import_duty"]
procurement_fact["actual_lead_time_days"] = (procurement_fact["received_date"] - procurement_fact["order_date"]).dt.days
procurement_fact["delivery_delay_days"] = (procurement_fact["received_date"] - procurement_fact["expected_delivery_date"]).dt.days
procurement_fact["is_on_time_delivery"] = np.where(
    procurement_fact["received_date"].notnull() & (procurement_fact["delivery_delay_days"] <= 0),
    1,
    0,
)

# 5.3 Stock Ledger Signed Quantities & Movement Value
ledger_fact["signed_quantity"] = np.where(
    ledger_fact["movement_type"] == "IN",
    ledger_fact["quantity"],
    -ledger_fact["quantity"],
)
ledger_fact["movement_cost_value"] = ledger_fact["quantity"] * ledger_fact["unit_cost"]

# 5.4 Inventory Health & Turnover Features
inventory_fact["net_ledger_change"] = inventory_fact["total_units_in"] - inventory_fact["total_units_out"]
inventory_fact["stock_valuation_cost"] = inventory_fact["current_stock"] * inventory_fact["unit_cost"]
inventory_fact["stock_status"] = np.select(
    [
        inventory_fact["current_stock"] <= inventory_fact["safety_stock"],
        inventory_fact["current_stock"] <= inventory_fact["reorder_level"],
        inventory_fact["current_stock"] > inventory_fact["max_stock"],
    ],
    ["Critical (Below Safety)", "Reorder Needed", "Overstocked"],
    default="Healthy",
)

# 5.5 Accounts Receivable (AR) Features
ar_fact["outstanding_balance"] = (ar_fact["grand_total"] - ar_fact["total_paid"]).clip(lower=0)
ar_fact["days_to_first_payment"] = (ar_fact["first_payment_date"] - ar_fact["invoice_date"]).dt.days
ar_fact["days_past_due_at_payment"] = (ar_fact["last_payment_date"] - ar_fact["due_date"]).dt.days

print("Feature engineering completed across all 5 analytical fact tables.")

# ==============================================================================
# 6. DATA DICTIONARY & DOCUMENTATION
# ==============================================================================
print("\n" + "=" * 80)
print("6. DATA DICTIONARY & DOCUMENTATION")
print("=" * 80)

all_tables = {
    **dfs,
    "sales_fact (integrated)": sales_fact,
    "procurement_fact (integrated)": procurement_fact,
    "ar_fact (integrated)": ar_fact,
    "ledger_fact (integrated)": ledger_fact,
    "inventory_fact (integrated)": inventory_fact,
}

dict_rows = []
for table_name, df in all_tables.items():
    for col in df.columns:
        non_null = df[col].dropna()
        sample_val = non_null.iloc[0] if len(non_null) > 0 else None
        dict_rows.append({
            "table_name": table_name,
            "column_name": col,
            "data_type": str(df[col].dtype),
            "null_count": int(df[col].isnull().sum()),
            "null_pct": round(df[col].isnull().mean() * 100, 2),
            "unique_count": int(df[col].nunique(dropna=True)),
            "sample_value": str(sample_val),
        })

data_dictionary = pd.DataFrame(dict_rows)
data_dictionary.to_csv("data_dictionary_complete.csv", index=False)
print(f"Complete Data Dictionary exported ({len(data_dictionary)} columns across {len(all_tables)} tables) -> 'data_dictionary_complete.csv'")

# ==============================================================================
# 7. FIRST KPIs (END-TO-END SUPPLY CHAIN, SALES & FINANCE BASELINE)
# ==============================================================================
print("\n" + "=" * 80)
print("7. FIRST KPIs (EXECUTIVE BASELINE METRICS)")
print("=" * 80)

active_sales = sales_fact[sales_fact["order_status"] != "Cancelled"]
received_po_header = dfs["po_header"][dfs["po_header"]["po_status"] == "Received"].copy()
received_po_header["delay_days"] = (received_po_header["received_date"] - received_po_header["expected_delivery_date"]).dt.days

total_rev = active_sales["line_total"].sum()
total_gp = active_sales["line_gross_profit"].sum()
total_po_spend = procurement_fact[procurement_fact["po_status"] != "Cancelled"]["line_total"].sum()
total_import_duty = procurement_fact[procurement_fact["po_status"] != "Cancelled"]["estimated_import_duty"].sum()

kpis = {
    "Total Net Sales Revenue (Excl. GST)": f"₹{total_rev:,.2f}",
    "Total Gross Profit": f"₹{total_gp:,.2f}",
    "Gross Margin (%)": f"{(total_gp / total_rev) * 100:.2f}%",
    "Average Order Value (AOV)": f"₹{total_rev / active_sales['so_id'].nunique():,.2f}",
    "Total Procurement Spend (Excl. GST)": f"₹{total_po_spend:,.2f}",
    "Estimated Import Duty Burden": f"₹{total_import_duty:,.2f}",
    "Supplier On-Time Delivery Rate": f"{(received_po_header['delay_days'] <= 0).mean() * 100:.2f}%",
    "Total Ledger Stock-IN Units": f"{dfs['stock_ledger'].loc[dfs['stock_ledger']['movement_type'] == 'IN', 'quantity'].sum():,}",
    "Total Ledger Stock-OUT Units": f"{dfs['stock_ledger'].loc[dfs['stock_ledger']['movement_type'] == 'OUT', 'quantity'].sum():,}",
    "Current Inventory Valuation (Cost)": f"₹{inventory_fact['stock_valuation_cost'].sum():,.2f}",
    "AR Collection Efficiency (%)": f"{(ar_fact['total_paid'].sum() / ar_fact['grand_total'].sum()) * 100:.2f}%",
    "Total Outstanding AR Balance": f"₹{ar_fact['outstanding_balance'].sum():,.2f}",
}

for k, v in kpis.items():
    print(f"{k:<38}: {v}")

print("\n--- Supplier Performance & Spend Summary ---")
supplier_summary = (
    procurement_fact[procurement_fact["po_status"] != "Cancelled"]
    .groupby(["supplier_id", "supplier_name", "supplier_type", "reliability_score", "import_duty_rate"], as_index=False)
    .agg(
        total_pos=("po_id", "nunique"),
        units_ordered=("quantity", "sum"),
        base_spend=("line_total", "sum"),
        est_import_duty=("estimated_import_duty", "sum"),
        avg_lead_time=("actual_lead_time_days", "mean"),
    )
    .sort_values("base_spend", ascending=False)
)
print(supplier_summary.to_string(index=False))