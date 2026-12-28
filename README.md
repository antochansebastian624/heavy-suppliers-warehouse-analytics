# heavy-suppliers-warehouse-analytics
Phase 1 Data Foundation, Validation, and Baseline KPIs for Heavy Machinery ERP Data
1. DATA PROFILING & STRUCTURE ANALYSIS (ALL 12 TABLES)
================================================================================
       table   rows  columns  duplicate_rows  total_nulls      columns_with_nulls  memory_mb
    branches      6       13               0            0                    None      0.003
   customers    500       15               0            0                    None      0.289
    products     30       23               0            0                    None      0.022
   suppliers      8       12               0            0                    None      0.004
   inventory    180        8               0            0                    None      0.034
stock_ledger 237230        9               0            0                    None     91.759
   so_header  20000       11               0            0                    None      9.193
    so_lines 130402        9               0            0                    None     20.768
    invoices  18033       10               0            0                    None      7.279
    payments  19257        5               0            0                    None      4.434
   po_header  24000       10               0         2370 {'received_date': 2370}      9.715
    po_lines 155495        9               0            0                    None     24.765

================================================================================
2. DATA CLEANING & QUALITY IMPROVEMENT
================================================================================

================================================================================
3. DATA VALIDATION & CONSISTENCY CHECKS
================================================================================
PK Unique Check [branches.branch_id]: True
PK Unique Check [customers.customer_id]: True
PK Unique Check [products.product_id]: True
PK Unique Check [suppliers.supplier_id]: True
PK Unique Check [stock_ledger.movement_id]: True
PK Unique Check [so_header.so_id]: True
PK Unique Check [invoices.invoice_id]: False
PK Unique Check [payments.payment_id]: False
PK Unique Check [po_header.po_id]: True
FK Orphan Check [so_header.customer_id -> customers.customer_id]: 0 orphans
FK Orphan Check [so_header.branch_id -> branches.branch_id]: 0 orphans
FK Orphan Check [so_lines.so_id -> so_header.so_id]: 0 orphans
FK Orphan Check [so_lines.product_id -> products.product_id]: 0 orphans
FK Orphan Check [invoices.so_id -> so_header.so_id]: 0 orphans
FK Orphan Check [payments.invoice_id -> invoices.invoice_id]: 0 orphans
FK Orphan Check [po_header.supplier_id -> suppliers.supplier_id]: 0 orphans
FK Orphan Check [po_header.branch_id -> branches.branch_id]: 0 orphans
FK Orphan Check [po_lines.po_id -> po_header.po_id]: 0 orphans
FK Orphan Check [po_lines.product_id -> products.product_id]: 0 orphans
FK Orphan Check [inventory.product_id -> products.product_id]: 0 orphans
FK Orphan Check [inventory.branch_id -> branches.branch_id]: 0 orphans
FK Orphan Check [stock_ledger.product_id -> products.product_id]: 0 orphans
FK Orphan Check [stock_ledger.branch_id -> branches.branch_id]: 0 orphans

Inventory vs. Stock Ledger Mismatches: 14 of 180 SKUs
product_id branch_id  opening_stock  running_balance  current_stock  stock_variance
      P001    DEL001            196           115928         115928               0
      P001    PUN001            198           109389         109389               0
      P001    CHN001            187            99373          99373               0
      P001    HYD001            226           108772         108772               0
      P001    KOL001            263           103808         103808               0

================================================================================
4. DATA INTEGRATION & DATASET MERGING
================================================================================
Integrated Sales Fact Shape:       (130402, 35)
Integrated Procurement Fact Shape: (155495, 32)
Integrated AR Fact Shape:          (18033, 14)
Integrated Stock Ledger Shape:     (237230, 15)
Integrated Inventory Fact Shape:   (180, 18)

================================================================================
5. FEATURE ENGINEERING FOR ANALYTICS
================================================================================
Feature engineering completed across all 5 analytical fact tables.

================================================================================
6. DATA DICTIONARY & DOCUMENTATION
================================================================================
Complete Data Dictionary exported (273 columns across 17 tables) -> 'data_dictionary_complete.csv'

