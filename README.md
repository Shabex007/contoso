# Contoso Customer Intelligence & Retention System

A clean, beginner-readable data science project built on a relational Contoso
retail database. The project will progress from PostgreSQL validation and SQL
analytics to Pandas/NumPy analysis, customer segmentation, churn prediction,
and an interactive dashboard.

## Current milestone: Phase 1 — Database Understanding and Validation

Phase 1 answers five questions:

1. Are the six source tables present and correctly related?
2. What is the actual scale and date coverage of the database?
3. Are primary and foreign keys trustworthy?
4. Are sales, customer, product, store, date, and currency values plausible?
5. What assumptions must be documented before feature engineering?

### Source schema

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

### 1. Restore the PostgreSQL dump

Create a database named `contoso`, then restore your SQL dump using pgAdmin or:

```bash
createdb -U postgres contoso
psql -U postgres -d contoso -f path/to/contoso.sql
```

### 2. Create the environment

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

### 4. Run the complete SQL audit

Open `sql/01_database_checks.sql` in pgAdmin or another SQL client and execute
it section by section. This is the main learning deliverable because each check
is visible and explainable.

### 5. Generate the compact audit report

From the project root:

```bash
python -m src.run_phase1_audit
```

Generated files:

```text
reports/phase1_database_audit.md
reports/phase1_database_audit.json
```

## How to interpret the checks

- Primary-key duplicate groups should be zero.
- Foreign-key orphan counts should be zero.
- Quantities and exchange rates must be positive.
- Prices and costs should not be negative.
- Delivery dates should not precede order dates.
- Loss-making sales lines are warnings, not necessarily errors.
- Missing `closedate` is expected for active stores.
- Missing `squaremeters` is expected for the online store.
- Currency comparison assumes `sales.exchangerate` is the USD-to-local rate,
  which must be confirmed from the returned audit results.

## Phase 1 completion criteria

Phase 1 is complete when:

- The database restores successfully.
- All six expected tables exist.
- Row counts and date range are recorded.
- Primary/foreign-key checks are reviewed.
- Data-quality exceptions are documented.
- Revenue, cost, profit, channel, and currency definitions are confirmed.
- A snapshot strategy can be designed for leakage-safe churn modelling.
