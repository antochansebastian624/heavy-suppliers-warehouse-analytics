import os
import pandas as pd

# 1. SET YOUR FOLDER PATH & LOAD FILES
DATA_DIR = r"C:/Users/Sonia joseph/Documents/HeavySuppliersWarehouseDatasets"

branches = pd.read_csv(os.path.join(DATA_DIR, "branches.csv"))
customers = pd.read_csv(os.path.join(DATA_DIR, "customers.csv"))
products = pd.read_csv(os.path.join(DATA_DIR, "products.csv"))
suppliers = pd.read_csv(os.path.join(DATA_DIR, "suppliers.csv"))
inventory = pd.read_csv(os.path.join(DATA_DIR, "inventory_master.csv"))
stock_ledger = pd.read_csv(os.path.join(DATA_DIR, "stock_ledger.csv"))
so_header = pd.read_csv(os.path.join(DATA_DIR, "sales_orders_header.csv"))
so_lines = pd.read_csv(os.path.join(DATA_DIR, "sales_orders_lines.csv"))
invoices = pd.read_csv(os.path.join(DATA_DIR, "invoices.csv"))
payments = pd.read_csv(os.path.join(DATA_DIR, "payments.csv"))
po_header = pd.read_csv(os.path.join(DATA_DIR, "purchase_orders_header.csv"))
po_lines = pd.read_csv(os.path.join(DATA_DIR, "purchase_orders_lines.csv"))

tables = {
    "branches": branches, "customers": customers, "products": products,
    "suppliers": suppliers, "inventory": inventory, "stock_ledger": stock_ledger,
    "so_header": so_header, "so_lines": so_lines, "invoices": invoices,
    "payments": payments, "po_header": po_header, "po_lines": po_lines
}

# 2. DATA PROFILING
print("--- 1. DATA PROFILING ---")
for name, df in tables.items():
    print(f"{name:<14} | Rows: {df.shape[0]:<7} | Cols: {df.shape[1]:<3} | Nulls: {df.isnull().sum().sum()}")

# 3. DATA CLEANING
for name, df in tables.items():
    df.drop_duplicates(inplace=True)

so_header["order_date"] = pd.to_datetime(so_header["order_date"])
so_header["delivery_date"] = pd.to_datetime(so_header["delivery_date"])
po_header["order_date"] = pd.to_datetime(po_header["order_date"])
po_header["received_date"] = pd.to_datetime(po_header["received_date"])
branches["warehouse_capacity_sqft"] = branches["warehouse_capacity"].str.replace(" sqft", "").astype(float)

# 4. DATA VALIDATION
print("\n--- 2. DATA VALIDATION ---")
print("Orphan Sales Orders (missing customer):", (~so_header["customer_id"].isin(customers["customer_id"])).sum())
print("Orphan Sales Lines (missing product):  ", (~so_lines["product_id"].isin(products["product_id"])).sum())
print("Orphan Purchase Orders (missing supp): ", (~po_header["supplier_id"].isin(suppliers["supplier_id"])).sum())

# 5. INTEGRATION & FEATURE ENGINEERING
sales_fact = (
    so_lines
    .merge(so_header, on="so_id", how="left")
    .merge(products[["product_id", "product_name", "category", "unit_cost"]], on="product_id", how="left")
    .merge(branches[["branch_id", "branch_name", "region"]], on="branch_id", how="left")
)

sales_fact["cogs"] = sales_fact["quantity"] * sales_fact["unit_cost"]
sales_fact["gross_profit"] = sales_fact["line_total"] - sales_fact["cogs"]
sales_fact["fulfillment_days"] = (sales_fact["delivery_date"] - sales_fact["order_date"]).dt.days

# 6. EXPORT DATA DICTIONARY
dict_list = [
    {"Table": t_name, "Column": col, "Type": str(df[col].dtype), "Nulls": int(df[col].isnull().sum())}
    for t_name, df in tables.items()
    for col in df.columns
]
pd.DataFrame(dict_list).to_csv(os.path.join(DATA_DIR, "data_dictionary.csv"), index=False)
print("\nSaved 'data_dictionary.csv' inside your dataset folder!")

# 7. FIRST KPIs
print("\n--- 3. FIRST KPIs ---")
active_sales = sales_fact[sales_fact["order_status"] != "Cancelled"]
total_rev = active_sales["line_total"].sum()
total_profit = active_sales["gross_profit"].sum()

print(f"Total Net Revenue : ₹{total_rev:,.2f}")
print(f"Total Gross Profit: ₹{total_profit:,.2f}")
print(f"Gross Margin (%)  : {(total_profit / total_rev) * 100:.2f}%")
print(f"Total Orders      : {active_sales['so_id'].nunique():,}")
print(f"Avg Delivery Time : {active_sales['fulfillment_days'].mean():.1f} days")