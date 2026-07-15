import json
from pathlib import Path
import ast

DATASET_ROOT = Path("dataset/requests_dataset/commits")


def extract_imports(py_file: Path):

    imports = set()

    try:
        content = py_file.read_text(
            encoding="utf-8",
            errors="ignore"
        )

        tree = ast.parse(content)

        for node in ast.walk(tree):

            if isinstance(node, ast.Import):

                for n in node.names:
                    imports.add(n.name.split(".")[0])

            elif isinstance(node, ast.ImportFrom):

                if node.module:
                    imports.add(node.module.split(".")[0])

    except Exception:
        pass

    return imports


def analyze_commit(commit_dir: Path):

    snapshot_dir = commit_dir / "snapshot"

    if not snapshot_dir.exists():
        return

    all_imports = set()

    for py_file in snapshot_dir.rglob("*.py"):

        imports = extract_imports(py_file)

        all_imports.update(imports)

    dependency_count = len(all_imports)

    # Dependency pressure heuristic
    if dependency_count <= 10:
        pressure = "low"

    elif dependency_count <= 25:
        pressure = "medium"

    else:
        pressure = "high"

    report = {

        "raw_metrics": {
            "unique_dependencies": sorted(
                list(all_imports)
            ),
            "dependency_count": dependency_count
        },

        "interpretation": {
            "severity": pressure,
            "meaning": (
                f"The project currently depends on "
                f"{dependency_count} unique modules."
            )
        },

        "summary_for_humans": (
            f"This commit snapshot uses "
            f"{dependency_count} unique dependencies. "
            f"The overall dependency pressure is "
            f"considered {pressure}."
        )
    }

    output_path = (
        commit_dir / "dependency_report.json"
    )

    output_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print(
        f"Dependency analysis completed for "
        f"{commit_dir.name}"
    )


if __name__ == "__main__":

    for commit_dir in DATASET_ROOT.iterdir():

        if (
            commit_dir.is_dir()
            and commit_dir.name.startswith("commit_")
        ):

            analyze_commit(commit_dir)