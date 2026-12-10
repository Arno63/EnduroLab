"""Memberi skor dan mengurutkan kandidat sesi latihan."""

from .config import RECOMMENDATION_CONFIG  # noqa: F401  (dipertahankan agar sama dengan notebook)


def score_training_candidates(context, candidate_result):
    distribution = context["weekly_distribution"]

    training_days = distribution["training_days"]
    target_training_days = distribution["target_training_days"]

    training_gap = max(0, target_training_days - training_days)

    scored_candidates = []

    priority_scores = {
        1: 80,
        2: 70,
        3: 60,
        4: 50
    }

    for candidate in candidate_result["candidates"]:
        candidate_id = candidate["candidate_id"]

        score = priority_scores.get(candidate["priority"], 40)
        reasons = list(candidate["reasons"])

        if candidate_id in ["easy_ride", "long_ride", "indoor_ride"]:
            score += 10
            reasons.append("Cycling merupakan prioritas endurance.")

        elif candidate_id == "easy_run":
            score += 5
            reasons.append("Mendukung konsistensi latihan lari.")

        if candidate_id != "rest" and training_gap > 0:
            score += 5
            reasons.append(
                "Distribusi latihan mingguan masih di bawah target."
            )

        if candidate["status"] == "modified":
            score -= 15
            reasons.append(
                "Skor disesuaikan karena readiness membutuhkan modifikasi."
            )

        if candidate_id == "rest":
            score = 70
            reasons.append("Memberikan kesempatan pemulihan.")

        score = max(0, min(100, score))

        scored_candidates.append({
            **candidate,
            "score": score,
            "scoring_reasons": reasons
        })

    # Ranking:
    # 1. Skor tertinggi
    # 2. Jika seri, kandidat latihan didahulukan dari Rest
    # 3. Jika masih seri, gunakan priority
    scored_candidates = sorted(
        scored_candidates,
        key=lambda x: (
            -x["score"],
            x["candidate_id"] == "rest",
            x["priority"]
        )
    )

    return {
        "ranked_candidates": scored_candidates,
        "training_gap": training_gap,
        "training_days": training_days,
        "target_training_days": target_training_days,
        "scoring_status": "success"
    }
