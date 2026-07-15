import json
import ast
import subprocess
from pathlib import Path

# ---------------- CONFIG ----------------

REPO_PATH = Path("dataset/requests")

OUT_ROOT = Path(
    "dataset/requests_dataset/commits"
)

NUM_COMMITS = 55

CORE_PREFIX = "src/requests/"

MAX_CORE_FILE_LINES = 2000

EXCLUDED_CORE_FILES = {

    "src/requests/__init__.py",

    "src/requests/__version__.py",

    "setup.py",

    "conf.py",

    "conftest.py"

}

LOGIC_KEYWORDS = [

    "def ",
    "class ",
    "return "

]

# ----------------------------------------

OUT_ROOT.mkdir(
    parents=True,
    exist_ok=True
)


def run_git(args):

    return subprocess.run(

        ["git", "-C", str(REPO_PATH), *args],

        capture_output=True,

        text=True,

        errors="ignore",

        check=False

    )


def changed_files(commit_hash):

    result = run_git(

        ["show", "--name-only", "--format=", commit_hash]

    )

    return [

        line.strip().replace("\\", "/")

        for line in result.stdout.splitlines()

        if line.strip()

    ]


def file_line_count_at_commit(

    commit_hash,

    path

):

    result = run_git(

        ["show", f"{commit_hash}:{path}"]

    )

    if result.returncode != 0:

        return None

    return len(

        result.stdout.splitlines()

    )


def contains_logic(commit_hash, path):

    result = run_git(
        ["show", f"{commit_hash}:{path}"]
    )

    if result.returncode != 0:
        return False

    code = result.stdout

    try:
        tree = ast.parse(code)

        function_count = sum(
            isinstance(node, ast.FunctionDef)
            for node in ast.walk(tree)
        )

        class_count = sum(
            isinstance(node, ast.ClassDef)
            for node in ast.walk(tree)
        )

        return (
            function_count >= 1
            or
            class_count >= 1
        )

    except SyntaxError:
        return False


def core_candidate_files(

    commit_hash

):

    candidates = []

    for path in changed_files(

        commit_hash

    ):

        if not (

            path.startswith(

                CORE_PREFIX

            )

            and

            path.endswith(".py")

        ):

            continue

        if path in EXCLUDED_CORE_FILES:

            continue
        if "test" in path.lower():
            continue

        line_count = file_line_count_at_commit(

            commit_hash,

            path

        )

        if (

            line_count is None

            or

            line_count > MAX_CORE_FILE_LINES

        ):

            continue

        if not contains_logic(

            commit_hash,

            path

        ):

            continue

        candidates.append(path)

    return candidates[:3]


def get_recent_commits():

    result = run_git(

        ["rev-list", "HEAD"]    

    )

    selected = []

    for commit_hash in result.stdout.splitlines():

        commit_hash = commit_hash.strip()

        if not commit_hash:

            continue

        candidates = core_candidate_files(

            commit_hash

        )

        if candidates:

            selected.append(

                (

                    commit_hash,

                    candidates

                )

            )

        if len(selected) >= NUM_COMMITS:

            break

    return list(

        reversed(

            selected

        )

    )


def build_snapshot(

    commit_hash,

    selected_core_files

):

    commit_dir = (

        OUT_ROOT /

        f"commit_{commit_hash}"

    )

    snapshot_dir = (

        commit_dir /

        "snapshot"

    )

    if snapshot_dir.exists():

        print(

            f"Skipping {commit_hash}"

        )

        return

    commit_dir.mkdir(

        exist_ok=True

    )

    snapshot_dir.mkdir(

        exist_ok=True

    )

    metadata = {

        "source_repo":

        "psf/requests",

        "commit":

        commit_hash,

        "selected_core_files":

        selected_core_files

    }

    (

        commit_dir /

        "dataset_metadata.json"

    ).write_text(

        json.dumps(

            metadata,

            indent=2

        ),

        encoding="utf-8"

    )

    tar_path = (

        snapshot_dir /

        "snapshot.tar"

    )

    with open(

        tar_path,

        "wb"

    ) as f:

        subprocess.run(

            [

                "git",

                "-C",

                str(REPO_PATH),

                "archive",

                commit_hash

            ],

            stdout=f,

            check=False

        )

    subprocess.run(

        [

            "tar",

            "-xf",

            "snapshot.tar"

        ],

        cwd=snapshot_dir,

        check=False

    )

    tar_path.unlink(

        missing_ok=True

    )

    print(

        f"Snapshot created for "

        f"{commit_hash}"

    )


if __name__ == "__main__":

    commits = get_recent_commits()

    print(

        f"Building dataset for "

        f"{len(commits)} "

        f"logic-rich commits"

    )

    for (

        commit,

        selected_core_files

    ) in commits:

        build_snapshot(

            commit,

            selected_core_files

        )

    print(

        "Dataset build complete."

    )