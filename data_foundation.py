"""Week 1: Data Foundation & Preparation.

Run from the repository root:  python week-01/data_foundation.py
Reads data/raw/*.csv. Writes reports to week-01/outputs and clean tables to data/processed.
Source rows are never deleted or edited in place; problems are flagged.
"""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW, PROCESSED = ROOT / "data" / "raw", ROOT / "data" / "processed"
OUT = ROOT / "week-01" / "outputs"
NAMES = ["branches", "customers", "products", "suppliers", "inventory_master", "stock_ledger",
         "sales_orders_header", "sales_orders_lines", "invoices", "payments",
         "purchase_orders_header", "purchase_orders_lines"]
KEYS = {"branches": ["branch_id"], "customers": ["customer_id"], "products": ["product_id"],
        "suppliers": ["supplier_id"], "inventory_master": ["product_id", "branch_id"],
        "stock_ledger": ["movement_id"], "sales_orders_header": ["so_id"],
        "sales_orders_lines": ["so_id", "line_number"], "invoices": ["invoice_id"],
        "payments": ["payment_id"], "purchase_orders_header": ["po_id"],
        "purchase_orders_lines": ["po_id", "line_number"]}
FOREIGN_KEYS = [
    ("customers", "branch_id", "branches"), ("inventory_master", "product_id", "products"),
    ("inventory_master", "branch_id", "branches"), ("stock_ledger", "product_id", "products"),
    ("stock_ledger", "branch_id", "branches"), ("sales_orders_header", "customer_id", "customers"),
    ("sales_orders_header", "branch_id", "branches"), ("sales_orders_lines", "so_id", "sales_orders_header"),
    ("sales_orders_lines", "product_id", "products"), ("invoices", "so_id", "sales_orders_header"),
    ("payments", "invoice_id", "invoices"), ("purchase_orders_header", "supplier_id", "suppliers"),
    ("purchase_orders_header", "branch_id", "branches"),
    ("purchase_orders_lines", "po_id", "purchase_orders_header"),
    ("purchase_orders_lines", "product_id", "products")]


def profile(tables):
    rows = []
    for name, df in tables.items():
        for col in df:
            s = df[col]
            numeric = pd.api.types.is_numeric_dtype(s)
            rows.append({"table": name, "column": col, "dtype": str(s.dtype), "rows": len(df),
                         "nulls": int(s.isna().sum()), "distinct": int(s.nunique()),
                         "min": s.min() if numeric else None, "max": s.max() if numeric else None,
                         "example": s.dropna().iloc[0]})
    return pd.DataFrame(rows)


def clean(raw):
    t = {name: df.copy() for name, df in raw.items()}
    for df in t.values():
        for col in df.select_dtypes(include=["object", "string"]):
            df[col] = df[col].str.strip()
        for col in df.columns:
            if col.endswith("_date") or col == "customer_since":
                df[col] = pd.to_datetime(df[col], format="%Y-%m-%d", errors="raise")
    b = t["branches"]
    b["warehouse_capacity_sqft"] = b.warehouse_capacity.str.extract(r"(\d+)", expand=False).astype(int)
    t["branches"] = b.drop(columns="warehouse_capacity")
    p = t["products"]
    p[["length_cm", "width_cm", "height_cm"]] = p.dimensions_cm.str.split("x", expand=True).astype(float)
    return t


