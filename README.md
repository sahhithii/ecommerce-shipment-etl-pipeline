# Automated E-Commerce & Shipment ETL Pipeline

An end-to-end Python and SQL ETL pipeline that ingests raw shipment logs, cleans anomalies, models a Star Schema data warehouse, and validates data integrity with automated PyTest checks.

## Architecture & Workflow
1. **Extract (`etl_pipeline.py`):** Ingests raw shipment CSV records (`raw_shipments.csv`).
2. **Transform:** Deduplicates `shipment_id` records, imputes missing hub locations, and computes SLA delay hours and binary delay flags.
3. **Load (`schema.sql`):** Loads normalized **Star Schema** tables (`fact_shipments`, `dim_carriers`, `dim_routes`) into a relational SQL database (`warehouse.db`).
4. **Analytics (`queries.sql`):** Computes carrier on-time SLA compliance percentages (`JOIN`, `CASE WHEN`) and ranks delivery routes by average delay (`RANK()` window function).
5. **Data Quality Validation (`test_etl.py`):** Automated `pytest` suite verifying deduplication, null handling, and warehouse row/SLA counts.

## How to Run
```bash
pip install pandas pytest
python etl_pipeline.py
pytest
```
