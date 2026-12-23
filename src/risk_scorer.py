import joblib
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MODEL_FILE = PROJECT_ROOT / "models" / "risk_model.joblib"


def score_request(request):
    saved = joblib.load(MODEL_FILE)
    model = saved["model"]
    features = saved["features"]

    missing = [name for name in features if name not in request]
    if missing:
        raise ValueError(f"Request is missing fields: {missing}")

    model_input = {}

    numeric_fields = {
        "account_age_days",
        "total_orders",
        "return_ratio",
        "delivery_to_return_days",
        "claim_amount",
    }

    for name in features:
        if name in numeric_fields:
            model_input[name] = float(request[name])
        else:
            model_input[name] = str(request[name])

    risk_score = model.predict_proba([model_input])[0][1]
    return float(risk_score)