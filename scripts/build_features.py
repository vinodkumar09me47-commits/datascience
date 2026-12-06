from pathlib import Path
import pandas as pd
from app.database import engine
from ml.features import build_features
from ml.split import chronological_split, TARGET

def main():
    raw = pd.read_sql('SELECT * FROM truck_sensors ORDER BY truck_id, timestamp', engine)
    frame, features = build_features(raw)
    parts = chronological_split(frame)
    out = Path(__file__).resolve().parents[1] / 'data' / 'features'
    out.mkdir(parents=True, exist_ok=True)
    for name, part in zip(('train','validation','test'), parts):
        part[['truck_id','timestamp']+features+[TARGET]].to_csv(out / f'{name}.csv',index=False)
        print(name, len(part), 'rows')

if __name__ == '__main__':
    main()
