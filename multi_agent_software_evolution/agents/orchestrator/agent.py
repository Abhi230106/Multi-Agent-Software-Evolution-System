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

    # -----------------------------
    # Load all agent outputs
    # -----------------------------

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

    refactor_report = load_json(
        commit_dir / "refactor_suggestions.json"
    )

    # -----------------------------
    # Extract signals
    # -----------------------------

    architecture_severity = (
        architecture_report
        .get("interpretation", {})
        .get("severity", "low")
    )

    dependency_severity = (
        dependency_report
        .get("interpretation", {})
        .get("severity", "low")
    )

    regression_severity = (
        regression_report
        .get("interpretation", {})
        .get("severity", "low")
    )

    refactor_count = (
        refactor_report
        .get("raw_metrics", {})
        .get("suggestion_count", 0)
    )

    # -----------------------------
    # Compute overall system risk
    # -----------------------------

    severity_map = {
        "low": 1,
        "medium": 2,
        "high": 3
    }

    total_score = (
        severity_map.get(
            architecture_severity,
            1
        )
        +
        severity_map.get(
            dependency_severity,
            1
        )
        +
        severity_map.get(
            regression_severity,
            1
        )
    )

    if total_score <= 4:
        overall_risk = "low"

    elif total_score <= 7:
        overall_risk = "medium"

    else:
        overall_risk = "high"

    # -----------------------------
    # Build unified report
    # -----------------------------

    report = {

        "raw_metrics": {

            "architecture_severity":
                architecture_severity,

            "dependency_severity":
                dependency_severity,

            "regression_severity":
                regression_severity,

            "refactor_suggestions":
                refactor_count,

            "combined_risk_score":
                total_score
        },

        "interpretation": {

            "severity": overall_risk,

            "meaning":
                "Unified software evolution analysis completed using all agents."
        },

        "summary_for_humans": (

            f"This commit exhibits an overall "
            f"{overall_risk} software evolution risk. "

            f"Architecture pressure is "
            f"{architecture_severity}, "

            f"dependency pressure is "
            f"{dependency_severity}, "

            f"and regression risk is "
            f"{regression_severity}. "

            f"The system generated "
            f"{refactor_count} refactoring recommendation(s)."
        )
    }

    output_path = (
        commit_dir / "orchestrator_report.json"
    )

    output_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print(
        f"Orchestrator completed for "
        f"{commit_dir.name}"
    )


if __name__ == "__main__":

    for commit_dir in DATASET_ROOT.iterdir():

        if (
            commit_dir.is_dir()
            and commit_dir.name.startswith("commit_")
        ):

            analyze_commit(commit_dir)