import json
from pathlib import Path
import pandas as pd

LLM_OUTPUT_ROOT = Path(
    "dataset/requests_dataset/llm_refactored_output"
)

REPORTS_DIR = Path("reports")
REPORTS_DIR.mkdir(exist_ok=True)


def load_json(path):

    if not path.exists():
        return {}

    try:
        return json.loads(
            path.read_text(
                encoding="utf-8",
                errors="ignore"
            )
        )

    except:
        return {}


def generate_summary(
    validation,
    improvement,
    files_processed
):

    safe = validation.get(
        "safe_files",
        0
    )

    risky = validation.get(
        "risky_files",
        0
    )

    improved = 0

    for result in improvement.get(
        "results",
        []
    ):

        if result.get(
            "quality_assessment"
        ) == "improved":

            improved += 1

    messages = []

    if improved > 0:
        messages.append(
            "Improved readability"
        )

    if safe > 0:
        messages.append(
            "Preserved functionality"
        )

    if risky > 0:
        messages.append(
            "Requires review"
        )

    if files_processed == 0:
        messages.append(
            "LLM timeout/skipped"
        )

    if not messages:
        messages.append(
            "Minor refactoring"
        )

    return ", ".join(messages)


all_files = 0
safe = 0
risky = 0
failed = 0
improved = 0

commit_count = 0
runtime_sum = 0

rows = []

for commit_dir in sorted(
    LLM_OUTPUT_ROOT.iterdir()
):

    if not commit_dir.is_dir():
        continue

    commit_count += 1

    validation = load_json(
        commit_dir /
        "validation_report.json"
    )

    improvement = load_json(
        commit_dir /
        "improvement_report.json"
    )

    llm_report = load_json(
        commit_dir /
        "llm_refactor_report.json"
    )

    runtime = llm_report.get(
        "runtime_seconds",
        0
    )

    runtime_sum += runtime

    files_processed = len(
        list(
            commit_dir.glob(
                "*_llm.py"
            )
        )
    )

    all_files += files_processed

    safe_files = validation.get(
        "safe_files",
        0
    )

    risky_files = validation.get(
        "risky_files",
        0
    )

    failed_files = validation.get(
        "failed_files",
        0
    )

    safe += safe_files
    risky += risky_files
    failed += failed_files

    improved_count = 0

    for result in improvement.get(
        "results",
        []
    ):

        if result.get(
            "quality_assessment"
        ) == "improved":

            improved += 1
            improved_count += 1

    if failed_files > 0:

        validation_status = "Failed"

    elif risky_files > 0:

        validation_status = "Risky"

    else:

        validation_status = "Safe"

    llm_status = (

        "Success"

        if files_processed > 0

        else

        "Timeout/Skipped"

    )

    if files_processed > 0:

        method_used = "AST + LLM"

    else:

        method_used = "AST Only"

    rows.append({

        "Commit ID":
        commit_dir.name,

        "Method Used":
        method_used,

        "Files Processed":
        files_processed,

        "Runtime (sec)":
        runtime,

        "Validation":
        validation_status,

        "LLM Status":
        llm_status,

        "Safe Files":
        safe_files,

        "Risky Files":
        risky_files,

        "Failed Files":
        failed_files,

        "Improved Files":
        improved_count,

        "Improvement Summary":
        generate_summary(
            validation,
            improvement,
            files_processed
        )

    })


validation_rate = round(

    safe /

    max(all_files, 1)

    * 100,

    2

)

failure_rate = round(

    failed /

    max(all_files, 1)

    * 100,

    2

)

syntax_rate = round(

    (safe + risky)

    /

    max(all_files, 1)

    * 100,

    2

)

improvement_rate = round(

    improved /

    max(all_files, 1)

    * 100,

    2

)

average_runtime = round(

    runtime_sum /

    max(commit_count, 1),

    2

)

report = {

    "commits_analyzed":
    commit_count,

    "files_processed":
    all_files,

    "safe_rewrites":
    safe,

    "risky_rewrites":
    risky,

    "failed_rewrites":
    failed,

    "validation_success_rate":
    f"{validation_rate}%",

    "failure_rate":
    f"{failure_rate}%",

    "syntax_preservation_rate":
    f"{syntax_rate}%",

    "improvement_rate":
    f"{improvement_rate}%",

    "average_runtime_per_commit":
    f"{average_runtime} sec"

}

json_path = (

    REPORTS_DIR /

    "evaluation_metrics.json"

)

json_path.write_text(

    json.dumps(
        report,
        indent=2
    ),

    encoding="utf-8"

)

df = pd.DataFrame(rows)

csv_path = (

    REPORTS_DIR /

    "commit_metrics_table.csv"

)

xlsx_path = (

    REPORTS_DIR /

    "commit_metrics_table.xlsx"

)

df.to_csv(

    csv_path,

    index=False

)

df.to_excel(

    xlsx_path,

    index=False

)

print("\nEvaluation complete.")
print(f"CSV saved: {csv_path}")
print(f"Excel saved: {xlsx_path}")