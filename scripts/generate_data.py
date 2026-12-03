"""Generate reproducible synthetic truck telemetry; not real fleet data."""
import argparse
import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

FIELDS = ["truck_id", "timestamp", "engine_temperature", "oil_pressure", "vibration", "engine_rpm", "mileage", "coolant_temperature", "battery_voltage", "days_since_service", "failure_event", "failure_next_7_days"]

def generate(path, seed=42):
    rng = random.Random(seed)
    start = datetime(2025, 1, 1, tzinfo=timezone.utc)
    path.parent.mkdir(parents=True, exist_ok=True)
    positives = labeled = 0
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for truck in range(1, 101):
            # Simulate an additional 28 readings to observe the final label horizon.
            events = []
            readings = []
            wear = rng.uniform(0, .3)
            mileage = rng.uniform(10000, 180000)
            service = 0
            for i in range(1028):
                wear += rng.uniform(.001, .004)
                service += .25
                failure = rng.random() < .0002 + .025 * max(0, wear - .65)
                events.append(int(failure))
                mileage += rng.uniform(20, 160)
                vals = [85+18*wear+rng.gauss(0,3), 48-14*wear+rng.gauss(0,3), .4+2*wear+rng.gauss(0,.2), rng.gauss(1500,250), mileage, 80+15*wear+rng.gauss(0,3), 13.8-.6*wear+rng.gauss(0,.2), service]
                for j in (0,1,2,3,5,6):
                    if rng.random() < .015:
                        vals[j] = None
                    elif rng.random() < .005:
                        vals[j] *= 2.5
                readings.append(vals)
                if failure or service >= 100:
                    wear = rng.uniform(0,.15)
                    service = 0
            for i in range(1000):
                # Exclude current failure rows from prediction eligibility.
                target = None if events[i] else int(any(events[i+1:i+29]))
                if target is not None:
                    labeled += 1
                    positives += target
                row = [f"TRK{truck:03d}", (start+timedelta(hours=6*i)).isoformat(), *[round(v,3) if v is not None else None for v in readings[i]], events[i], target]
                writer.writerow(dict(zip(FIELDS,row)))
    print(f"Generated 100000 rows; positive eligible labels: {positives}/{labeled} ({positives/labeled:.2%})")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=Path("data/truck_sensors.csv"))
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    generate(args.output, args.seed)
