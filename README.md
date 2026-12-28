# End-to-End Business Intelligence Analytics Pipeline

A Python (pandas) pipeline that profiles, validates, integrates and analyses 12 related business tables covering sales, procurement, inventory and receivables.

## What the pipeline does
1. Profiles every table (rows, columns, duplicates, nulls, memory)
2. Cleans the data
3. Checks primary keys, foreign keys and stock consistency
4. Builds fact tables for sales, procurement, receivables, stock ledger and inventory
5. Engineers analytical features
6. Exports a data dictionary (`data_dictionary_complete.csv`)
7. Calculates executive KPIs and a supplier performance summary

## Dataset
605,141 rows across 12 tables.

| Area | Tables (rows) |
|---|---|
| Master data | branches (6), customers (500), products (30), suppliers (8) |
| Sales | so_header (20,000), so_lines (130,402) |
| Receivables | invoices (18,033), payments (19,257) |
| Procurement | po_header (24,000), po_lines (155,495) |
| Stock | inventory (180), stock_ledger (237,230) |

The only nulls found are 2,370 values in `po_header.received_date`.

## Headline KPIs (preliminary)
Read these together with **Data quality findings** below. 1 crore = 10 million.

| KPI | Value |
|---|---|
| Net sales revenue (excl. GST) | ₹2,295.9 crore |
| Gross profit | ₹495.0 crore |
| Gross margin | 21.56% |
| Average order value | ₹12.73 lakh |
| Procurement spend (excl. GST) | ₹31,202.7 crore |
| Estimated import duty | ₹2,955.7 crore |
| Supplier on-time delivery | 84.90% |
| Inventory valuation (cost) | ₹28,129.3 crore |
| Collection efficiency | 81.45% |
| Outstanding receivables | ₹587.3 crore |
| Stock ledger units in / out | 20,397,795 / 1,124,832 |

## Supplier summary

| Supplier | Type | Reliability score | Import duty % | Base spend (₹ crore) | Avg lead time (days) |
|---|---|---|---|---|---|
| Tianjin OEM Supplies | OEM | 3 | 5 | 4,026 | 28.5 |
| Shenzhen OEM Supplies | OEM | 5 | 8 | 3,944 | 19.5 |
| Hangzhou OEM Supplies | OEM | 4 | 5 | 3,925 | 26.5 |
| Shanghai Distributor Supplies | Distributor | 4 | 8 | 3,919 | 16.5 |
| Qingdao Distributor Supplies | Distributor | 3 | 15 | 3,911 | 10.5 |
| Suzhou Local Vendor Supplies | Local Vendor | 5 | 15 | 3,905 | 12.5 |
| Ningbo Distributor Supplies | Distributor | 3 | 8 | 3,803 | 18.5 |
| Guangzhou Local Vendor Supplies | Local Vendor | 5 | 12 | 3,772 | 10.5 |

- Spend is spread fairly evenly across the eight suppliers.
- Tianjin has the highest spend and the longest lead time.
- Some suppliers with short lead times carry higher import duty, so compare both before shifting orders.

## Data quality findings
- **Duplicate keys:** `invoices.invoice_id` and `payments.payment_id` are not unique. This may affect receivables and revenue figures.
- **Stock mismatches:** 14 of 180 product–branch combinations do not reconcile between inventory and the stock ledger.
- **Purchasing far exceeds sales:** procurement spend is about 13.6 times net sales, and ledger units in are about 18 times units out. This needs checking before the figures are used for decisions.
- **Referential integrity:** all foreign key checks passed with no orphan records.

## Recommended next steps
1. Investigate the duplicate invoice and payment IDs, then recalculate the KPIs.
2. Trace the 14 stock mismatches to their ledger movements.
3. Check units and quantity logic in purchase orders and the stock ledger.

## How to run
1. Install the libraries: `pip install pandas numpy`
2. Put the 12 CSV files (such as `branches.csv`) in the same folder as `pipeline.py`.
3. Run from that folder: `python pipeline.py`
