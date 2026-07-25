import pandas as pd
from pathlib import Path
import joblib
from db import save_analysis

MODEL_PATH = Path(__file__).resolve().parent / 'models'

try:
    crop_model = joblib.load(MODEL_PATH / 'crop_recommendation_random_forest.joblib')
    crop_encoder = joblib.load(MODEL_PATH / 'crop_recommendation_label_encoder.joblib')
except Exception:
    crop_model = None
    crop_encoder = None

MODEL_FEATURES = ['N', 'P', 'K', 'ph', 'temperature', 'humidity', 'rainfall']


def normalize_input(payload: dict):
    return {key: float(payload[key]) for key in MODEL_FEATURES}


def predict_crop(payload: dict):
    if crop_model is None or crop_encoder is None:
        return {'error': 'Crop model not loaded'}
    data = normalize_input(payload)
    df = pd.DataFrame([data])
    pred = crop_model.predict(df)
    crop = crop_encoder.inverse_transform(pred)[0] if crop_encoder is not None else str(pred[0])
    response = {'crop': crop}
    save_analysis('crop_prediction', data, response)
    return response
