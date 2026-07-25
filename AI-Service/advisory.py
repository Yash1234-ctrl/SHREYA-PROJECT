from pest_risk import predict_pest_risk
from predict_crop import predict_crop
from predict_fertilizer import predict_fertilizer
from soil_health import calculate_soil_health


def _build_action_plan(soil_score, crop, fertilizer_qty):
    actions = []
    if soil_score < 60:
        actions.append('Improve soil organic matter with compost, cover crops, and reduced tillage.')
    if crop:
        actions.append(f'Prioritize {crop} with balanced irrigation and pest monitoring during early growth stages.')
    if fertilizer_qty and fertilizer_qty > 20:
        actions.append('Split fertilizer applications to limit losses and improve nutrient uptake.')
    elif fertilizer_qty and fertilizer_qty <= 10:
        actions.append('Use lighter nutrient doses and monitor leaf color for deficiencies.')
    if not actions:
        actions.append('Maintain current practice with regular soil testing every 3 months.')
    return actions


def _build_insights(payload, soil_result):
    ph = float(payload.get('ph', 0))
    humidity = float(payload.get('humidity', 0))
    temperature = float(payload.get('temperature', 0))
    insights = []
    if ph < 6.0:
        insights.append('Soil pH is slightly acidic; liming may help improve nutrient availability.')
    elif ph > 7.5:
        insights.append('Soil pH is alkaline; consider acidifying amendments and choosing tolerant crops.')
    else:
        insights.append('Soil pH is in a healthy range for most field crops.')

    if humidity > 75:
        insights.append('High humidity suggests a greater need for disease prevention and airflow management.')
    if temperature > 32:
        insights.append('Heat stress is likely, so mulching and evening irrigation can help.')
    if soil_result.get('label') == 'Poor':
        insights.append('The soil health score is low, so start with basic fertility corrections before high-input plans.')
    return insights


def _build_fertilizer_details(payload, fertilizer_result):
    details = []
    n = float(payload.get('N', 0))
    p = float(payload.get('P', 0))
    k = float(payload.get('K', 0))

    if n < 60:
        details.append('Nitrogen is low, so a starter dose with nitrogen-rich fertilizer is recommended.')
    if p < 30:
        details.append('Phosphorus is low, which supports stronger root growth and early establishment.')
    if k < 40:
        details.append('Potassium is below target levels, so a potassium-focused supplement can improve resilience.')

    if not details:
        details.append('Nutrients appear balanced, so keep the current fertility plan and monitor the crop regularly.')

    return {
        'suggested_quantity': fertilizer_result.get('fertilizer_quantity'),
        'unit': 'kg/ha',
        'note': fertilizer_result.get('note') or 'This estimate is a starting point and should be adjusted after a soil test.',
        'details': details,
    }


def generate_farm_report(payload: dict):
    crop_result = predict_crop(payload)
    fertilizer_result = predict_fertilizer(payload)
    soil_result = calculate_soil_health(payload)
    crop_name = crop_result.get('crop') if isinstance(crop_result, dict) else None
    pest_result = predict_pest_risk(payload, crop_name)

    fertilizer_qty = fertilizer_result.get('fertilizer_quantity')
    report = {
        'crop_recommendation': crop_result,
        'fertilizer_recommendation': _build_fertilizer_details(payload, fertilizer_result),
        'soil_health': soil_result,
        'pest_risk': pest_result,
        'action_plan': _build_action_plan(soil_result.get('score', 0), crop_result.get('crop'), fertilizer_qty),
        'insights': _build_insights(payload, soil_result),
    }
    return report
