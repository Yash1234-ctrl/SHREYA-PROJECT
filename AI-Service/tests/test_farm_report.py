import importlib.util
from pathlib import Path

import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import advisory


def test_generate_farm_report_builds_detailed_advice(monkeypatch):
    monkeypatch.setattr(advisory, 'predict_crop', lambda payload: {'crop': 'maize'})
    monkeypatch.setattr(advisory, 'predict_fertilizer', lambda payload: {'fertilizer_quantity': 15.5})
    monkeypatch.setattr(advisory, 'calculate_soil_health', lambda payload: {'score': 78, 'label': 'Good'})
    monkeypatch.setattr(advisory, 'predict_pest_risk', lambda payload, crop: {
        'risk_percentage': 62,
        'severity': 'High',
        'likely_pest': 'Aphids',
        'solution': 'Inspect weekly and apply preventive spray if pressure rises.'
    })

    report = advisory.generate_farm_report({
        'N': 80,
        'P': 40,
        'K': 60,
        'temperature': 28,
        'humidity': 70,
        'ph': 6.5,
        'rainfall': 100,
    })

    assert report['crop_recommendation']['crop'] == 'maize'
    assert report['fertilizer_recommendation']['suggested_quantity'] == 15.5
    assert report['soil_health']['score'] == 78
    assert report['soil_health']['label'] == 'Good'
    assert report['action_plan']
    assert report['insights']
