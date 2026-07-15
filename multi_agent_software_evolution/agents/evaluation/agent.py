import json
from pathlib import Path
import pandas as pd

DATASET_ROOT = Path("dataset/requests_dataset/commits")


def safe_load(path: Path):
    if not path.exists():
        return {}

    try:
        return json.loads(
            path.read_text(
                encoding="utf-8",
                errors="ignore"
            )
        )

    except json.JSONDecodeError:
        return {}


def architecture_score(arch):

    v = arch.get(
        "violation_count",
        0
    )

    if v == 0:
        return 0

    if v <= 5:
        return 2

    return 4


def regression_score(reg):

    level = reg.get(
        "risk_level",
        "unknown"
    )

    if level == "low":
        return 0

    if level == "medium":
        return 2

    if level == "high":
        return 4

    return 1


def dependency_score(
    commit_name,
    evolution
):

    entry = next(

        (
            e for e in evolution

            if e.get("commit")
            == commit_name
        ),

        None
    )

    if not entry:
        return 0

    churn = sum(

        len(v)

        for v in entry.get(
            "added_dependencies",
            {}
        ).values()
    )

    churn += sum(

        len(v)

        for v in entry.get(
            "removed_dependencies",
            {}
        ).values()
    )

    if churn <= 5:
        return 0

    if churn <= 15:
        return 2

    return 4


if __name__ == "__main__":

    evolution = safe_load(

        DATASET_ROOT /
        "dependency_evolution.json"

    )

    results = []

    commit_dirs = sorted(

        [
            d for d in
            DATASET_ROOT.iterdir()

            if d.is_dir()
            and d.name.startswith(
                "commit_"
            )
        ]

    )

    print(
        f"Processing {len(commit_dirs)} commits..."
    )

    for commit_dir in commit_dirs:

        arch = safe_load(

            commit_dir /
            "architecture_report.json"

        )

        reg = safe_load(

            commit_dir /
            "regression_report.json"

        )

        arch_score = architecture_score(
            arch
        )

        reg_score = regression_score(
            reg
        )

        dep_score = dependency_score(

            commit_dir.name,

            evolution

        )

        score = min(

            arch_score
            +
            reg_score
            +
            dep_score,

            10

        )

        results.append({

            "commit":
            commit_dir.name,

            "architecture_score":
            arch_score,

            "dependency_score":
            dep_score,

            "regression_score":
            reg_score,

            "decay_score":
            score

        })

    # JSON output

    json_path = (

        DATASET_ROOT /

        "decay_scores.json"

    )

    json_path.write_text(

        json.dumps(
            results,
            indent=2
        ),

        encoding="utf-8"

    )

    # DataFrame

    df = pd.DataFrame(
        results
    )

    # CSV output

    csv_path = (

        DATASET_ROOT /

        "decay_scores.csv"

    )

    df.to_csv(

        csv_path,

        index=False

    )

    # Excel output

    excel_path = (

        DATASET_ROOT /

        "decay_scores.xlsx"

    )

    df.to_excel(

        excel_path,

        index=False

    )

    print(
        "\nSoftware decay scoring complete."
    )

    print(
        f"JSON saved: {json_path}"
    )

    print(
        f"CSV saved: {csv_path}"
    )

    print(
        f"Excel saved: {excel_path}"
    )