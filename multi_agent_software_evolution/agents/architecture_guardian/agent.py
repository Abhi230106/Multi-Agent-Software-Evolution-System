import json
from pathlib import Path
import ast

DATASET_ROOT = Path("dataset/requests_dataset/commits")


def extract_imports(py_file: Path):
    """
    Extract imports from Python files
    """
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

    violations = []

    for py_file in snapshot_dir.rglob("*.py"):

        file_path_str = str(py_file)

        imports = extract_imports(py_file)

        # Detect test modules importing core module
        if "tests" in file_path_str.lower():

            for imp in imports:

                if imp == "requests":

                    violations.append({
                        "file": file_path_str,
                        "type": "test_core_coupling",
                        "severity": "low",
                        "description":
                            "Test file directly imports core module."
                    })

    violation_count = len(violations)

    # Determine severity
    if violation_count == 0:
        severity = "low"

    elif violation_count <= 5:
        severity = "medium"

    else:
        severity = "high"

    report = {

        "raw_metrics": {
            "violation_count": violation_count,
            "violations": violations
        },

        "interpretation": {
            "severity": severity,
            "meaning": (
                "Some architectural coupling detected "
                "between test modules and core logic."
                if violation_count > 0
                else "No significant architectural issues detected."
            )
        },

        "summary_for_humans": (
            f"This commit shows {severity} architectural pressure. "
            f"{violation_count} potential structural issue(s) "
            "were identified. These mainly involve how test "
            "modules interact with core components."
        )
    }

    output_path = commit_dir / "architecture_report.json"

    output_path.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print(
        f"Architecture analysis completed for "
        f"{commit_dir.name}"
    )


if __name__ == "__main__":

    for commit_dir in DATASET_ROOT.iterdir():

        if (
            commit_dir.is_dir()
            and commit_dir.name.startswith("commit_")
        ):

            analyze_commit(commit_dir)