import json
from pathlib import Path

AST_OUTPUT_ROOT = Path(
    "dataset/requests_dataset/refactored_output"
)

LLM_OUTPUT_ROOT = Path(
    "dataset/requests_dataset/llm_refactored_output"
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


def count_lines(path: Path):

    try:

        return len(
            path.read_text(
                encoding="utf-8",
                errors="ignore"
            ).splitlines()
        )

    except Exception:

        return 0


def process_commit(commit_dir: Path):

    llm_report = load_json(
        commit_dir /
        "llm_refactor_report.json"
    )

    source_by_output = {}

    for entry in llm_report.get(
        "results",
        []
    ):

        llm_output = Path(
            entry.get(
                "llm_output",
                ""
            )
        ).name

        source_file = entry.get(
            "source_file"
        )

        if llm_output and source_file:
            source_by_output[llm_output] = Path(source_file)

    validation_report = load_json(
        commit_dir /
        "validation_report.json"
    )

    results = validation_report.get(
        "results",
        []
    )

    scored_results = []

    total_before_lines = 0
    total_after_lines = 0

    improved_count = 0
    unchanged_count = 0
    review_count = 0
    failed_count = 0

    for result in results:

        llm_file = Path(
            result["file"]
        )

        before_name = llm_file.name.replace(
            "_llm.py",
            "_after.py"
        )

        ast_commit_dir = (
            AST_OUTPUT_ROOT /
            commit_dir.name
        )

        before_file = source_by_output.get(
            llm_file.name,
            ast_commit_dir / before_name
        )

        before_lines = count_lines(
            before_file
        )

        after_lines = count_lines(
            llm_file
        )

        total_before_lines += before_lines
        total_after_lines += after_lines

        if before_lines == 0:

            reduction_percent = 0

        else:

            reduction_percent = round(

                (
                    before_lines
                    - after_lines
                )

                /

                before_lines

                * 100,

                2
            )

        # -----------------------------------
        # NEW QUALITY LOGIC
        # -----------------------------------

        if (

            result["status"] == "safe"

            and

            reduction_percent >= 5

        ):

            quality = "improved"

            improved_count += 1


        elif result["status"] == "safe":

            quality = "unchanged"

            unchanged_count += 1


        elif result["status"] == "risky":

            quality = "needs_review"

            review_count += 1


        else:

            quality = "failed"

            failed_count += 1

        scored_results.append({

            "file":
                llm_file.name,

            "before_lines":
                before_lines,

            "after_lines":
                after_lines,

            "line_reduction_percent":
                reduction_percent,

            "validation_status":
                result["status"],

            "quality_assessment":
                quality
        })

    if total_before_lines == 0:

        total_reduction = 0

    else:

        total_reduction = round(

            (
                total_before_lines
                -
                total_after_lines
            )

            /

            total_before_lines

            *100,

            2
        )

    improvement_report = {

        "commit":
            commit_dir.name,

        "files_evaluated":
            len(scored_results),

        "improved":
            improved_count,

        "unchanged":
            unchanged_count,

        "needs_review":
            review_count,

        "failed":
            failed_count,

        "safe_files":
            validation_report.get(
                "safe_files",
                0
            ),

        "risky_files":
            validation_report.get(
                "risky_files",
                0
            ),

        "failed_files":
            validation_report.get(
                "failed_files",
                0
            ),

        "total_before_lines":
            total_before_lines,

        "total_after_lines":
            total_after_lines,

        "overall_line_reduction_percent":
            total_reduction,

        "results":
            scored_results,

        "summary_for_humans":

        (

        f"Evaluated "

        f"{len(scored_results)} file(s). "

        f"{improved_count} improved, "

        f"{unchanged_count} unchanged, "

        f"{review_count} need review, "

        f"{failed_count} failed."

        )

    }

    output_path = (

        commit_dir /

        "improvement_report.json"

    )

    output_path.write_text(

        json.dumps(

            improvement_report,

            indent=2

        ),

        encoding="utf-8"

    )

    print(

        f"Improvement scoring completed "

        f"for {commit_dir.name}"

    )


if __name__ == "__main__":

    for commit_dir in LLM_OUTPUT_ROOT.iterdir():

        if commit_dir.is_dir():

            process_commit(commit_dir)
