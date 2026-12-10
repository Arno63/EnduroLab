"""Orkestrasi: safety -> context -> readiness -> kandidat -> skor -> penjelasan."""

from .candidates import generate_training_candidates
from .config import RECOMMENDATION_CONFIG
from .context import build_training_context
from .explain import explain_recommendation
from .readiness import evaluate_readiness
from .safety import evaluate_safety
from .scoring import score_training_candidates


def run_recommendation_engine(
    df,
    check_in,
    symptoms,
    reference_activity_id=None,
    as_of_date=None,
    window_days=None,
    mode=None
):
    # --------------------------------------
    # 1. MODE RESOLUTION
    # --------------------------------------

    # Backward compatibility:
    # - Ada reference_activity_id -> post_activity
    # - Tidak ada reference_activity_id -> weekly_review

    if mode is None:
        mode = (
            "post_activity"
            if reference_activity_id is not None
            else "weekly_review"
        )

    result = {
        "engine_status": None,
        "mode": mode,
        "safety": None,
        "readiness": None,
        "context": None,
        "candidates": None,
        "scoring": None,
        "recommendation": None
    }

    # --------------------------------------
    # 2. SAFETY GATE
    # --------------------------------------

    safety_result = evaluate_safety(symptoms)
    result["safety"] = safety_result

    if safety_result["status"] != "clear":
        result["engine_status"] = "blocked_by_safety"
        return result

        # --------------------------------------
    # 3. MODE VALIDATION
    # --------------------------------------

    valid_modes = RECOMMENDATION_CONFIG["modes"]

    if mode not in valid_modes:
        result["engine_status"] = "invalid_mode"
        return result

    if mode == "post_activity":

        if (
            reference_activity_id is None
            or as_of_date is not None
        ):
            result["engine_status"] = "invalid_mode_input"
            return result

    elif mode == "weekly_review":

        if reference_activity_id is not None:
            result["engine_status"] = "invalid_mode_input"
            return result

    # --------------------------------------
    # 4. BUILD TRAINING CONTEXT
    # --------------------------------------

    if mode == "post_activity":
        context = build_training_context(
            df,
            reference_activity_id=reference_activity_id,
            window_days=window_days
        )

    else:
        context = build_training_context(
            df,
            as_of_date=as_of_date,
            window_days=window_days
        )

    context["mode"] = mode
    result["context"] = context

    # --------------------------------------
    # 5. READINESS EVALUATION
    # --------------------------------------

    readiness = evaluate_readiness(check_in)
    result["readiness"] = readiness

    if readiness["status"] == "insufficient_data":
        result["engine_status"] = "insufficient_check_in"
        return result

    # --------------------------------------
    # 6. CANDIDATE GENERATION
    # --------------------------------------

    candidates = generate_training_candidates(
        df,
        context,
        readiness
    )

    result["candidates"] = candidates

    # --------------------------------------
    # 7. CANDIDATE SCORING
    # --------------------------------------

    scoring = score_training_candidates(
        context,
        candidates
    )

    result["scoring"] = scoring

    # --------------------------------------
    # 8. EXPLANATION
    # --------------------------------------

    recommendation = explain_recommendation(
        scoring,
        readiness,
        context
    )

    result["recommendation"] = recommendation
    result["engine_status"] = "success"

    return result
