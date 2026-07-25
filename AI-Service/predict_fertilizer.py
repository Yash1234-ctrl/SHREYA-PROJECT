import pandas as pd
from pathlib import Path
import joblib
from db import save_analysis

MODEL_PATH = Path(__file__).resolve().parent / 'models'

try:
    fert_model = joblib.load(MODEL_PATH / 'fertilizer_quantity_prediction.joblib')
except Exception:
    fert_model = None

MODEL_FEATURES = ['N', 'P', 'K', 'ph', 'temperature', 'humidity', 'rainfall']


def normalize_input(payload: dict):
    return {key: float(payload[key]) for key in MODEL_FEATURES}


def _heuristic_fertilizer_quantity(data: dict) -> float:
    n = data['N']
    p = data['P']
    k = data['K']
    ph = data['ph']
    humidity = data['humidity']

    deficiency = 0
    if n < 60:
        deficiency += 6
    if p < 30:
        deficiency += 4
    if k < 40:
        deficiency += 4
    if ph < 6.0:
        deficiency += 2
    if humidity > 75:
        deficiency += 2

    quantity = 10 + deficiency + (max(0, 30 - (n + p + k) / 6) * 0.08)
    return round(max(6.0, min(32.0, quantity)), 1)


def predict_fertilizer(payload: dict):
    data = normalize_input(payload)
    if fert_model is None:
        response = {
            'fertilizer_quantity': _heuristic_fertilizer_quantity(data),
            'mode': 'heuristic',
            'note': 'The trained fertilizer model is unavailable, so a practical rule-based estimate is being used.'
        }
        save_analysis('fertilizer_prediction', data, response)
        return response

    df = pd.DataFrame([data])
    quantity = fert_model.predict(df)[0]
    response = {
        'fertilizer_quantity': float(quantity),
        'mode': 'model',
        'note': 'Estimated from the trained fertilizer prediction model.'
    }
    save_analysis('fertilizer_prediction', data, response)
    return response
