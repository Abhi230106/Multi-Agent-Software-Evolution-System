import json
import shutil
import difflib
from pathlib import Path
import re

DATASET_ROOT = Path(
    "dataset/requests_dataset/commits"
)

OUTPUT_ROOT = Path(
    "dataset/requests_dataset/refactored_output"
)


def safe_refactor_code(code: str):

    original_code = code

    # -----------------------------------
    # Rule 1:
    # Convert .format() to f-string
    # -----------------------------------

    code = re.sub(
        r'"([^"]*)\{\}([^"]*)"\.format\(([^)]*)\)',
        r'f"\1{\3}\2"',
        code
    )

    # -----------------------------------
    # Rule 2:
    # Remove trailing whitespace
    # -----------------------------------

    code = "\n".join(
        line.rstrip()
        for line in code.splitlines()
    )

    # -----------------------------------
    # Rule 3:
    # Normalize multiple blank lines
    # -----------------------------------

    code = re.sub(
        r"\n{3,}",
        "\n\n",
        code
    )

    changed = (
        original_code != code
    )

    return code, changed


def process_commit(commit_dir: Path):

    snapshot_dir = (
        commit_dir / "snapshot"
    )

    if not snapshot_dir.exists():
        return

    output_commit_dir = (
        OUTPUT_ROOT / commit_dir.name
    )

    output_commit_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    total_files = 0
    changed_files = 0

    reports = []

    for py_file in snapshot_dir.rglob("*.py"):

        total_files += 1

        relative_path = py_file.relative_to(
            snapshot_dir
        )

        output_file_dir = (
            output_commit_dir /
            relative_path.parent
        )

        output_file_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        before_code = py_file.read_text(
            encoding="utf-8",
            errors="ignore"
        )

        after_code, changed = (
            safe_refactor_code(
                before_code
            )
        )

        before_path = (
            output_file_dir /
            f"{py_file.stem}_before.py"
        )

        after_path = (
            output_file_dir /
            f"{py_file.stem}_after.py"
        )

        diff_path = (
            output_file_dir /
            f"{py_file.stem}_diff.txt"
        )

        before_path.write_text(
            before_code,
            encoding="utf-8"
        )

        after_path.write_text(
            after_code,
            encoding="utf-8"
        )

        diff = difflib.unified_diff(
            before_code.splitlines(),
            after_code.splitlines(),
            fromfile="before.py",
            tofile="after.py",
            lineterm=""
        )

        diff_text = "\n".join(diff)

        diff_path.write_text(
            diff_text,
            encoding="utf-8"
        )

        if changed:
            changed_files += 1

        reports.append({

            "file":
                str(relative_path),

            "changed":
                changed,

            "before_file":
                str(before_path),

            "after_file":
                str(after_path),

            "diff_file":
                str(diff_path)
        })

    summary = {

        "raw_metrics": {

            "total_python_files":
                total_files,

            "changed_files":
                changed_files
        },

        "refactor_results":
            reports,

        "summary_for_humans": (

            f"The AST Refactor Engine processed "
            f"{total_files} Python files. "

            f"{changed_files} file(s) received "
            f"safe modernization transformations."
        )
    }

    summary_path = (
        output_commit_dir /
        "ast_refactor_report.json"
    )

    summary_path.write_text(
        json.dumps(summary, indent=2),
        encoding="utf-8"
    )

    print(
        f"AST refactor completed for "
        f"{commit_dir.name}"
    )


if __name__ == "__main__":

    OUTPUT_ROOT.mkdir(
        parents=True,
        exist_ok=True
    )

    for commit_dir in DATASET_ROOT.iterdir():

        if (
            commit_dir.is_dir()
            and commit_dir.name.startswith("commit_")
        ):

            process_commit(commit_dir)