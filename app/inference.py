import os
import math
from functools import lru_cache
from pathlib import Path
import joblib
import pandas as pd
from fastapi import HTTPException
from pydantic import BaseModel, Field

class PredictionRequest(BaseModel):
    features: dict[str, float | None] = Field(max_length=100)

@lru_cache(maxsize=1)
def load_model():
    path = Path(os.getenv("MODEL_PATH", str(Path(__file__).resolve().parents[1] / "models" / "selected_model.joblib")))
    if not path.is_file():
        raise HTTPException(503, "Model artifact unavailable")
    return joblib.load(path)  # trusted deployment artifact only

def predict_features(request: PredictionRequest):
    bundle = load_model()
    expected = bundle["features"]
    if set(request.features) != set(expected):
        raise HTTPException(422, detail={"missing": sorted(set(expected)-set(request.features)), "unexpected": sorted(set(request.features)-set(expected))})
    if any(v is not None and not math.isfinite(v) for v in request.features.values()):
        raise HTTPException(422, "Features must be finite or null")
    frame = pd.DataFrame([[request.features[k] for k in expected]], columns=expected, dtype=float)
    score = float(bundle["model"].predict_proba(frame)[0,1])
    threshold = float(bundle["threshold"])
    return {"failure_score":score,"threshold":threshold,"alert":score>=threshold,"model":bundle["name"]}
