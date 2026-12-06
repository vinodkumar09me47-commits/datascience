import pandas as pd

SENSORS = ['engine_temperature','oil_pressure','vibration','engine_rpm','mileage','coolant_temperature','battery_voltage','days_since_service']
TEMPORAL_SENSORS = ['engine_temperature','oil_pressure','vibration','coolant_temperature','battery_voltage']

def build_features(frame):
    """Build causal features for regular six-hour telemetry."""
    df = frame.copy()
    df['timestamp'] = pd.to_datetime(df.timestamp, utc=True)
    if df[['truck_id','timestamp']].isna().any().any():
        raise ValueError('Missing truck ID or timestamp')
    df = df.sort_values(['truck_id','timestamp']).reset_index(drop=True)
    if df.duplicated(['truck_id','timestamp']).any():
        raise ValueError('Duplicate telemetry keys')
    if not df.groupby('truck_id').timestamp.diff().dropna().eq(pd.Timedelta(hours=6)).all():
        raise ValueError('Expected six-hour sampling')
    features = SENSORS.copy()
    for col in TEMPORAL_SENSORS:
        g = df.groupby('truck_id')[col]
        for lag in (1,4,28):
            name = f'{col}_lag_{lag}'
            df[name] = g.shift(lag)
            features.append(name)
        for window in (4,28):
            for stat in ('mean','std'):
                name = f'{col}_{stat}_{window}'
                df[name] = g.transform(lambda s: getattr(s.rolling(window,min_periods=2),stat)())
                features.append(name)
        name = f'{col}_change_24h'
        df[name] = df[col] - g.shift(4)
        features.append(name)
    return df, features
