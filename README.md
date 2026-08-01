# Contoso Customer Intelligence & Retention System

A clean, beginner-readable data science project built on a relational Contoso
retail database. The project progresses from PostgreSQL validation and SQL
analytics to Pandas/NumPy analysis, customer segmentation, churn prediction,
and an interactive dashboard.

## Project structure

```text
contoso-customer-intelligence/
├── scripts/                 # Executable phase entry points
├── src/                     # Reusable Python configuration and database code
├── sql/                     # Four ordered SQL deliverables; no subfolders
├── reports/
│   ├── phase_1/             # Database audit outputs
│   └── phase_2/             # Business-analysis outputs
├── notebooks/               # Added in later analytical phases
├── models/                  # Added when models are trained
├── outputs/                 # Final scored datasets
├── tests/                   # Automated tests added progressively
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

The convention remains consistent throughout the project:

- `scripts/run_phase<number>_<task>.py` contains commands that users execute.
- `src/` contains reusable project logic.
- `sql/01_...sql` through `sql/04_...sql` remain in one flat SQL directory.
- `reports/phase_<number>/` contains all generated outputs for that phase.

## Source schema

| Table | Grain | Role |
|---|---|---|
| `sales` | One order line | Central fact table |
| `customer` | One customer | Customer dimension |
| `product` | One product | Product dimension |
| `store` | One store/channel record | Store dimension |
| `date` | One calendar day | Date dimension |
| `currencyexchange` | One date/currency pair | Exchange-rate dimension |

The `sales` primary key is `(orderkey, linenumber)`, so an order can contain
multiple rows. `storekey = 999999` represents the online channel.

## Setup

### 1. Restore PostgreSQL

Create a database named `contoso`, then restore the SQL dump using pgAdmin or:

```bash
createdb -U postgres contoso
psql -U postgres -d contoso -f path/to/contoso.sql
```

### 2. Create the Python environment

```bash
python -m venv .venv
```

Windows:

```bash
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure PostgreSQL

Copy `.env.example` to `.env` and enter your local credentials.

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=contoso
DB_USER=postgres
DB_PASSWORD=your_password
DB_SCHEMA=public
```

Never commit `.env`.

# Phase 1 — Database Understanding and Validation

Phase 1 validates schema integrity, row counts, date coverage, foreign keys,
sales values, channels, and currencies.

Run the complete learning-oriented SQL audit:

```text
sql/01_database_checks.sql
```

Generate the compact reports from the project root:

```bash
python -m scripts.run_phase1_audit
```

Generated files:

```text
reports/phase_1/database_audit.md
reports/phase_1/database_audit.json
```

## Phase 1 result

The completed audit passed with no critical structural or numeric integrity
issues. It identified 199,873 order lines, 83,130 orders, and 49,487 purchasing
customers across January 1, 2015 through April 20, 2024.

# Phase 2 — Business SQL Analysis

Phase 2 answers practical retail questions using PostgreSQL joins, CTEs,
conditional aggregation, date functions, and window functions.

It covers:

1. Executive revenue and profitability summary
2. Yearly and monthly performance
3. Online versus physical channels
4. Customer-country performance
5. Product category and top-product performance
6. Physical-store performance
7. Customer revenue concentration
8. Delivery performance
9. Discount behaviour
10. Repeat-customer behaviour

## Currency convention

Sales occur in USD, EUR, GBP, CAD, and AUD. Cross-country monetary KPIs must not
sum local-currency values directly. Phase 2 converts them to USD using:

```text
amount_usd = amount_local / exchangerate
```

Revenue, cost, profit, margin, and average-order-value outputs are therefore
comparable across countries.

## Run Phase 2 manually

Open the following file in pgAdmin and execute each numbered section:

```text
sql/03_business_analysis.sql
```

## Generate Phase 2 reports

From the project root:

```bash
python -m scripts.run_phase2_analysis
```

Generated files include:

```text
reports/phase_2/business_analysis.md
reports/phase_2/business_analysis.json
reports/phase_2/executive_summary.csv
reports/phase_2/yearly_performance.csv
reports/phase_2/monthly_trend.csv
reports/phase_2/channel_performance.csv
reports/phase_2/country_performance.csv
reports/phase_2/category_performance.csv
reports/phase_2/top_products.csv
reports/phase_2/physical_store_performance.csv
reports/phase_2/customer_concentration.csv
reports/phase_2/delivery_performance.csv
reports/phase_2/discount_analysis.csv
reports/phase_2/repeat_customer_summary.csv
```

## Important reporting rule

The dataset ends on April 20, 2024. All 2024 results must be labelled as
**2024 YTD through April 20**, not compared as though 2024 were a complete year.


## SQL editor dialect

Configure the SQL extension or database connection to use the **PostgreSQL**
dialect. The SQL files use PostgreSQL features such as `FILTER`, `PERCENTILE_CONT`,
and `LIMIT`. The files use standard `CAST(... AS numeric)` syntax to reduce false
parser errors in generic SQL editor extensions.
