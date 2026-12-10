"""Membuat kandidat sesi latihan berdasarkan konteks dan readiness."""

import pandas as pd

from .config import RECOMMENDATION_CONFIG


def generate_training_candidates(df, context, readiness):

    candidates = []

    weekly = context["weekly_summary"]
    distribution = context["weekly_distribution"]

    weekly_config = RECOMMENDATION_CONFIG["weekly_training"]
    cycling_config = RECOMMENDATION_CONFIG["cycling"]
    check_config = RECOMMENDATION_CONFIG["check_in"]

    allowed_candidates = RECOMMENDATION_CONFIG["candidate_sessions"]
    min_duration = check_config["min_session_duration_min"]

    training_days = distribution["training_days"]
    total_sessions = distribution["total_sessions"]

    max_sessions = weekly_config.get("max_sessions", 5)
    max_training_days = weekly_config.get("max_training_days", 5)

    available_time = readiness.get("available_time_min")
    readiness_status = readiness.get("status", "insufficient_data")
    constraints = readiness.get("constraints", [])

    # ==========================================
    # 1. HELPER
    # ==========================================

    def add_candidate(
        candidate_id,
        activity_type,
        duration_min,
        priority,
        reasons,
        status="eligible"
    ):
        if candidate_id not in allowed_candidates:
            return

        candidates.append({
            "candidate_id": candidate_id,
            "activity_type": activity_type,
            "duration_min": duration_min,
            "priority": priority,
            "reasons": reasons,
            "status": status
        })

    # ==========================================
    # 2. REST OPTION
    # ==========================================

    add_candidate(
        candidate_id="rest",
        activity_type="rest",
        duration_min=0,
        priority=1,
        reasons=["Memberikan waktu pemulihan."]
    )

    # ==========================================
    # 3. READINESS CHECK
    # ==========================================

    if readiness_status in [
        "insufficient_data",
        "rest_recommended"
    ]:
        return {
            "candidates": candidates,
            "training_days": training_days,
            "total_sessions": total_sessions,
            "weekly_limit": max_sessions,
            "generation_status": readiness_status
        }

    # ==========================================
    # 4. AVAILABLE TIME CHECK
    # ==========================================

    if (
        available_time is None
        or "no_training_time" in constraints
        or available_time < min_duration
    ):
        return {
            "candidates": candidates,
            "training_days": training_days,
            "total_sessions": total_sessions,
            "weekly_limit": max_sessions,
            "generation_status": "insufficient_training_time"
        }

    # ==========================================
    # 5. WEEKLY TRAINING LIMIT
    # ==========================================

    if (
        total_sessions >= max_sessions
        or training_days >= max_training_days
    ):
        return {
            "candidates": candidates,
            "training_days": training_days,
            "total_sessions": total_sessions,
            "weekly_limit": max_sessions,
            "generation_status": "weekly_limit_reached"
        }

    # ==========================================
    # 6. DETERMINE DURATION
    # ==========================================

    default_duration = min(available_time, 60)

    reduce_duration = "reduce_duration" in constraints
    reduce_intensity = "reduce_intensity" in constraints
    consider_indoor = "consider_indoor_training" in constraints

    if reduce_duration:
        default_duration = min(default_duration, 45)

    modified_status = (
        "modified"
        if readiness_status == "modified"
        else "eligible"
    )

    # ==========================================
    # 7. RUNNING CANDIDATE
    # ==========================================

    add_candidate(
        candidate_id="easy_run",
        activity_type="running",
        duration_min=default_duration,
        priority=3,
        reasons=[
            "Menjaga konsistensi latihan lari.",
            "Mendukung pengembangan aerobic fitness."
        ],
        status=modified_status
    )

   
    # ==========================================
    # 8. OUTDOOR CYCLING CANDIDATE
    # ==========================================

    if not consider_indoor:
        add_candidate(
            candidate_id="easy_ride",
            activity_type="cycling",
            duration_min=default_duration,
            priority=2,
            reasons=[
                "Mendukung prioritas endurance cycling.",
                "Intensitas diarahkan ke zona aerobik ringan."
            ],
            status=modified_status
        )

    # ==========================================
    # 9. INDOOR CYCLING CANDIDATE
    # ==========================================

    if consider_indoor:
        add_candidate(
            candidate_id="indoor_ride",
            activity_type="indoor_cycling",
            duration_min=default_duration,
            priority=2,
            reasons=[
                "Alternatif bersepeda ketika cuaca tidak mendukung.",
                "Dapat dipilih jika fasilitas indoor tersedia.",
                "Intensitas diarahkan ke zona aerobik ringan."
            ],
            status=modified_status
        )

    # ==========================================
    # 10. LONG RIDE CANDIDATE
    # ==========================================

    target_long_ride = cycling_config.get(
        "long_ride_target_km", 50
    )

    
    # Batas awal jendela evaluasi
    window_start = pd.Timestamp(
        distribution["window_start_date"]
    )

    # Batas akhir eksklusif:
    # awal hari setelah window_end_date
    window_end_exclusive = (
        pd.Timestamp(distribution["window_end_date"])
        + pd.Timedelta(days=1)
    )

    # Parse tanggal aktivitas satu kali
    activity_dates = pd.to_datetime(
        df["activity_date"],
        errors="coerce"
    )

    # Ambil seluruh cycling dalam jendela evaluasi,
    # termasuk aktivitas pada hari terakhir sampai 23:59:59.
    recent_cycling_mask = (
        df["activity_type"].eq("cycling")
        & activity_dates.ge(window_start)
        & activity_dates.lt(window_end_exclusive)
    )

    recent_cycling = df.loc[
        recent_cycling_mask
    ].copy()


    recent_distances = pd.to_numeric(
        recent_cycling["distance_km"],
        errors="coerce"
    ).dropna()

    longest_recent_ride = (
        recent_distances.max()
        if not recent_distances.empty
        else 0
    )

    if (
        longest_recent_ride < target_long_ride
        and available_time >= 90
        and not reduce_duration
        and not reduce_intensity
        and not consider_indoor
    ):
        add_candidate(
            candidate_id="long_ride",
            activity_type="cycling",
            duration_min=min(available_time, 180),
            priority=1,
            reasons=[
                f"Target endurance cycling {target_long_ride} km belum tercapai.",
                "Mendukung persiapan ultra cycling."
            ],
            status=modified_status
        )

    # ==========================================
    # 11. STRENGTH CANDIDATE
    # ==========================================

    add_candidate(
        candidate_id="strength",
        activity_type="strength",
        duration_min=min(default_duration, 30),
        priority=4,
        reasons=[
            "Mendukung kekuatan otot dan stabilitas tubuh."
        ],
        status=modified_status
    )

    # ==========================================
    # 12. FINAL RESULT
    # ==========================================

    return {
        "candidates": candidates,
        "training_days": training_days,
        "total_sessions": total_sessions,
        "weekly_limit": max_sessions,
        "generation_status": "success"
    }
