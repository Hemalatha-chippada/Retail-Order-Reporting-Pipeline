# 🛒 Retail Order Reporting Pipeline | End-to-End ETL Project

An end-to-end Data Engineering project that transforms raw retail order data into clean, validated, and structured information for business reporting using **Python, Pandas, and MySQL**.

---

## 📌 1. Project Overview

Retail businesses receive orders through multiple channels, including mobile applications, websites, and physical stores.

However, raw order data can contain missing values, invalid records, inconsistent formats, and multiple versions of the same order line.

This project develops an ETL (Extract, Transform, Load) pipeline to process this data and generate reliable monthly sales reports.

The pipeline processes **50,000 retail order records** covering January to June 2026.

## 🎯 2. Project Objectives

- Extract and profile raw retail order data.
- Clean and validate records using business rules.
- Identify and handle duplicate order-line versions.
- Preserve rejected and superseded records for auditing.
- Calculate gross sales, net sales, and recognized sales.
- Generate monthly sales summaries.
- Load processed data into MySQL.
- Verify data accuracy using SQL queries.

## 🛠️ 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | ETL development |
| Pandas | Data processing and manipulation |
| MySQL | Database storage |
| SQL | Data verification and analysis |
| MySQL Workbench | Database visualization |
| VS Code | Development environment |
| Git & GitHub | Version control and project hosting |

## 🔄 4. ETL Pipeline Architecture

```text
       RAW RETAIL CSV
        50,000 ROWS
             |
             ▼
      ┌─────────────┐
      │   EXTRACT   │
      │ Python      │
      │ Pandas      │
      └─────────────┘
             |
             ▼
      ┌─────────────┐
      │ TRANSFORM   │
      │ Validation  │
      │ Cleaning    │
      │ Deduplication│
      │ Calculations│
      └─────────────┘
             |
             ▼
      ┌─────────────┐
      │    LOAD     │
      │ MySQL       │
      │ Batch Insert│
      └─────────────┘
             |
             ▼
      ┌────────────────────┐
      │   MYSQL TABLES     │
      │                    │
      │ clean_order_lines  │
      │ row_audit          │
      │ monthly_sales      │
      └────────────────────┘
             |
             ▼
       SQL VERIFICATION
             |
             ▼
       BUSINESS REPORTING
```

## ⚙️ 5. ETL Implementation

### 1. Extract

- Read the original CSV using Pandas.
- Preserve source data.
- Add a `source_row` column for traceability.
- Create a working copy for processing.
- Standardize text values by trimming spaces and converting labels to uppercase.
- Profile blank fields, date formats, and repeated line IDs.

### 2. Transform

- Apply nine validation rules.
- Identify missing and invalid records.
- Standardize valid date and timestamp values.
- Retain the latest valid version of each `line_id`.
- Use `updated_at` and `source_row` to select the correct version.
- Store invalid and superseded records in the audit table.
- Calculate sales using integer paise.
- Generate monthly sales summaries.

### 3. Load

- Establish a Python-to-MySQL connection.
- Create the required database tables using SQL.
- Insert processed records in batches of 1,000.
- Use transactions to maintain loading consistency.
- Roll back the transaction if an error occurs.

### 4. Validate

- Verify the output records using Python and SQL.
- Check record counts and unique line IDs.
- Verify monthly sales and delivered units.
- Compare results across two MySQL runs.

## 🗄️ 6. MySQL Output Tables

| Table | Description |
|---|---|
| `clean_order_lines` | Stores 49,000 validated and deduplicated order lines. |
| `row_audit` | Stores 400 validation failures and 600 superseded records. |
| `monthly_sales` | Stores 72 monthly, regional, and sales-channel summaries. |

## 📊 7. Project Results

| Metric | Result |
|---|---:|
| Total input records | 50,000 |
| Clean records | 49,000 |
| Validation failures | 400 |
| Superseded records | 600 |
| Total audit records | 1,000 |
| Monthly reporting groups | 72 |
| Delivered lines | 36,159 |
| Delivered units | 163,075 |
| Recognized sales | ₹14,43,15,808.63 |

### Business Insights

- **Highest sales region:** NORTH
- **Recognized sales in NORTH:** ₹3,66,81,004.27

### January 2026 – EAST Region – APP Channel

| Metric | Result |
|---|---:|
| Total lines | 705 |
| Delivered lines | 521 |
| Delivered units | 2,441 |
| Recognized sales | ₹21,61,916.68 |

**Understanding the metrics:**

- Total lines represent all clean order lines.
- Delivered lines represent only orders with DELIVERED status.
- Delivered units represent the total quantity of delivered products.

## 💰 8. Business Calculations

- Gross Amount = Quantity × Unit Price
- Net Amount = Gross Amount × (100 − Discount %) / 100
- Recognized Sales = Net Amount for DELIVERED orders; zero for other statuses.

All financial calculations use integer paise with half-up rounding to maintain accuracy.

## 📁 9. Project Structure

```text
Retail-Order-Reporting-Pipeline/
│
├── README.md
├── requirements.txt
│
├── Src/
│   ├── extract.py
│   ├── transform.py
│   ├── validate.py
│   ├── load.py
│   └── db_config.py
│
├── data/
│   ├── raw/
│   │   └── Retail_Order_Lines.csv
│   │
│   └── processed/
│       ├── clean_order_lines.csv
│       ├── row_audit.csv
│       └── monthly_sales.csv
│
├── sql/
│   ├── schema.sql
│   └── verification.sql
│
└── reports/
    ├── validation_report.txt
    ├── mysql_run1.txt
    └── mysql_run2.txt
```

## 🚀 10. How to Run the Project

### Step 1: Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### Step 2: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Start MySQL Server

Make sure your MySQL Server is running and configure your database connection in `Src/db_config.py`.

### Step 4: Execute the ETL pipeline

Run these commands from the project root directory:

```bash
python Src/extract.py
python Src/transform.py
python Src/load.py
python Src/validate.py --mysql 1
```

For a second validation run:

```bash
python Src/extract.py
python Src/transform.py
python Src/load.py
python Src/validate.py --mysql 2
```

The pipeline creates the MySQL database and tables and loads the processed data.

### Step 5: View tables in MySQL Workbench

```sql
USE retail_etl;

SHOW TABLES;

SELECT * FROM clean_order_lines;
SELECT * FROM row_audit;
SELECT * FROM monthly_sales;
```

## 📚 11. Learning Outcomes

Through this project, I gained practical experience in:

- Building an end-to-end ETL pipeline.
- Data extraction and profiling using Python.
- Data cleaning and validation using Pandas.
- Duplicate version handling and audit management.
- Financial calculations using integer paise.
- MySQL database integration.
- SQL-based data verification.
- Working with structured data for business reporting.

## 👩‍💻 12. Author

**Hemalatha Chippada**

B.Tech – Electronics and Communication Engineering

Interested in Data Engineering, Python, SQL, and AI.

---

⭐ If you find this project interesting, feel free to explore the repository!
