def calculate_soil_health(payload: dict):
    score = 0
    n = float(payload.get('N', 0))
    p = float(payload.get('P', 0))
    k = float(payload.get('K', 0))
    ph = float(payload.get('ph', 0))
    moisture = float(payload.get('moisture', payload.get('humidity', 0)))

    def score_level(value, thresholds):
        if value < thresholds[0]:
            return 10
        if value < thresholds[1]:
            return 20
        if value < thresholds[2]:
            return 15
        return 20

    score += score_level(n, [40, 80, 120])
    score += score_level(p, [15, 35, 60])
    score += score_level(k, [30, 55, 90])
    score += score_level(ph, [5.5, 6.5, 7.5])
    score += score_level(moisture, [20, 40, 60])

    if score >= 90:
        label = 'Excellent'
    elif score >= 70:
        label = 'Good'
    elif score >= 50:
        label = 'Average'
    else:
        label = 'Poor'

    return {'score': score, 'label': label}
