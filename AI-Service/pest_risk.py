from pathlib import Path
import joblib
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

DATASET_PATH = Path(__file__).resolve().parents[1] / 'Dataset' / 'pest_risk_dataset.csv'
MODEL_PATH = Path(__file__).resolve().parent / 'models' / 'pest_risk_model.joblib'


def _load_dataset():
    if not DATASET_PATH.exists():
        return None
    return pd.read_csv(DATASET_PATH)


def _train_and_save_model():
    df = _load_dataset()
    if df is None or df.empty:
        return None

    features = ['Crop', 'Temperature', 'Humidity', 'Rainfall', 'SoilMoisture']
    X = df[features]
    y = df['RiskPercentage']

    model = Pipeline([
        ('preprocess', ColumnTransformer([
            ('cat', OneHotEncoder(handle_unknown='ignore'), ['Crop']),
            ('num', 'passthrough', ['Temperature', 'Humidity', 'Rainfall', 'SoilMoisture']),
        ])),
        ('regressor', RandomForestRegressor(n_estimators=140, random_state=42, n_jobs=-1)),
    ])
    model.fit(X, y)
    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, MODEL_PATH)
    return model


def _load_model():
    if MODEL_PATH.exists():
        try:
            return joblib.load(MODEL_PATH)
        except Exception:
            return None
    return None


def predict_pest_risk(payload: dict, crop: str | None = None):
    df = _load_dataset()
    if df is None or df.empty:
        return {
            'risk_percentage': 0,
            'severity': 'Low',
            'likely_pest': 'No dataset available',
            'solution': 'Monitor the field regularly and use local agronomy advice.'
        }

    model = _load_model()
    if model is None:
        model = _train_and_save_model() or _load_model()

    crop_name = (crop or payload.get('crop') or '').strip() or 'Unknown'
    temperature = float(payload.get('temperature', 0))
    humidity = float(payload.get('humidity', 0))
    rainfall = float(payload.get('rainfall', 0))
    soil_moisture = float(payload.get('soil_moisture', payload.get('humidity', 0)))

    if model is None:
        return {
            'risk_percentage': 0,
            'severity': 'Low',
            'likely_pest': 'No model available',
            'solution': 'Monitor the field regularly and use local agronomy advice.'
        }

    row = pd.DataFrame([{
        'Crop': crop_name,
        'Temperature': temperature,
        'Humidity': humidity,
        'Rainfall': rainfall,
        'SoilMoisture': soil_moisture,
    }])
    risk = float(model.predict(row)[0])
    severity = 'High' if risk >= 60 else 'Medium' if risk >= 35 else 'Low'
    solution = 'Inspect weekly and apply preventive spray if pressure rises.'
    if severity == 'High':
        solution = 'Act quickly with targeted pest control and field scouting.'
    elif severity == 'Medium':
        solution = 'Increase monitoring and apply prevention steps early.'

    matching = df[df['Crop'].str.lower() == crop_name.lower()] if crop_name.lower() != 'unknown' else df
    if matching.empty:
        matching = df
    nearest = matching.sort_values(['RiskPercentage']).iloc[0]

    return {
        'risk_percentage': round(risk, 1),
        'severity': severity,
        'likely_pest': str(nearest['Pest']),
        'solution': solution,
    }
