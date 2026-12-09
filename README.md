# Instacart Data Warehouse – End-to-End ELT Pipeline

## Project Overview

This project implements an end-to-end data engineering pipeline using the Instacart Market Basket Analysis dataset. The objective is to extract raw data from S3-compatible object storage, load it into a PostgreSQL data warehouse, and transform it into a dimensional model optimized for analytical queries.

The project demonstrates practical data engineering concepts, including object storage, automated data ingestion, bulk loading, pipeline orchestration, exception handling, dimensional modeling, and SQL-based business analytics.

The implementation is adapted from DataVidhya's Fact and Dimension Data Warehousing project, replacing AWS S3 and Snowflake with locally hosted SeaweedFS and PostgreSQL.

## Project Objectives

- Implement a locally hosted S3-compatible object storage layer.
- Develop a Python-based data extraction and ingestion pipeline.
- Perform memory-efficient bulk loading into PostgreSQL.
- Implement sequential pipeline orchestration and failure handling.
- Design a dimensional data model using the Kimball methodology.
- Establish relationships using primary and foreign key constraints.
- Perform business analytics using SQL.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Data extraction, ingestion and orchestration |
| PostgreSQL | Relational data warehouse |
| SeaweedFS | S3-compatible object storage |
| Boto3 | Object storage connectivity and data extraction |
| Psycopg | PostgreSQL connectivity and bulk loading |
| Python-dotenv | Environment configuration and credential management |
| SQL | Dimensional modeling and business analytics |
| pgAdmin | Database management and ER diagram generation |
| Visual Studio Code | Development environment |
| Git and GitHub | Version control and project documentation |

## Data Pipeline Architecture

![Pipeline Architecture](diagrams/pipeline_architecture.png)

The project follows an Extract, Load, Transform (ELT) architecture.

### Extract

Raw Instacart CSV files are stored in a SeaweedFS bucket. Python connects to the object storage layer using the S3-compatible API through Boto3.

### Load

The CSV files are streamed from SeaweedFS into PostgreSQL using Psycopg and the PostgreSQL `COPY FROM STDIN` command.

Chunk-based processing enables large datasets to be transferred without loading entire files into Python's memory.

### Transform

SQL transformations are performed within PostgreSQL to create dimension and fact tables from the original source tables.

### Analyze

The resulting dimensional model is used to execute analytical queries and investigate customer purchasing behavior.

## Dataset

The project uses the Instacart Market Basket Analysis dataset.