================================================================================
7. FIRST KPIs (EXECUTIVE BASELINE METRICS)
================================================================================
Total Net Sales Revenue (Excl. GST)   : ₹22,958,987,430.00
Total Gross Profit                    : ₹4,950,006,740.00
Gross Margin (%)                      : 21.56%
Average Order Value (AOV)             : ₹1,273,165.17
Total Procurement Spend (Excl. GST)   : ₹312,027,429,107.70
Estimated Import Duty Burden          : ₹29,556,724,332.57
Supplier On-Time Delivery Rate        : 84.90%
Total Ledger Stock-IN Units           : 20,397,795
Total Ledger Stock-OUT Units          : 1,124,832
Current Inventory Valuation (Cost)    : ₹281,292,677,410.00
AR Collection Efficiency (%)          : 81.45%
Total Outstanding AR Balance          : ₹5,872,814,992.78

--- Supplier Performance & Spend Summary ---
supplier_id                   supplier_name supplier_type  reliability_score  import_duty_rate  total_pos  units_ordered   base_spend  est_import_duty  avg_lead_time
    SUP0005            Tianjin OEM Supplies           OEM                  3                 5       2754        2875531 4.025602e+10     2.012801e+09      28.478623
    SUP0001           Shenzhen OEM Supplies           OEM                  5                 8       2653        2802989 3.943916e+10     3.155133e+09      19.479017
    SUP0008           Hangzhou OEM Supplies           OEM                  4                 5       2722        2777131 3.924610e+10     1.962305e+09      26.539962
    SUP0003   Shanghai Distributor Supplies   Distributor                  4                 8       2723        2797645 3.918878e+10     3.135102e+09      16.525272
    SUP0006    Qingdao Distributor Supplies   Distributor                  3                15       2752        2841711 3.911108e+10     5.866662e+09      10.481349
    SUP0007    Suzhou Local Vendor Supplies  Local Vendor                  5                15       2727        2806735 3.904558e+10     5.856837e+09      12.546220
    SUP0004     Ningbo Distributor Supplies   Distributor                  3                 8       2664        2726632 3.802502e+10     3.042001e+09      18.511579
    SUP0002 Guangzhou Local Vendor Supplies  Local Vendor                  5                12       2635        2758749 3.771569e+10     4.525883e+09      10.510710

%runcell -i 0 'C:/Users/Sonia joseph/untitled7.py'
================================================================================
1. DATA PROFILING & STRUCTURE ANALYSIS (ALL 12 TABLES)
================================================================================
       table   rows  columns  duplicate_rows  total_nulls      columns_with_nulls  memory_mb
    branches      6       13               0            0                    None      0.003
   customers    500       15               0            0                    None      0.289
    products     30       23               0            0                    None      0.022
   suppliers      8       12               0            0                    None      0.004
   inventory    180        8               0            0                    None      0.034
stock_ledger 237230        9               0            0                    None     91.759
   so_header  20000       11               0            0                    None      9.193
    so_lines 130402        9               0            0                    None     20.768
    invoices  18033       10               0            0                    None      7.279
    payments  19257        5               0            0                    None      4.434
   po_header  24000       10               0         2370 {'received_date': 2370}      9.715
    po_lines 155495        9               0            0                    None     24.765

================================================================================
2. DATA CLEANING & QUALITY IMPROVEMENT
================================================================================

================================================================================
3. DATA VALIDATION & CONSISTENCY CHECKS
================================================================================
PK Unique Check [branches.branch_id]: True
PK Unique Check [customers.customer_id]: True
PK Unique Check [products.product_id]: True
PK Unique Check [suppliers.supplier_id]: True
PK Unique Check [stock_ledger.movement_id]: True
PK Unique Check [so_header.so_id]: True
PK Unique Check [invoices.invoice_id]: False
PK Unique Check [payments.payment_id]: False
PK Unique Check [po_header.po_id]: True
FK Orphan Check [so_header.customer_id -> customers.customer_id]: 0 orphans
FK Orphan Check [so_header.branch_id -> branches.branch_id]: 0 orphans
FK Orphan Check [so_lines.so_id -> so_header.so_id]: 0 orphans
FK Orphan Check [so_lines.product_id -> products.product_id]: 0 orphans
FK Orphan Check [invoices.so_id -> so_header.so_id]: 0 orphans
FK Orphan Check [payments.invoice_id -> invoices.invoice_id]: 0 orphans
FK Orphan Check [po_header.supplier_id -> suppliers.supplier_id]: 0 orphans
FK Orphan Check [po_header.branch_id -> branches.branch_id]: 0 orphans
FK Orphan Check [po_lines.po_id -> po_header.po_id]: 0 orphans
FK Orphan Check [po_lines.product_id -> products.product_id]: 0 orphans
FK Orphan Check [inventory.product_id -> products.product_id]: 0 orphans
FK Orphan Check [inventory.branch_id -> branches.branch_id]: 0 orphans
FK Orphan Check [stock_ledger.product_id -> products.product_id]: 0 orphans
FK Orphan Check [stock_ledger.branch_id -> branches.branch_id]: 0 orphans

