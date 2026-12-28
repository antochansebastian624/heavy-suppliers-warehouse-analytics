# Week 1: Data Foundation & Preparation

## Outputs
- `outputs/data_profile.csv`: type, nulls, distinct values and range for every source column
- `outputs/validation_report.csv`: key, arithmetic, date, status, payment and stock checks
- `outputs/data_dictionary.csv`: columns of the cleaned and fact tables (most descriptions come from column names; review them)
- `data/processed/` (created by the script): 12 cleaned tables and 5 fact tables

## Cleaning and features
- Text trimmed, dates typed, warehouse capacity and product dimensions converted to numbers.
- No source rows deleted. Problems are flagged.
- Payments on shared invoice IDs are left unallocated.
- Added revenue, gross margin (at current master cost), purchase lead time and delay, outstanding receivables, signed stock movement and stock-to-maximum ratio.

## What passed
Foreign keys, order arithmetic, order/delivery date sequence, and the ledger's internal running balance.

## Issues to resolve with the data owner
| Issue | Size | Effect |
|---|---|---|
| Stock far above maximum | All 180 product–branch rows, 177x to 854x | Overstock, turnover, aging and space results are unreliable |
| Purchases far exceed sales | About 24.9M units ordered vs 1.37M sold (includes cancelled) | Likely cause of the stock levels |
| Delivered sales lines with no ledger OUT | 9,364 of 104,418 | Ledger understates demand |
| Received purchase lines with no ledger IN | 11,138 of 124,417 | Ledger understates receipts |
| Posted quantity differs from order | 2,262 sales, 2,685 purchases | Ledger and orders disagree |
| Cancelled orders posted to ledger | 1,266 sales, 1,526 purchases | Stock moves that should not exist |
| Current stock differs from last ledger balance | 14 of 180 | Two sources disagree |
| Duplicate IDs | 197 invoice rows, 202 payment rows; 417 payments hit a shared invoice ID | Receivables cannot be fully matched |

## Working rule for next week
Use sales order lines (delivered) for demand. Treat stock-level and ledger results as provisional until the issues above are answered.
