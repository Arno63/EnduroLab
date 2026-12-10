"""Evaluasi kesiapan latihan dari check-in pengguna."""

import pandas as pd

from .config import RECOMMENDATION_CONFIG


def evaluate_readiness(check_in):

    # ==========================================
    # 1. INPUT VALIDATION
    # ==========================================

    if not isinstance(check_in, dict):
        return {
            "status": "insufficient_data",
            "available_time_min": 0,
            "constraints": [],
            "reasons": [
                "Informasi check-in belum tersedia."
            ]
        }

    check_config = RECOMMENDATION_CONFIG["check_in"]

    required_fields = check_config["required_fields"]

    missing_fields = [
        field for field in required_fields
        if field not in check_in or check_in[field] is None
    ]

    if missing_fields:
        return {
            "status": "insufficient_data",
            "available_time_min": 0,
            "constraints": [],
            "reasons": [
                f"Informasi check-in belum lengkap: {missing_fields}"
            ]
        }

    # ==========================================
    # 2. READ CHECK-IN VALUES
    # ==========================================

    energy = check_in["energy"]
    sleep = check_in["sleep"]
    muscle = check_in["muscle_condition"]

    weather = check_in.get("weather", "unknown")

    if weather is None or weather == "":
        weather = "unknown"

    available_time = check_in["available_time_min"]

    # ==========================================
    # 3. VALID VALUE CHECK
    # ==========================================

    valid_values = {
        "energy": check_config["energy"],
        "sleep": check_config["sleep"],
        "muscle_condition": check_config["muscle_condition"],
        "weather": check_config["weather"]
    }

    actual_values = {
        "energy": energy,
        "sleep": sleep,
        "muscle_condition": muscle,
        "weather": weather
    }

    invalid_fields = []

    for field, valid_options in valid_values.items():
        if actual_values[field] not in valid_options:
            invalid_fields.append(field)

    if invalid_fields:
        return {
            "status": "insufficient_data",
            "available_time_min": 0,
            "constraints": [],
            "reasons": [
                f"Nilai check-in tidak valid: {invalid_fields}"
            ]
        }

    # ==========================================
    # 4. VALIDATE AVAILABLE TIME
    # ==========================================

    if isinstance(available_time, bool):
        return {
            "status": "insufficient_data",
            "available_time_min": 0,
            "constraints": [],
            "reasons": [
                "Available time harus berupa angka >= 0."
            ]
        }

    try:
        available_time = float(available_time)

        if not pd.notna(available_time) or available_time < 0:
            raise ValueError

    except (TypeError, ValueError):
        return {
            "status": "insufficient_data",
            "available_time_min": 0,
            "constraints": [],
            "reasons": [
                "Available time harus berupa angka >= 0."
            ]
        }

    # ==========================================
    # 5. INITIALIZE READINESS
    # ==========================================

    status = "ready"
    constraints = []
    reasons = []

    # ==========================================
    # 6. MUSCLE CONDITION
    # ==========================================

    if muscle == "severe_soreness":
        status = "rest_recommended"
        reasons.append(
            "Severe muscle soreness requires recovery."
        )

    elif (
        muscle == "moderate_soreness"
        and (energy == "low" or sleep == "poor")
    ):
        status = "rest_recommended"
        reasons.append(
            "Muscle soreness combined with poor recovery."
        )

    elif (
        energy == "low"
        or sleep == "poor"
        or muscle in ["mild_soreness", "moderate_soreness"]
    ):
        status = "modified"
        reasons.append(
            "Recovery condition suggests reducing training load."
        )

    # ==========================================
    # 7. WEATHER CONDITIONS
    # ==========================================

    if weather in ["hot", "very_hot"]:
        if status == "ready":
            status = "modified"

        constraints.extend([
            "avoid_peak_heat",
            "reduce_duration",
            "reduce_intensity"
        ])

        reasons.append(
            "Hot weather requires training adjustments."
        )

    elif weather == "rainy":
        if status == "ready":
            status = "modified"

        constraints.append("consider_indoor_training")

        reasons.append(
            "Rainy weather requires training adjustments."
        )

    # ==========================================
    # 8. AVAILABLE TIME
    # ==========================================

    min_duration = check_config["min_session_duration_min"]

    if available_time == 0:
        constraints.append("no_training_time")
        reasons.append(
            "No training time is available."
        )

    elif available_time < min_duration:
        constraints.append("short_session_only")
        reasons.append(
            "Available time is limited."
        )

    # ==========================================
    # 9. FINAL RESULT
    # ==========================================

    return {
        "status": status,
        "available_time_min": available_time,
        "constraints": list(dict.fromkeys(constraints)),
        "reasons": reasons
    }