Inventory vs. Stock Ledger Mismatches: 14 of 180 SKUs
product_id branch_id  opening_stock  running_balance  current_stock  stock_variance
      P001    DEL001            196           115928         115928               0
      P001    PUN001            198           109389         109389               0
      P001    CHN001            187            99373          99373               0
      P001    HYD001            226           108772         108772               0
      P001    KOL001            263           103808         103808               0

================================================================================
4. DATA INTEGRATION & DATASET MERGING
================================================================================
Integrated Sales Fact Shape:       (130402, 35)
Integrated Procurement Fact Shape: (155495, 32)
Integrated AR Fact Shape:          (18033, 14)
Integrated Stock Ledger Shape:     (237230, 15)
Integrated Inventory Fact Shape:   (180, 18)

================================================================================
5. FEATURE ENGINEERING FOR ANALYTICS
================================================================================
Feature engineering completed across all 5 analytical fact tables.

================================================================================
6. DATA DICTIONARY & DOCUMENTATION
================================================================================
Complete Data Dictionary exported (273 columns across 17 tables) -> 'data_dictionary_complete.csv'

================================================================================
7. FIRST KPIs (EXECUTIVE BASELINE METRICS)
================================================================================
Total Net Sales Revenue (Excl. GST)   : ₹22,958,987,430.00
Total Gross Profit                    : ₹4,950,006,740.00
Gross Margin (%)                      : 21.56%
Average Order Value (AOV)             : ₹1,273,165.17
Total Procurement Spend (Excl. GST)   : ₹312,027,429,107.70
Estimated Import Duty Burden          : ₹29,556,724,332.57
Supplier On-Time Delivery Rate        : 84.90%
Total Ledger Stock-IN Units           : 20,397,795
Total Ledger Stock-OUT Units          : 1,124,832
Current Inventory Valuation (Cost)    : ₹281,292,677,410.00
AR Collection Efficiency (%)          : 81.45%
Total Outstanding AR Balance          : ₹5,872,814,992.78

--- Supplier Performance & Spend Summary ---
supplier_id                   supplier_name supplier_type  reliability_score  import_duty_rate  total_pos  units_ordered   base_spend  est_import_duty  avg_lead_time
    SUP0005            Tianjin OEM Supplies           OEM                  3                 5       2754        2875531 4.025602e+10     2.012801e+09      28.478623
    SUP0001           Shenzhen OEM Supplies           OEM                  5                 8       2653        2802989 3.943916e+10     3.155133e+09      19.479017
    SUP0008           Hangzhou OEM Supplies           OEM                  4                 5       2722        2777131 3.924610e+10     1.962305e+09      26.539962
    SUP0003   Shanghai Distributor Supplies   Distributor                  4                 8       2723        2797645 3.918878e+10     3.135102e+09      16.525272
    SUP0006    Qingdao Distributor Supplies   Distributor                  3                15       2752        2841711 3.911108e+10     5.866662e+09      10.481349
    SUP0007    Suzhou Local Vendor Supplies  Local Vendor                  5                15       2727        2806735 3.904558e+10     5.856837e+09      12.546220
    SUP0004     Ningbo Distributor Supplies   Distributor                  3                 8       2664        2726632 3.802502e+10     3.042001e+09      18.511579
    SUP0002 Guangzhou Local Vendor Supplies  Local Vendor                  5                12       2635        2758749 3.771569e+10     4.525883e+09      10.510710
