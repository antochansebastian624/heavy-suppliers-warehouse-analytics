# End-to-End Business Intelligence & SQL Analytics Pipeline

Product, inventory and warehouse analytics for a heavy-equipment spare-parts supplier.

## Team
- Scrum Master: (name)
- Members: (names and roles)

## Dataset
12 CSV tables: 6 branches, 500 customers, 30 products, 8 suppliers,
plus sales, purchase, invoice, payment and stock records.

## Progress
| Week | Work delivered | File |
|---|---|---|
| 1 | Data Foundation & Preparation | [Week 1 notebook](week-01_data_foundation.ipynb) |

## Week 1 summary
- Profiled all 12 tables and built a data dictionary
- Cleaned data types and text
- Checked keys, order totals, dates and stock records
- Built fact tables for sales, procurement, receivables, stock ledger and inventory

## Data issues found
- Stock is 177 to 854 times the maximum level in all 180 product-branch rows
- 9,364 delivered sales lines (per order and product) have no stock-out record
- Some cancelled orders appear in the stock ledger
- Some invoice and payment IDs are repeated

Stock-level results are provisional until these are resolved.

