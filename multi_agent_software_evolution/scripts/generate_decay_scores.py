import json
from pathlib import Path

DATASET_ROOT = Path(
    "dataset/requests_dataset/commits"
)

OUTPUT_FILE = Path(
    "dataset/requests_dataset/decay_scores.json"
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


severity_map = {
    "low": 1,
    "medium": 2,
    "high": 3
}


all_scores = []

for commit_dir in sorted(DATASET_ROOT.iterdir()):

    if not (
        commit_dir.is_dir()
        and commit_dir.name.startswith("commit_")
    ):
        continue

    orchestrator_report = load_json(
        commit_dir / "orchestrator_report.json"
    )

    raw_metrics = orchestrator_report.get(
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

    refactor_count = raw_metrics.get(
        "refactor_suggestions",
        0
    )

    decay_score = (
        severity_map.get(architecture, 1)
        +
        severity_map.get(dependency, 1)
        +
        severity_map.get(regression, 1)
        +
        refactor_count
    )

    # -----------------------------
    # Determine project health
    # -----------------------------

    if decay_score <= 5:
        health = "healthy"

    elif decay_score <= 8:
        health = "moderate_decay"

    else:
        health = "high_decay"

    entry = {

        "commit": commit_dir.name,

        "decay_score": decay_score,

        "health_status": health,

        "human_summary": (

            f"This commit has a decay score of "
            f"{decay_score}. "

            f"The software health is classified "
            f"as {health}."
        )
    }

    all_scores.append(entry)

# ---------------------------------
# Save final dataset
# ---------------------------------

OUTPUT_FILE.write_text(
    json.dumps(all_scores, indent=2),
    encoding="utf-8"
)

print(
    f"Generated decay scores for "
    f"{len(all_scores)} commits."
)