def validate(t):
    checks = []

    def add(area, check, failed, total):
        checks.append({"area": area, "check": check, "failed": int(failed), "total": int(total),
                       "status": "PASS" if failed == 0 else "FAIL"})

    for name, key in KEYS.items():
        add("primary key", f"{name}: {'+'.join(key)} unique", t[name].duplicated(key).sum(), len(t[name]))
    for child, col, parent in FOREIGN_KEYS:
        add("foreign key", f"{child}.{col} exists in {parent}",
            (~t[child][col].isin(t[parent][col])).sum(), len(t[child]))

    for head, lines, key, value in [("sales_orders_header", "sales_orders_lines", "so_id", "total_order_value"),
                                    ("purchase_orders_header", "purchase_orders_lines", "po_id", "total_cost")]:
        h = t[head].set_index(key)
        total = t[lines].groupby(key).line_total.sum().reindex(h.index).fillna(0)
        add("arithmetic", f"{head}.{value} equals sum of lines", ((h[value] - total).abs() > 1).sum(), len(h))
        add("arithmetic", f"{head}.grand_total equals value + GST",
            ((h.grand_total - h[value] - h.total_gst_amount).abs() > 1).sum(), len(h))
    for lines, price in [("sales_orders_lines", "unit_price"), ("purchase_orders_lines", "unit_cost")]:
        d = t[lines]
        add("arithmetic", f"{lines}.line_total equals quantity x {price}",
            ((d.line_total - d.quantity * d[price]).abs() > 1).sum(), len(d))

    soh, poh = t["sales_orders_header"], t["purchase_orders_header"]
    add("dates", "sales delivery not before order", (soh.delivery_date < soh.order_date).sum(), len(soh))
    add("dates", "purchase receipt not before order", (poh.received_date < poh.order_date).sum(), len(poh))
    add("status", "received POs have a received date",
        ((poh.po_status == "Received") & poh.received_date.isna()).sum(), len(poh))
    inv, pay = t["invoices"], t["payments"]
    add("status", "no invoice for a cancelled sales order",
        inv.so_id.isin(soh.loc[soh.order_status == "Cancelled", "so_id"]).sum(), len(inv))
    add("payments", "payments on duplicated invoice IDs (cannot be matched safely)",
        pay.invoice_id.isin(inv.loc[inv.invoice_id.duplicated(), "invoice_id"]).sum(), len(pay))

    # Stock ledger: balance = previous balance +/- quantity, in file order.
    keys = ["product_id", "branch_id"]
    led = t["stock_ledger"].merge(t["inventory_master"][keys + ["opening_stock"]], on=keys, validate="m:1")
    delta = led.running_balance - led.groupby(keys).running_balance.shift().fillna(led.opening_stock)
    ok = (((led.movement_type == "IN") & (delta == led.quantity))
          | ((led.movement_type == "OUT") & (delta == -led.quantity))
          | ((led.movement_type == "ADJUSTMENT") & (delta.abs() == led.quantity)))
    add("stock", "ledger running balance is internally consistent", (~ok).sum(), len(led))
    last = t["stock_ledger"].groupby(keys).running_balance.last()
    im = t["inventory_master"].set_index(keys)
    add("stock", "current_stock equals last ledger balance", (im.current_stock != last.reindex(im.index)).sum(), len(im))
    add("stock", "current_stock within max_stock", (im.current_stock > im.max_stock).sum(), len(im))

    # Do orders and ledger postings agree?
    for lines, head, key, status, done, move in [
            ("sales_orders_lines", "sales_orders_header", "so_id", "order_status", "Delivered", "OUT"),
            ("purchase_orders_lines", "purchase_orders_header", "po_id", "po_status", "Received", "IN")]:
        ordered = t[lines].groupby([key, "product_id"]).quantity.sum().reset_index()
        ordered = ordered.merge(t[head][[key, status]], on=key, validate="m:1")
        posted = (t["stock_ledger"].query("movement_type == @move")
                  .groupby(["reference_id", "product_id"]).quantity.sum().rename("posted").reset_index()
                  .rename(columns={"reference_id": key}))
        j = ordered.merge(posted, on=[key, "product_id"], how="left", validate="1:1")
        good, cancelled = j[status] == done, j[status] == "Cancelled"
        add("stock", f"{done.lower()} order-product has a ledger {move} posting", (good & j.posted.isna()).sum(), good.sum())
        add("stock", f"posted {move} quantity equals {done.lower()} quantity",
            (good & j.posted.notna() & (j.posted != j.quantity)).sum(), (good & j.posted.notna()).sum())
        add("stock", f"cancelled order-product has no {move} posting",
            (cancelled & j.posted.notna()).sum(), cancelled.sum())
    return pd.DataFrame(checks)


