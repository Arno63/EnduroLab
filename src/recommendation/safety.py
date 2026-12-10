"""Safety gate: memeriksa gejala sebelum rekomendasi diberikan."""

from .config import SAFETY_CONFIG


def evaluate_safety(symptoms):
    """
    Mengevaluasi gejala sebelum rekomendasi latihan diberikan.
    """

    if not isinstance(symptoms, dict):
        return {
            "status": "insufficient_data",
            "reasons": ["Input gejala harus berupa dictionary."]
        }

    required = SAFETY_CONFIG["required_symptoms"]

    missing = [
        symptom for symptom in required
        if symptom not in symptoms
    ]

    if missing:
        return {
            "status": "insufficient_data",
            "reasons": [
                f"Data gejala belum lengkap: {', '.join(missing)}"
            ]
        }

    invalid = [
        symptom for symptom in required
        if not isinstance(symptoms[symptom], bool)
    ]

    if invalid:
        return {
            "status": "insufficient_data",
            "reasons": [
                f"Nilai gejala harus boolean: {', '.join(invalid)}"
            ]
        }

    warnings = [
        symptom for symptom in required
        if symptoms[symptom] is True
    ]

    if warnings:
        return {
            "status": "safety_hold",
            "reasons": [
                f"Gejala peringatan terdeteksi: {', '.join(warnings)}"
            ]
        }

    return {
        "status": "clear",
        "reasons": []
    }
