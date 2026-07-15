import json
from pathlib import Path

DATASET_ROOT = Path("dataset/requests_dataset/commits")


def calculate_risk(commit_dir: Path):

    change_summary_path = (
        commit_dir / "change_summary.json"
    )

    if not change_summary_path.exists():
        return None

    try:
        change_summary = json.loads(
            change_summary_path.read_text(
                encoding="utf-8",
                errors="ignore"
            )
        )

    except Exception:
        return None

    raw_metrics = change_summary.get(
        "raw_metrics",
        {}
    )

    files_changed = raw_metrics.get(
        "files_changed",
        []
    )

    lines_added = raw_metrics.get(
        "lines_added",
        0
    )

    lines_removed = raw_metrics.get(
        "lines_removed",
        0
    )

    total_change_size = (
        lines_added + lines_removed
    )

    test_files = [
        f for f in files_changed
        if "test" in f.lower()
    ]

    risk_score = 0

    # Many files changed
    if len(files_changed) > 5:
        risk_score += 2

    elif len(files_changed) > 2:
        risk_score += 1

    # Large modification
    if total_change_size > 200:
        risk_score += 2

    elif total_change_size > 50:
        risk_score += 1

    # Presence of tests reduces risk
    if len(test_files) > 0:
        risk_score -= 1

    # Normalize score
    if risk_score <= 1:
        risk_level = "low"

    elif risk_score <= 3:
        risk_level = "medium"

    else:
        risk_level = "high"

    report = {

        "raw_metrics": {
            "risk_score": risk_score,
            "risk_level": risk_level,
            "files_changed_count":
                len(files_changed),
            "test_files_detected":
                len(test_files),
            "change_size":
                total_change_size
        },

        "interpretation": {
            "severity": risk_level,
            "meaning": (
                f"This commit has an estimated "
                f"{risk_level} regression risk."
            )
        },

        "summary_for_humans": (
            f"This commit modifies "
            f"{len(files_changed)} file(s) "
            f"with a total change size of "
            f"{total_change_size} lines. "
            f"{len(test_files)} test file(s) "
            f"were detected. The overall "
            f"regression risk is considered "
            f"{risk_level}."
        )
    }

    output_path = (
        commit_dir / "regression_report.json"
    )

    output_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print(
        f"Regression analysis completed for "
        f"{commit_dir.name}"
    )


if __name__ == "__main__":

    for commit_dir in DATASET_ROOT.iterdir():

        if (
            commit_dir.is_dir()
            and commit_dir.name.startswith("commit_")
        ):

            calculate_risk(commit_dir)