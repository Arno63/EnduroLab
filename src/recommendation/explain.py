"""Menyusun penjelasan dan output akhir rekomendasi."""

def explain_recommendation(scoring_result, readiness, context):

    ranked = scoring_result.get("ranked_candidates", [])
    readiness_status = readiness.get("status")

    # --------------------------------------
    # 1. CONTEXT SUMMARY
    # --------------------------------------

    weekly = context.get("weekly_summary", {}) if context else {}
    distribution = context.get("weekly_distribution", {}) if context else {}

    context_summary = {
        "weekly_sessions": int(
            weekly.get("total_sessions", 0) or 0
        ),
        "training_days": int(
            distribution.get("training_days", 0) or 0
        ),
        "rest_days": int(
            distribution.get("rest_days", 0) or 0
        ),
        "running_sessions": int(
            weekly.get("running_sessions", 0) or 0
        ),
        "cycling_sessions": int(
            weekly.get("cycling_sessions", 0) or 0
        ),
        "indoor_cycling_sessions": int(
            weekly.get("indoor_cycling_sessions", 0) or 0
        ),
        "weekly_distance_km": weekly.get(
            "weekly_distance_km"
        ),
        "weekly_distance_available_sessions": int(
            weekly.get("weekly_distance_available_sessions", 0) or 0
        ),
        "weekly_distance_missing_sessions": int(
            weekly.get("weekly_distance_missing_sessions", 0) or 0
        ),
        "readiness_status": readiness_status,
        "weekly_training_gap": int(
            scoring_result.get("training_gap", 0) or 0
        )
    }

    # --------------------------------------
    # 2. STANDARD OUTPUT STRUCTURE
    # --------------------------------------

    disclaimer = (
        "Rekomendasi merupakan panduan berbasis aturan, "
        "bukan diagnosis medis atau jaminan keamanan latihan. "
        "Pengguna tetap menentukan keputusan akhir."
    )

    output = {
        "status": None,
        "recommendation": None,
        "message": "",
        "alternatives": [],
        "environmental_notes": [],
        "context_summary": context_summary,
        "readiness_reasons": list(
            readiness.get("reasons", []) or []
        ),
        "disclaimer": disclaimer
    }

    # --------------------------------------
    # 3. INSUFFICIENT DATA
    # --------------------------------------

    if readiness_status == "insufficient_data":

        output.update({
            "status": "insufficient_data",
            "message": (
                "Lengkapi data check-in sebelum menerima rekomendasi."
            )
        })

        return output

    # --------------------------------------
    # 4. INSUFFICIENT TRAINING TIME
    # --------------------------------------

    if (
        readiness_status in ["ready", "modified"]
        and any(
            constraint in readiness.get("constraints", [])
            for constraint in [
                "short_session_only",
                "no_training_time"
            ]
        )
        and not any(
            candidate.get("activity_type") != "rest"
            for candidate in ranked
        )
    ):

        output.update({
            "status": "insufficient_training_time",
            "message": (
                "Waktu yang tersedia belum mencukupi untuk "
                "sesi latihan minimum EnduroLab. "
                "Pertimbangkan menjadwalkan ulang latihan."
            )
        })

        return output

    # --------------------------------------
    # 5. REST RECOMMENDED BY READINESS
    # --------------------------------------

    if readiness_status == "rest_recommended":

        output.update({
            "status": "rest_recommended",
            "recommendation": {
                "session_type": "rest",
                "session_name": "Rest Day",
                "activity_type": "rest",
                "duration_min": 0,
                "status": "eligible",
                "rank": 1,
                "score": None,
                "reasons": [
                    "Prioritaskan pemulihan karena kondisi otot memerlukan istirahat."
                ],
                "readiness_reasons": output["readiness_reasons"]
            },
            "message": (
                "Hari ini direkomendasikan untuk beristirahat "
                "dan memulihkan kondisi tubuh."
            )
        })

        return output

    # --------------------------------------
    # 6. NO CANDIDATES
    # --------------------------------------

    if not ranked:

        output.update({
            "status": "no_training_recommendation",
            "message": (
                "Belum tersedia kandidat latihan yang sesuai."
            )
        })

        return output

    # --------------------------------------
    # 7. SESSION LABELS
    # --------------------------------------

    session_labels = {
        "easy_run": "Easy Run",
        "easy_ride": "Easy Ride",
        "long_ride": "Long Ride",
        "indoor_ride": "Indoor Ride",
        "strength": "Strength Training",
        "rest": "Rest Day"
    }

    selected = ranked[0]

    # --------------------------------------
    # 8. REST IS TOP-RANKED
    # --------------------------------------

    if selected["candidate_id"] == "rest":

        output.update({
            "status": "rest_recommended",
            "recommendation": {
                "session_type": "rest",
                "session_name": "Rest Day",
                "activity_type": "rest",
                "duration_min": 0,
                "status": "eligible",
                "rank": 1,
                "score": int(selected["score"]),
                "reasons": list(
                    selected.get("scoring_reasons", [])
                ),
                "readiness_reasons": output["readiness_reasons"]
            },
            "message": (
                "Rest Day menjadi rekomendasi utama berdasarkan "
                "prioritas dan distribusi latihan mingguan."
            )
        })

        return output

    # --------------------------------------
    # 9. MAIN RECOMMENDATION
    # --------------------------------------

    recommendation = {
        "session_type": selected["candidate_id"],
        "session_name": session_labels.get(
            selected["candidate_id"],
            selected["candidate_id"]
        ),
        "activity_type": selected["activity_type"],
        "duration_min": int(selected["duration_min"]),
        "status": selected["status"],
        "rank": 1,
        "score": int(selected["score"]),
        "reasons": list(
            selected.get("scoring_reasons", [])
        ),
        "readiness_reasons": output["readiness_reasons"]
    }

    # --------------------------------------
    # 10. ENVIRONMENTAL NOTES
    # --------------------------------------

    environmental_messages = {
        "avoid_peak_heat": "Hindari latihan pada jam terpanas.",
        "reduce_duration": "Kurangi durasi latihan.",
        "reduce_intensity": "Pertahankan intensitas rendah.",
        "consider_indoor_training": (
            "Pertimbangkan latihan di dalam ruangan."
        )
    }

    environmental_notes = []

    for constraint in readiness.get("constraints", []):
        if constraint in environmental_messages:
            environmental_notes.append(
                environmental_messages[constraint]
            )

    # --------------------------------------
    # 11. ALTERNATIVES
    # --------------------------------------

    alternatives = []

    for rank, candidate in enumerate(ranked[1:3], start=2):

        alternatives.append({
            "session_type": candidate["candidate_id"],
            "session_name": session_labels.get(
                candidate["candidate_id"],
                candidate["candidate_id"]
            ),
            "activity_type": candidate["activity_type"],
            "duration_min": int(candidate["duration_min"]),
            "status": candidate["status"],
            "rank": rank,
            "score": int(candidate["score"])
        })

    # --------------------------------------
    # 12. FINAL SUCCESS OUTPUT
    # --------------------------------------

    output.update({
        "status": "success",
        "recommendation": recommendation,
        "message": (
            f"{recommendation['session_name']} selama "
            f"{recommendation['duration_min']} menit menjadi "
            "kandidat dengan skor tertinggi berdasarkan aturan EnduroLab."
        ),
        "alternatives": alternatives,
        "environmental_notes": environmental_notes
    })

    return output
