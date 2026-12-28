# End-to-End Business Intelligence & SQL Analytics Pipeline

We study the data of a heavy-equipment spare-parts business with 6 branches, 30 products, 8 suppliers and 500 customers.

## Team
- Scrum Master: (name)
- Members: (names and roles)

## Phase 1 (Weeks 1-3): Foundation & Exploration
The goal was to understand the data and check whether it can be trusted.

1. **Data profiling:** checked 12 tables for size, missing values and repeated records.
2. **Data cleaning:** removed extra spaces, set date formats and turned text into numbers. No records were deleted.
3. **Data integration:** joined related tables into five views: sales, purchases, receivables, stock ledger and inventory.
4. **Feature engineering:** added new measures such as gross margin, delay days and outstanding amount.
5. **Data dictionary:** listed each column of the cleaned and combined tables with its type and a short description.
6. **First KPIs:** calculated the main figures below.

## First KPIs
Orders from 2019 to 2024. 1 crore = 10 million.

| KPI | Result |
|---|---|
| Net sales (delivered, without GST) | ₹2,295.9 crore |
| Gross margin (at current product cost) | 21.56% |
| Average order value | ₹12.73 lakh |
| Supplier on-time delivery | 84.90% |
| Collection efficiency (invoices with unique IDs) | 79.70% |

## What we learned
- Sales and purchase order totals add up correctly.
- Stock is 177 to 854 times the maximum level.
- Many orders do not match the stock ledger.
- Some invoice and payment IDs repeat.

Stock figures need confirmation before we rely on them.

## Files
- [Phase 1 notebook](phase-1_foundation_and_kpis.ipynb): code and results

## How to run
1. Put the 12 CSV files in the same folder as the notebook.
2. Run `pip install pandas matplotlib jupyter`
3. Open the notebook and choose **Run All**.

## Next phase
Fast and slow-moving products, ABC classification and demand trends.
