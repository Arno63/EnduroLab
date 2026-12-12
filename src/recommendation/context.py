"""Membangun konteks latihan (ringkasan mingguan, recovery, kualitas data)."""

import pandas as pd

from .config import RECOMMENDATION_CONFIG


def build_training_context(
    df,
    reference_activity_id=None,
    as_of_date=None,
    window_days=None
):
    data = df.copy()

    required_columns = [
        "activity_id",
        "activity_date",
        "activity_type"
    ]

    missing_columns = [
        col for col in required_columns
        if col not in data.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    data["activity_date"] = pd.to_datetime(
        data["activity_date"],
        errors="coerce"
    )

    data = data.dropna(
        subset=["activity_date"]
    ).copy()

    if data.empty:
        raise ValueError(
            "Dataset tidak memiliki activity_date yang valid."
        )

    # --------------------------------------
    # 1. DETERMINE REFERENCE DATE
    # --------------------------------------
    reference_cutoff_exclusive = None

    if reference_activity_id is not None:

        reference_rows = data[
            data["activity_id"] == reference_activity_id
        ]

        if reference_rows.empty:
            raise ValueError(
                "reference_activity_id tidak ditemukan."
            )

        reference_date = reference_rows[
            "activity_date"
        ].max()

    elif as_of_date is not None:

        reference_date = pd.Timestamp(as_of_date)

        # Jika input hanya berupa tanggal (00:00:00),
        # seluruh aktivitas pada tanggal tersebut ikut dihitung.
        if reference_date == reference_date.normalize():

            reference_cutoff_exclusive = (
                reference_date + pd.Timedelta(days=1)
            )

    else:

        reference_date = data[
            "activity_date"
        ].max()

    reference_date = pd.Timestamp(reference_date)

    if reference_date.tz is not None:
        reference_date = reference_date.tz_localize(None)

    # --------------------------------------
    # 2. FILTER HISTORICAL DATA
    # --------------------------------------

    if reference_cutoff_exclusive is not None:

        historical = data[
            data["activity_date"] < reference_cutoff_exclusive
        ].copy()

    else:

        historical = data[
            data["activity_date"] <= reference_date
        ].copy()

    if historical.empty:
        raise ValueError(
            "Tidak ada aktivitas sebelum reference_date."
        )

    # --------------------------------------
    # 3. WEEKLY WINDOW
    # --------------------------------------

    if window_days is None:
        window_days = RECOMMENDATION_CONFIG[
            "weekly_training"
        ]["window_days"]

    window_days = int(window_days)

    if window_days <= 0:
        raise ValueError(
            "window_days harus lebih besar dari 0."
        )

    window_end = reference_date.normalize()

    window_start = (
        window_end
        - pd.Timedelta(days=window_days - 1)
    )

    recent = historical[
        (historical["activity_date"].dt.normalize() >= window_start)
        & (historical["activity_date"].dt.normalize() <= window_end)
    ].copy()

    recent["training_date"] = (
        recent["activity_date"]
        .dt.strftime("%Y-%m-%d")
    )

    # --------------------------------------
    # 4. WEEKLY DISTRIBUTION
    # --------------------------------------

    daily_distribution = (
        recent.groupby("training_date")
        .agg(
            total_sessions=("activity_id", "count"),
            activity_types=(
                "activity_type",
                lambda x: sorted(
                    x.dropna().unique().tolist()
                )
            )
        )
        .reset_index()
        .sort_values("training_date")
    )

    total_sessions = int(len(recent))

    training_days = int(
        recent["training_date"].nunique()
    )

    rest_days = int(
        window_days - training_days
    )

    weekly_distribution = {
        "window_days": window_days,
        "window_start_date": window_start.strftime("%Y-%m-%d"),
        "window_end_date": window_end.strftime("%Y-%m-%d"),
        "total_sessions": total_sessions,
        "training_days": training_days,
        "rest_days": rest_days,
        "target_training_days": int(
            RECOMMENDATION_CONFIG[
                "weekly_training"
            ]["target_training_days"]
        ),
        "target_rest_days": int(
            RECOMMENDATION_CONFIG[
                "weekly_training"
            ]["target_rest_days"]
        ),
        "daily_distribution": (
            daily_distribution.to_dict(
                orient="records"
            )
        )
    }

    
    # --------------------------------------
    # 5. WEEKLY SUMMARY
    # --------------------------------------

    activity_counts = (
        recent["activity_type"]
        .value_counts()
        .to_dict()
    )

    # Jarak hanya untuk running dan outdoor cycling
    distance_activities = recent[
        recent["activity_type"].isin([
            "running",
            "cycling"
        ])
    ]

    valid_distance = distance_activities[
        distance_activities["distance_km"].notna()
    ]

    weekly_distance_km = float(
        valid_distance["distance_km"].sum()
    )

    weekly_summary = {
        "total_sessions": total_sessions,
        "training_days": training_days,
        "rest_days": rest_days,
        "running_sessions": int(
            activity_counts.get("running", 0)
        ),
        "cycling_sessions": int(
            activity_counts.get("cycling", 0)
        ),
        "indoor_cycling_sessions": int(
            activity_counts.get("indoor_cycling", 0)
        ),
        "weekly_distance_km": round(
            weekly_distance_km, 2
        ),
        "weekly_distance_available_sessions": int(
            len(valid_distance)
        ),
        "weekly_distance_missing_sessions": int(
            len(distance_activities) - len(valid_distance)
        )
    }

    # --------------------------------------
    # 6. RECOVERY CONTEXT
    # --------------------------------------

    previous_activities = historical[
        historical["activity_date"] < window_start
    ]

    if previous_activities.empty:
        last_activity_date = None
        days_since_previous_activity = None
    else:
        last_activity_date = previous_activities[
            "activity_date"
        ].max()

        days_since_previous_activity = int(
            (window_start - last_activity_date.normalize()).days
        )

    recovery_context = {
        "last_activity_date": (
            last_activity_date
            if last_activity_date is not None
            else None
        ),
        "days_since_previous_activity": (
            days_since_previous_activity
        )
    }

    # --------------------------------------
    # 7. DATA QUALITY
    # --------------------------------------

    original_dates = pd.to_datetime(
        df["activity_date"],
        errors="coerce"
    )

    invalid_activity_dates_removed = int(
        original_dates.isna().sum()
    )

    data_quality = {
        "historical_sessions": int(len(historical)),
        "invalid_activity_dates_removed": (
            invalid_activity_dates_removed
        )
    }
    # --------------------------------------
    # 8. FINAL CONTEXT
    # --------------------------------------

    latest_row = (
        historical.sort_values("activity_date")
        .iloc[-1]
    )

    # Ubah missing values menjadi None agar
    # output dapat direpresentasikan sebagai JSON.
    latest_activity = {
        key: (
            None if pd.isna(value) else value
        )
        for key, value in latest_row.items()
    }

    context = {
        "reference_date": reference_date,
        "window_days": window_days,
        "latest_activity": latest_activity,
        "weekly_summary": weekly_summary,
        "weekly_distribution": weekly_distribution,
        "recovery_context": recovery_context,
        "data_quality": data_quality
    }

    return context
