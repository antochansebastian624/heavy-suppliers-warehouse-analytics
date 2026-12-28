# End-to-End Business Intelligence & SQL Analytics Pipeline

Product, inventory and warehouse analytics for a heavy-equipment spare-parts supplier.

## Team
- Scrum Master: (name)
- Members: (names and roles)

## Dataset
12 CSV tables: 6 branches, 500 customers, 30 products, 8 suppliers,
plus sales, purchase, invoice, payment and stock records.

## Progress
| Phase | Work delivered | File |
|---|---|---|
| Week 1 | Data Foundation & Preparation | [Week 1 notebook](week-01_data_foundation.ipynb) |
| Phase 1 (Weeks 1-3) | Foundation, exploration and first KPIs | [Phase 1 notebook](phase-1_foundation_and_kpis.ipynb) |

## Phase 1 summary
- Profiled all 12 tables and built a data dictionary
- Cleaned data types and text
- Checked keys, order totals, dates and stock records
- Built fact tables for sales, procurement, receivables, stock ledger and inventory
- Calculated the first KPIs

## First KPIs (orders from 2019-2024)
| KPI | Value |
|---|---|
| Net sales, delivered orders (excl. GST) | Rs 2,295.9 crore |
| Gross margin (at current product cost) | 21.56% |
| Average order value | Rs 12.73 lakh |
| Supplier on-time delivery | 84.90% |
| Collection efficiency (invoices with unique IDs) | 79.70% |

## Data issues found
- Stock is 177 to 854 times the maximum level in all 180 product-branch rows
- 9,364 delivered sales lines (per order and product) have no stock-out record
- Some cancelled orders appear in the stock ledger
- Some invoice and payment IDs are repeated

Stock-level results are provisional until these are resolved.

## How to run
1. Put the 12 CSV files in the same folder as the notebook.
2. Install the libraries: `pip install pandas matplotlib jupyter`
3. Open the notebook and choose **Run All**.
