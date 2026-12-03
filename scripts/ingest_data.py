"""Load CSV into PostgreSQL in one transaction, safely repeatable."""
import argparse
import os
from pathlib import Path
import psycopg
from dotenv import load_dotenv

DDL = """
CREATE TABLE IF NOT EXISTS truck_sensors (
    truck_id varchar(20) NOT NULL,
    timestamp timestamptz NOT NULL,
    engine_temperature double precision,
    oil_pressure double precision,
    vibration double precision,
    engine_rpm double precision,
    mileage double precision NOT NULL,
    coolant_temperature double precision,
    battery_voltage double precision,
    days_since_service double precision NOT NULL,
    failure_event smallint NOT NULL CHECK (failure_event IN (0,1)),
    failure_next_7_days smallint CHECK (failure_next_7_days IN (0,1)),
    PRIMARY KEY (truck_id, timestamp)
);
"""
COLUMNS = "truck_id, timestamp, engine_temperature, oil_pressure, vibration, engine_rpm, mileage, coolant_temperature, battery_voltage, days_since_service, failure_event, failure_next_7_days"

def ingest(path):
    load_dotenv()
    with psycopg.connect(host=os.environ["DB_HOST"], port=os.environ["DB_PORT"], dbname=os.environ["DB_NAME"], user=os.environ["DB_USER"], password=os.environ["DB_PASSWORD"]) as conn:
        with conn.cursor() as cur:
            cur.execute(DDL)
            cur.execute("CREATE TEMP TABLE sensor_stage (LIKE truck_sensors INCLUDING DEFAULTS) ON COMMIT DROP")
            with path.open("rb") as f:
                header = f.readline().decode("utf-8").strip()
                if header != COLUMNS.replace(", ", ","):
                    raise ValueError("Unexpected CSV header")
                with cur.copy(f"COPY sensor_stage ({COLUMNS}) FROM STDIN WITH (FORMAT CSV)") as copy:
                    while chunk := f.read(65536):
                        copy.write(chunk)
            cur.execute(f"INSERT INTO truck_sensors ({COLUMNS}) SELECT {COLUMNS} FROM sensor_stage ON CONFLICT (truck_id, timestamp) DO NOTHING")
            print("Inserted rows:", cur.rowcount)
            cur.execute("SELECT count(*), count(DISTINCT truck_id), count(*) FILTER (WHERE failure_next_7_days=1) FROM truck_sensors")
            print("Total rows, trucks, positive labels:", cur.fetchone())

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("data/truck_sensors.csv"))
    ingest(parser.parse_args().input)
