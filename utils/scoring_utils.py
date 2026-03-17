def calculate_trust_score(
        verification_score,
        innovation_score,
        cyber_score
):

    weights = {
        "verification": 0.5,
        "innovation": 0.3,
        "cyber": 0.2
    }

    trust_score = (

        verification_score * weights["verification"] +
        innovation_score * weights["innovation"] +
        cyber_score * weights["cyber"]

    )

    return round(trust_score, 2)


def get_risk_level(score):

    if score >= 80:
        return "Low Risk"

    elif score >= 60:
        return "Moderate Risk"

    elif score >= 40:
        return "High Risk"

    else:
        return "Critical Risk"