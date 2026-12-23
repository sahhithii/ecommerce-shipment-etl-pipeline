import sqlite3
import pandas as pd

def extract(csv_path: str) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    print(f"[EXTRACT] Loaded {len(df)} raw rows.")
    return df

def transform(df: pd.DataFrame) -> pd.DataFrame:
    df = df.drop_duplicates(subset=["shipment_id"]).copy()
    df["origin_city"] = df["origin_city"].fillna("Unknown_Hub")
    df["destination_city"] = df["destination_city"].fillna("Unknown_Destination")
    df["delay_hours"] = (df["actual_hours"] - df["promised_hours"]).clip(lower=0)
    df["is_delayed"] = df["delay_hours"].apply(lambda x: 1 if pd.notnull(x) and x > 0 else 0)
    print(f"[TRANSFORM] Cleaned down to {len(df)} unique valid rows.")
    return df

def load(df: pd.DataFrame, db_path: str = "warehouse.db", schema_path: str = "schema.sql"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    with open(schema_path, "r") as f:
        cursor.executescript(f.read())

    for carrier in df["carrier"].dropna().unique():
        cursor.execute("INSERT OR IGNORE INTO dim_carriers (carrier_name) VALUES (?)", (carrier,))

    for _, row in df[["origin_city", "destination_city"]].drop_duplicates().iterrows():
        cursor.execute(
            "INSERT OR IGNORE INTO dim_routes (origin_city, destination_city) VALUES (?, ?)",
            (row["origin_city"], row["destination_city"]),
        )

    for _, row in df.iterrows():
        cursor.execute("SELECT carrier_id FROM dim_carriers WHERE carrier_name = ?", (row["carrier"],))
        carrier_id = cursor.fetchone()[0]

        cursor.execute(
            "SELECT route_id FROM dim_routes WHERE origin_city = ? AND destination_city = ?",
            (row["origin_city"], row["destination_city"]),
        )
        route_id = cursor.fetchone()[0]

        cursor.execute(
            """
            INSERT INTO fact_shipments (
                shipment_id, order_id, carrier_id, route_id,
                promised_hours, actual_hours, delay_hours, is_delayed, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                row["shipment_id"],
                row["order_id"],
                carrier_id,
                route_id,
                int(row["promised_hours"]),
                None if pd.isna(row["actual_hours"]) else float(row["actual_hours"]),
                None if pd.isna(row["delay_hours"]) else float(row["delay_hours"]),
                int(row["is_delayed"]),
                row["status"],
            ),
        )

    conn.commit()
    conn.close()
    print(f"[LOAD] Successfully loaded Star Schema into {db_path}.")

if __name__ == "__main__":
    raw_df = extract("raw_shipments.csv")
    clean_df = transform(raw_df)
    load(clean_df)
