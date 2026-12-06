import pandas as pd

TARGET = 'failure_next_7_days'
GAP = pd.Timedelta(days=7)

def chronological_split(frame):
    times = sorted(frame.timestamp.unique())
    if len(times) < 3:
        raise ValueError('Insufficient timestamps')
    cut1, cut2 = [pd.Timestamp(times[int(len(times)*p)]) for p in (.7,.85)]
    eligible = frame[frame[TARGET].notna()]
    parts = (eligible[eligible.timestamp < cut1-GAP].copy(),
             eligible[(eligible.timestamp >= cut1)&(eligible.timestamp < cut2-GAP)].copy(),
             eligible[eligible.timestamp >= cut2].copy())
    if any(p.empty for p in parts):
        raise ValueError('Insufficient history for purged splits')
    return parts
