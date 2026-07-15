import json
from pathlib import Path

DATASET_ROOT = Path(
    "dataset/requests_dataset/commits"
)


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


def determine_strategy(
    architecture,
    dependency,
    regression,
    suggestion_count
):

    score = 0

    severity_map = {
        "low": 1,
        "medium": 2,
        "high": 3
    }

    score += severity_map.get(
        architecture,
        1
    )

    score += severity_map.get(
        dependency,
        1
    )

    score += severity_map.get(
        regression,
        1
    )

    score += suggestion_count

    # --------------------------------
    # NEW THRESHOLDS
    # --------------------------------

    if score <= 2:

        return {
            "strategy": "ast_only",
            "reason":
                "Low complexity and low risk. Safe deterministic transformations recommended."
        }

    elif score <= 6:

        return {
            "strategy": "hybrid",
            "reason":
                "Moderate decay detected. Combine AST safety with LLM modernization."
        }

    else:

        return {
            "strategy": "llm_heavy",
            "reason":
                "High complexity detected. Semantic refactoring and architectural modernization required."
        }


def analyze_commit(commit_dir: Path):

    orchestrator = load_json(
        commit_dir / "orchestrator_report.json"
    )

    refactor_report = load_json(
        commit_dir / "refactor_suggestions.json"
    )

    raw_metrics = orchestrator.get(
        "raw_metrics",
        {}
    )

    architecture = raw_metrics.get(
        "architecture_severity",
        "low"
    )

    dependency = raw_metrics.get(
        "dependency_severity",
        "low"
    )

    regression = raw_metrics.get(
        "regression_severity",
        "low"
    )

    suggestion_count = raw_metrics.get(
        "refactor_suggestions",
        0
    )

    strategy_data = determine_strategy(
        architecture,
        dependency,
        regression,
        suggestion_count
    )

    suggestions = (
        refactor_report.get(
            "raw_metrics",
            {}
        ).get(
            "suggestions",
            []
        )
    )

    plan = {

        "raw_metrics": {

            "architecture_severity":
                architecture,

            "dependency_severity":
                dependency,

            "regression_severity":
                regression,

            "suggestion_count":
                suggestion_count
        },

        "refactor_strategy": {

            "strategy":
                strategy_data["strategy"],

            "reason":
                strategy_data["reason"]
        },

        "planned_actions": suggestions,

        "summary_for_humans": (

            f"This commit was assigned the "
            f"{strategy_data['strategy']} "
            f"refactor strategy. "

            f"The decision was based on "
            f"architecture pressure, dependency growth, "
            f"regression risk, and "
            f"{suggestion_count} refactor signal(s)."
        )
    }

    output_path = (
        commit_dir / "refactor_plan.json"
    )

    output_path.write_text(
        json.dumps(plan, indent=2),
        encoding="utf-8"
    )

    print(
        f"Refactor plan generated for "
        f"{commit_dir.name}"
    )


if __name__ == "__main__":

    for commit_dir in DATASET_ROOT.iterdir():

        if (
            commit_dir.is_dir()
            and commit_dir.name.startswith("commit_")
        ):

            analyze_commit(commit_dir)