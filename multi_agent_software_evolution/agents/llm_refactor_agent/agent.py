import json
import urllib.request
import urllib.error
import time
from pathlib import Path

DATASET_ROOT = Path(
    "dataset/requests_dataset/commits"
)

AST_OUTPUT_ROOT = Path(
    "dataset/requests_dataset/refactored_output"
)

LLM_OUTPUT_ROOT = Path(
    "dataset/requests_dataset/llm_refactored_output"
)

OLLAMA_URL = "http://localhost:11434/api/generate"

MODEL_NAME = "qwen2.5-coder:7b"

MAX_LINES = 1000

MAX_FILES_PER_COMMIT = 2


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


def clean_llm_output(text: str):

    text = text.replace(
        "```python",
        ""
    )

    text = text.replace(
        "```",
        ""
    )

    return text.strip()


def ask_llm(code: str):

    prompt = f"""
You are an autonomous software modernization agent.

Your task:
- improve readability
- modernize Python style
- improve maintainability
- preserve functionality
- avoid breaking functionality
- reduce unnecessary complexity
- keep imports clean

IMPORTANT:
- Return ONLY valid Python code
- No explanations
- No markdown
- Keep changes minimal if already clean

CODE:
{code}
"""

    payload = {

        "model":
        MODEL_NAME,

        "prompt":
        prompt,

        "stream":
        False
    }

    data = json.dumps(payload).encode("utf-8")

    request = urllib.request.Request(

        OLLAMA_URL,

        data=data,

        headers={
            "Content-Type": "application/json"
        },

        method="POST"

    )

    with urllib.request.urlopen(

        request,

        timeout=180

    ) as response:

        result = json.loads(

            response.read().decode("utf-8")

        )

    output = result.get(
        "response",
        ""
    )

    return clean_llm_output(
        output
    )


def process_commit(commit_dir: Path):

    start_time = time.time()

    refactor_plan = load_json(

        commit_dir /
        "refactor_plan.json"

    )

    strategy = (

        refactor_plan.get(

            "refactor_strategy",

            {}

        ).get(

            "strategy",

            "ast_only"

        )

    )

    print(

        f"Using strategy: {strategy} "

        f"for {commit_dir.name}"

    )
    ast_commit_dir = (

        AST_OUTPUT_ROOT /
        commit_dir.name

    )

    if not ast_commit_dir.exists():

        print(
            f"{ast_commit_dir} not found"
        )

        return

    output_commit_dir = (

        LLM_OUTPUT_ROOT /
        commit_dir.name

    )

    output_commit_dir.mkdir(

        parents=True,

        exist_ok=True

    )

    reports = []

    metadata = load_json(

        commit_dir /
        "dataset_metadata.json"

    )

    selected_core_files = set(

        metadata.get(
            "selected_core_files",
            []
        )

    )

    def source_path_for_after_file(py_file: Path):

        rel = py_file.relative_to(
            ast_commit_dir
        )

        rel_text = str(rel).replace(
            "\\",
            "/"
        )

        if rel_text.endswith("_after.py"):
            rel_text = rel_text[:-9] + ".py"

        return rel, rel_text


    def priority(py_file: Path):

        rel, rel_text = source_path_for_after_file(
            py_file
        )

        name = rel.name

        if rel_text in selected_core_files:
            group = 0

        elif rel_text.startswith("src/requests/") and not name.startswith("__"):
            group = 1

        elif rel_text.startswith("src/requests/"):
            group = 2

        elif rel_text.startswith("tests/"):
            group = 3

        elif rel.name == "setup_after.py":
            group = 5

        else:
            group = 4

        return (
            group,
            len(rel.parts),
            rel_text
        )

    py_files = sorted(

        ast_commit_dir.rglob(
            "*_after.py"
        ),

        key=priority

    )[:MAX_FILES_PER_COMMIT]

    if not py_files:

        print(
            f"No files found in {commit_dir.name}"
        )

        return

    for py_file in py_files:

        print(
            f"\nProcessing {py_file.name}"
        )

        original_code = py_file.read_text(

            encoding="utf-8",

            errors="ignore"

        )

        line_count = len(

            original_code.splitlines()

        )

        if line_count > MAX_LINES:

            print(
                f"Skipping large file {py_file.name}"
            )

            continue

        try:

            llm_code = ask_llm(
                original_code
            )

        except Exception as e:

            print(
                f"LLM failed: {e}"
            )

            continue

        output_file = (

            output_commit_dir /

            py_file.name.replace(
                "_after.py",
                "_llm.py"
            )

        )

        output_file.write_text(

            llm_code,

            encoding="utf-8"

        )

        reports.append({

            "source_file":
            str(py_file),

            "llm_output":
            str(output_file),

            "strategy":
            strategy,

            "line_count":
            line_count

        })

        print(
            f"Completed {py_file.name}"
        )

    runtime = round(

        time.time()
        -
        start_time,

        2

    )

    report = {

        "strategy_used":
        strategy,

        "files_processed":
        len(reports),

        "runtime_seconds":
        runtime,

        "results":
        reports,

        "summary_for_humans":

        (

        f"Processed "

        f"{len(reports)} file(s) "

        f"in {runtime} sec "

        f"using {strategy} strategy."

        )
    }

    report_path = (

        output_commit_dir /

        "llm_refactor_report.json"

    )

    report_path.write_text(

        json.dumps(

            report,

            indent=2

        ),

        encoding="utf-8"

    )

    print(

        f"\nCompleted "

        f"{commit_dir.name}"

        f" in "

        f"{runtime} sec"

    )


if __name__ == "__main__":

    LLM_OUTPUT_ROOT.mkdir(

        parents=True,

        exist_ok=True

    )

    print(
        "\nRunning all dataset commits...\n"
    )

    for commit_dir in sorted(DATASET_ROOT.iterdir()):

        if (
            commit_dir.is_dir()
            and commit_dir.name.startswith("commit_")
        ):

            process_commit(
                commit_dir
            )






