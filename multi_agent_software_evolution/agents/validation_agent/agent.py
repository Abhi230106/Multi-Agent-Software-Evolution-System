import ast
import json
from pathlib import Path

LLM_OUTPUT_ROOT = Path(
    "dataset/requests_dataset/llm_refactored_output"
)


def validate_python(code: str):

    try:

        ast.parse(code)

        return {
            "valid": True,
            "error": None
        }

    except Exception as e:

        return {
            "valid": False,
            "error": str(e)
        }


def analyze_file(py_file: Path):

    code = py_file.read_text(
        encoding="utf-8",
        errors="ignore"
    )

    result = validate_python(code)

    issues = []

    # -----------------------------------
    # Empty file detection
    # -----------------------------------

    if len(code.strip()) == 0:

        issues.append(
            "Empty output file"
        )

    # -----------------------------------
    # Markdown hallucination detection
    # -----------------------------------

    if "```" in code:

        issues.append(
            "Markdown detected in output"
        )

    # -----------------------------------
    # Suspicious LLM phrases
    # -----------------------------------

    suspicious_phrases = [

        "Here is the improved code",
        "Explanation:",
        "This code"
    ]

    for phrase in suspicious_phrases:

        if phrase in code:

            issues.append(
                f"Suspicious phrase detected: {phrase}"
            )

    # -----------------------------------
    # Determine status
    # -----------------------------------

    if not result["valid"]:

        status = "failed"

    elif issues:

        status = "risky"

    else:

        status = "safe"

    return {

        "file":
            str(py_file),

        "status":
            status,

        "syntax_valid":
            result["valid"],

        "syntax_error":
            result["error"],

        "issues":
            issues
    }


def process_commit(commit_dir: Path):

    reports = []

    py_files = list(
        commit_dir.rglob("*_llm.py")
    )

    for py_file in py_files:

        print(
            f"Validating {py_file.name}"
        )

        report = analyze_file(py_file)

        reports.append(report)

    safe_count = sum(
        1 for r in reports
        if r["status"] == "safe"
    )

    risky_count = sum(
        1 for r in reports
        if r["status"] == "risky"
    )

    failed_count = sum(
        1 for r in reports
        if r["status"] == "failed"
    )

    validation_report = {

        "commit":
            commit_dir.name,

        "files_checked":
            len(reports),

        "safe_files":
            safe_count,

        "risky_files":
            risky_count,

        "failed_files":
            failed_count,

        "results":
            reports,

        "summary_for_humans": (

            f"Validation completed for "
            f"{commit_dir.name}. "

            f"{safe_count} safe file(s), "

            f"{risky_count} risky file(s), "

            f"{failed_count} failed file(s)."
        )
    }

    output_path = (
        commit_dir /
        "validation_report.json"
    )

    output_path.write_text(
        json.dumps(
            validation_report,
            indent=2
        ),
        encoding="utf-8"
    )

    print(
        f"Validation completed for "
        f"{commit_dir.name}"
    )


if __name__ == "__main__":

    for commit_dir in LLM_OUTPUT_ROOT.iterdir():

        if commit_dir.is_dir():

            process_commit(commit_dir)