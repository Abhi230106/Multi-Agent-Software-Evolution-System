import json
from pathlib import Path

DATASET_ROOT = Path("dataset/requests_dataset/commits")


def load_json(path: Path):

    if not path.exists():
        return {}

    try:
        return json.loads(
            path.read_text(
                encoding="utf-8",
                errors="ignore"
            )
        )

    except Exception:
        return {}


def analyze_commit(commit_dir: Path):

    change_summary = load_json(
        commit_dir / "change_summary.json"
    )

    architecture_report = load_json(
        commit_dir / "architecture_report.json"
    )

    dependency_report = load_json(
        commit_dir / "dependency_report.json"
    )

    regression_report = load_json(
        commit_dir / "regression_report.json"
    )

    suggestions = []

    # -------------------------
    # Extract metrics
    # -------------------------

    raw_change = change_summary.get(
        "raw_metrics",
        {}
    )

    raw_dependency = dependency_report.get(
        "raw_metrics",
        {}
    )

    raw_regression = regression_report.get(
        "raw_metrics",
        {}
    )

    raw_architecture = architecture_report.get(
        "raw_metrics",
        {}
    )

    files_changed = len(
        raw_change.get(
            "files_changed",
            []
        )
    )

    dependency_count = raw_dependency.get(
        "dependency_count",
        0
    )

    risk_level = raw_regression.get(
        "risk_level",
        "low"
    )

    architecture_violations = raw_architecture.get(
        "violation_count",
        0
    )

    # -------------------------
    # Heuristic Suggestions
    # -------------------------

    if files_changed > 5:

        suggestions.append({
            "type": "commit_size",
            "priority": "medium",
            "recommendation":
                "Consider splitting this commit into smaller logical units."
        })

    if dependency_count > 20:

        suggestions.append({
            "type": "dependency_management",
            "priority": "medium",
            "recommendation":
                "Dependency count is increasing. Consider reducing unnecessary imports or modularizing dependencies."
        })

    if risk_level == "high":

        suggestions.append({
            "type": "testing",
            "priority": "high",
            "recommendation":
                "High regression risk detected. Add or improve automated tests."
        })

    if architecture_violations > 5:

        suggestions.append({
            "type": "architecture",
            "priority": "medium",
            "recommendation":
                "Architectural coupling detected. Consider improving module separation."
        })

    if len(suggestions) == 0:

        suggestions.append({
            "type": "healthy_commit",
            "priority": "low",
            "recommendation":
                "No major refactoring concerns detected in this commit."
        })

    # -------------------------
    # Build Final Report
    # -------------------------

    report = {

        "raw_metrics": {
            "suggestion_count":
                len(suggestions),
            "suggestions":
                suggestions
        },

        "interpretation": {
            "severity": (
                "high"
                if any(
                    s["priority"] == "high"
                    for s in suggestions
                )
                else "medium"
            ),

            "meaning":
                "Refactoring opportunities were analyzed based on structural and regression indicators."
        },

        "summary_for_humans": (
            f"This commit generated "
            f"{len(suggestions)} refactoring recommendation(s). "
            f"The system analyzed commit size, dependency growth, "
            f"architecture pressure, and regression risk."
        )
    }

    output_path = (
        commit_dir / "refactor_suggestions.json"
    )

    output_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print(
        f"Refactor suggestions generated for "
        f"{commit_dir.name}"
    )


if __name__ == "__main__":

    for commit_dir in DATASET_ROOT.iterdir():

        if (
            commit_dir.is_dir()
            and commit_dir.name.startswith("commit_")
        ):

            analyze_commit(commit_dir)