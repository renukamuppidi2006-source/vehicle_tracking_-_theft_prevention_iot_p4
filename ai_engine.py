import numpy as np

def calculate_risk(df, speed, fuel):

    risk = 0

    # speed anomaly detection
    risk += min(max(speed - 40, 0) * 0.7, 50)

    # fuel behavior
    if fuel < 20:
        risk += 30
    elif fuel < 40:
        risk += 10

    # volatility detection
    risk += min(df["Speed"].std() * 1.5, 20)

    # sudden spike detection
    if len(df) > 2:
        spike = abs(df["Speed"].iloc[-1] - df["Speed"].iloc[-2])
        if spike > 30:
            risk += 15

    return round(min(risk, 100), 2)


def get_status(risk, speed, fuel):

    if risk >= 75:
        return "🚨 THEFT ALERT"
    elif risk >= 50:
        return "⚠ SUSPICIOUS ACTIVITY"
    elif fuel < 20:
        return "⛽ LOW FUEL"
    elif speed > 80:
        return "🚗 OVER SPEED"
    else:
        return "✅ NORMAL"