DROP TABLE IF EXISTS fact_shipments;
DROP TABLE IF EXISTS dim_carriers;
DROP TABLE IF EXISTS dim_routes;

CREATE TABLE dim_carriers (
    carrier_id INTEGER PRIMARY KEY AUTOINCREMENT,
    carrier_name TEXT UNIQUE NOT NULL
);

CREATE TABLE dim_routes (
    route_id INTEGER PRIMARY KEY AUTOINCREMENT,
    origin_city TEXT NOT NULL,
    destination_city TEXT NOT NULL,
    UNIQUE(origin_city, destination_city)
);

CREATE TABLE fact_shipments (
    shipment_id TEXT PRIMARY KEY,
    order_id TEXT NOT NULL,
    carrier_id INTEGER,
    route_id INTEGER,
    promised_hours INTEGER,
    actual_hours REAL,
    delay_hours REAL,
    is_delayed INTEGER,
    status TEXT,
    FOREIGN KEY (carrier_id) REFERENCES dim_carriers(carrier_id),
    FOREIGN KEY (route_id) REFERENCES dim_routes(route_id)
);
