import sqlite3
from etl_pipeline import extract, transform, load

def test_transform_removes_duplicates_and_null_origins():
    df = transform(extract("raw_shipments.csv"))
    assert df["shipment_id"].is_unique
    assert df["origin_city"].isnull().sum() == 0

def test_warehouse_load_integrity(tmp_path):
    db_file = str(tmp_path / "test_warehouse.db")
    df = transform(extract("raw_shipments.csv"))
    load(df, db_path=db_file, schema_path="schema.sql")

    conn = sqlite3.connect(db_file)
    count = conn.execute("SELECT COUNT(*) FROM fact_shipments").fetchone()[0]
    delayed_count = conn.execute("SELECT SUM(is_delayed) FROM fact_shipments").fetchone()[0]
    conn.close()

    assert count == 7
    assert delayed_count == 3