Original dataset: [Instacart Market Basket Analysis – Kaggle](https://www.kaggle.com/competitions/instacart-market-basket-analysis/data)

The course-provided dataset files used in this implementation are:

| CSV File | Description |
|---|---|
| aisles.csv | Product aisle information |
| departments.csv | Product department information |
| products.csv | Product details and category identifiers |
| orders-3.csv | Customer orders and ordering behavior |
| order_products.csv | Products associated with individual orders |

The original CSV files are stored in the `instacart` bucket under the `Instacart/` object prefix.

The raw datasets are not included in this repository.

## Dimensional Modeling

The data warehouse follows a star schema architecture based on Kimball dimensional modeling principles.

| Modeling Component | Description |
|---|---|
| Business Process | Grocery ordering |
| Grain | One row per product per order |
| Fact Table | fact_order_products |
| Dimensions | Users, Products, Orders, Aisles and Departments |
| Recorded Measures | add_to_cart_order, reordered |

### Star Schema

![Star Schema](diagrams/star_schema.png)

### Dimension Tables

| Table | Description | Primary Key |
|---|---|---|
| dim_users | Unique customer identifiers | user_id |
| dim_products | Product information | product_id |
| dim_aisles | Product aisle information | aisle_id |
| dim_departments | Department information | department_id |
| dim_orders | Order attributes and ordering behavior | order_id |

### Fact Table

The central fact table, `fact_order_products`, contains order-product records, dimension keys, cart positions and reorder indicators.

| Column | Description |
|---|---|
| order_id | Order identifier |
| product_id | Product identifier |
| user_id | Customer identifier |
| department_id | Department identifier |
| aisle_id | Aisle identifier |
| add_to_cart_order | Position in which the product was added to the cart |
| reordered | Indicates whether the product was previously ordered |

The fact table uses a composite primary key consisting of `order_id` and `product_id`, along with foreign key constraints referencing all five dimension tables.

## Repository Structure

```text
instacart-data-warehouse/
├── diagrams/
│   ├── pipeline_architecture.png
│   └── star_schema.png
├── sql/
│   ├── 01_create_source_tables.sql
│   ├── 02_dimensional_model.sql
│   └── 03_analytical_queries.sql
├── .env.example
├── .gitignore
├── inspect_csv.py
├── load_data.py
├── main.py
├── requirements.txt
├── test_postgres_connection.py
├── test_s3_connection.py
└── README.md
```

## Installation and Setup

### 1. Prerequisites

- Python 3
- PostgreSQL
- SeaweedFS
- A PostgreSQL client such as pgAdmin or DBeaver

### 2. Configure SeaweedFS

For macOS users, SeaweedFS can be installed using Homebrew:

```bash
brew install seaweedfs
```

Create a persistent storage directory:

```bash
mkdir -p ~/seaweedfs/data
```

Start the SeaweedFS server:

```bash
AWS_ACCESS_KEY_ID=your_access_key \
AWS_SECRET_ACCESS_KEY=your_secret_key \
weed mini -dir="$HOME/seaweedfs/data" \
-ip=127.0.0.1 -ip.bind=127.0.0.1 \
-admin.uploadMaxSizeMB=2048
```

The following endpoints are used:

| Service | Endpoint |
|---|---|
| SeaweedFS Admin Console | http://localhost:12535 |
| S3 API | http://localhost:8333 |

Create a bucket named `instacart` and upload the five CSV files under the `Instacart/` prefix.

Keep the SeaweedFS server running during pipeline execution.

### 3. Configure the Python Environment

Navigate to the project directory and create a virtual environment:

```bash
python3 -m venv .venv
```

Activate the environment:

```bash
source .venv/bin/activate
```

Install the required dependencies:

```bash
python -m pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a local environment configuration file:

```bash
cp .env.example .env
```

Update the `.env` file with the appropriate SeaweedFS and PostgreSQL credentials.

```ini
S3_ENDPOINT_URL=http://127.0.0.1:8333
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
S3_BUCKET=instacart

DB_HOST=localhost
DB_PORT=5432
DB_NAME=instacart_dw
DB_USER=postgres
DB_PASSWORD=your_postgres_password
```

The `.env` file is excluded from version control to protect connection credentials.

### 5. Configure PostgreSQL

Create the PostgreSQL database:

```sql
CREATE DATABASE instacart_dw;
```

Connect to the newly created database and execute:

```text
sql/01_create_source_tables.sql
```

This creates the five empty source tables required for data ingestion.

## Pipeline Execution

The Python ingestion pipeline is orchestrated through a single entry point:

```bash
python main.py
```

The following scripts are executed sequentially:

| Execution Order | Script | Purpose |
|---|---|---|
| 1 | test_s3_connection.py | Test object storage connectivity |
| 2 | test_postgres_connection.py | Test database connectivity |
| 3 | inspect_csv.py | Inspect CSV headers and sample records |
| 4 | load_data.py | Stream and bulk-load CSV data into PostgreSQL |

The orchestrator stops execution if any script fails, preventing subsequent tasks from running.

The ingestion process also checks whether destination tables already contain records, preventing accidental duplicate loading. All source-table loads are performed within a database transaction, allowing uncommitted changes to be rolled back if a loading operation fails.

### Complete Project Execution Order

| Step | File | Purpose |
|---|---|---|
| 1 | sql/01_create_source_tables.sql | Create source tables |
| 2 | main.py | Extract and load source data |
| 3 | sql/02_dimensional_model.sql | Create fact and dimension tables |
| 4 | sql/03_analytical_queries.sql | Execute business analytics |

The SQL creation scripts are intended for a fresh database. The ingestion pipeline requires empty destination tables and does not automatically overwrite existing data.

## Business Analytics

The dimensional model supports the following analytical questions:

1. What is the total number of products ordered per department?
2. Which five aisles have the highest number of reordered products?
3. What is the average basket size by day of the week?
4. Which ten customers have ordered the most unique products?

These analytical queries demonstrate joins, aggregations, filtering, common table expressions (CTEs), distinct counts and dimensional analysis.

The queries are available in `sql/03_analytical_queries.sql`.

## Key Engineering Features

- Local S3-compatible object storage.
- Python-based data extraction and ingestion.
- Memory-efficient, chunk-based file streaming.
- High-performance PostgreSQL bulk loading.
- Sequential pipeline orchestration.
- Fail-fast execution and exception handling.
- Transaction-based rollback on ingestion failures.
- Duplicate-load protection.
- Preliminary CSV schema inspection.
- Environment-based credential management.
- Star schema dimensional modeling.
- Primary and foreign key enforcement.
- Reproducible project configuration.

## Adaptations from the Original Course

| Original Course | This Implementation |
|---|---|
| AWS S3 | Locally hosted SeaweedFS |
| Snowflake | PostgreSQL |
| Snowflake external stages | Python and Boto3 |
| Snowflake COPY INTO | PostgreSQL COPY FROM STDIN |
| Manual execution of loading statements | Python pipeline orchestration |
| Dimension creation | Dimension creation with enforced primary keys |
| Fact table creation | Composite primary key and enforced foreign keys |

Additional improvements include distinct customer identifiers in the user dimension, PostgreSQL-compatible data types, and a corrected basket-size calculation that aggregates products at the order level before calculating daily averages.

## Future Enhancements

- Apache Airflow integration for scheduled pipeline orchestration.
- Automated data quality validation.
- Incremental data loading.
- Structured logging and monitoring.
- Automated retry mechanisms.
- Docker-based deployment.
- Cloud deployment using AWS S3 and a cloud data warehouse.
- Business intelligence dashboards.

## Acknowledgments

This project was inspired by the Fact and Dimension Data Warehousing project from DataVidhya's Associate Data Engineer learning track.

The original project provided the foundation for the dimensional model and analytical business questions. This implementation extends the original approach by introducing locally hosted object storage, PostgreSQL, Python-based ingestion, pipeline orchestration and database constraint enforcement.

- [DataVidhya – Associate Data Engineer](https://datavidhya.com/learn/tracks/associate-data-engineer/)
- [Instacart Market Basket Analysis – Kaggle](https://www.kaggle.com/competitions/instacart-market-basket-analysis/data)
- [SeaweedFS](https://github.com/seaweedfs/seaweedfs)
- [PostgreSQL](https://www.postgresql.org/)