def integrate(t):
    """Fact tables with engineered features. validate= guards against row fan-out."""
    product = t["products"][["product_id", "product_name", "category", "machine_type", "brand", "unit_cost"]]
    branch = t["branches"][["branch_id", "city", "region", "warehouse_type"]]

    head = t["sales_orders_header"][["so_id", "customer_id", "branch_id", "order_date", "order_status", "sales_channel"]]
    sales = (t["sales_orders_lines"].merge(head, on="so_id", validate="m:1")
             .merge(product, on="product_id", validate="m:1").merge(branch, on="branch_id", validate="m:1"))
    delivered = sales.order_status == "Delivered"
    sales["net_revenue"] = sales.line_total.where(delivered, 0)
    # Margin uses the product master cost, not historical cost.
    sales["gross_margin"] = (sales.line_total - sales.quantity * sales.unit_cost).where(delivered, 0)
    sales["order_month"] = sales.order_date.dt.strftime("%Y-%m")

    head = t["purchase_orders_header"][["po_id", "supplier_id", "branch_id", "order_date",
                                        "expected_delivery_date", "received_date", "po_status"]]
    buy = (t["purchase_orders_lines"].rename(columns={"unit_cost": "po_unit_cost"})
           .merge(head, on="po_id", validate="m:1")
           .merge(product.drop(columns="unit_cost"), on="product_id", validate="m:1")
           .merge(t["suppliers"][["supplier_id", "supplier_name", "supplier_type", "import_duty_rate"]],
                  on="supplier_id", validate="m:1"))
    buy["lead_time_actual_days"] = (buy.received_date - buy.order_date).dt.days
    buy["delay_days"] = (buy.received_date - buy.expected_delivery_date).dt.days
    buy["on_time"] = (buy.delay_days <= 0).where(buy.received_date.notna())

    inv, pay = t["invoices"].copy(), t["payments"]
    inv["invoice_key"] = inv.invoice_id + "|" + inv.so_id
    inv["ambiguous_id"] = inv.invoice_id.duplicated(keep=False)
    paid = pay.groupby("invoice_id").agg(paid_amount=("payment_amount", "sum"),
                                         last_payment_date=("payment_date", "max"))
    ar = inv.merge(paid, on="invoice_id", how="left", validate="m:1")
    # Payments on a shared invoice ID are left unallocated rather than guessed.
    ar.loc[ar.ambiguous_id, ["paid_amount", "last_payment_date"]] = None
    ar.loc[~ar.ambiguous_id, "paid_amount"] = ar.loc[~ar.ambiguous_id, "paid_amount"].fillna(0)
    ar["outstanding"] = ar.grand_total - ar.paid_amount
    ar["days_to_last_payment"] = (ar.last_payment_date - ar.invoice_date).dt.days

    ledger = t["stock_ledger"].copy()
    keys = ["product_id", "branch_id"]
    ledger = ledger.merge(t["inventory_master"][keys + ["opening_stock"]], on=keys, validate="m:1")
    previous = ledger.groupby(keys).running_balance.shift().fillna(ledger.opening_stock)
    ledger["signed_quantity"] = (ledger.running_balance - previous).astype(int)

    stock = (t["inventory_master"].merge(product, on="product_id", validate="m:1")
             .merge(branch, on="branch_id", validate="m:1"))
    stock["stock_value_cost"] = stock.current_stock * stock.unit_cost
    stock["stock_to_max_ratio"] = stock.current_stock / stock.max_stock
    return {"fact_sales": sales, "fact_procurement": buy, "fact_receivables": ar,
            "fact_stock_ledger": ledger.drop(columns="opening_stock"), "fact_inventory": stock}


def dictionary(t, facts):
    special = {"invoice_key": "invoice_id|so_id; unique substitute key", "ambiguous_id": "invoice_id is shared by several orders",
               "net_revenue": "line_total if delivered, else 0 (excl. GST)", "gross_margin": "net revenue less quantity x master unit_cost",
               "signed_quantity": "change in running balance", "delay_days": "received minus expected date",
               "on_time": "received on or before expected date", "outstanding": "grand_total less paid; blank if ambiguous",
               "stock_to_max_ratio": "current_stock / max_stock", "stock_value_cost": "current_stock x unit_cost",
               "warehouse_capacity_sqft": "warehouse capacity in square feet"}
    rows = [{"table": n, "column": c, "dtype": str(df[c].dtype),
             "description": special.get(c, c.replace("_", " "))}
            for n, df in {**t, **facts}.items() for c in df]
    return pd.DataFrame(rows)


def main():
    missing = [n for n in NAMES if not (RAW / f"{n}.csv").exists()]
    if missing:
        raise SystemExit(f"Put these CSV files in {RAW}: {', '.join(missing)}")
    OUT.mkdir(parents=True, exist_ok=True)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    raw = {n: pd.read_csv(RAW / f"{n}.csv") for n in NAMES}
    profile(raw).to_csv(OUT / "data_profile.csv", index=False)
    tables = clean(raw)
    checks = validate(tables)
    checks.to_csv(OUT / "validation_report.csv", index=False)
    facts = integrate(tables)
    for name, df in {**tables, **facts}.items():
        df.to_csv(PROCESSED / f"{name}.csv", index=False)
    dictionary(tables, facts).to_csv(OUT / "data_dictionary.csv", index=False)

    print(checks.to_string(index=False))
    print({n: df.shape for n, df in facts.items()})


if __name__ == "__main__":
    main()
