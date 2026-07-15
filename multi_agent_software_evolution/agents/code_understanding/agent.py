import json
from pathlib import Path
import subprocess

DATASET_ROOT = Path("dataset/requests_dataset/commits")
REPO_PATH = Path("dataset/requests")


def get_diff_stats(commit_hash):
    """
    Returns files changed, lines added, lines removed
    """
    result = subprocess.run(
        ["git", "-C", str(REPO_PATH), "show", "--stat", "--oneline", commit_hash],
        capture_output=True,
        text=True,
        errors="ignore"
    )

    files_changed = []
    lines_added = 0
    lines_removed = 0

    for line in result.stdout.splitlines():
        if "|" in line and ("+" in line or "-" in line):
            parts = line.split("|")
            file_name = parts[0].strip()
            stats = parts[1]
            files_changed.append(file_name)
            lines_added += stats.count("+")
            lines_removed += stats.count("-")

    return files_changed, lines_added, lines_removed


def classify_change(files_changed):
    """
    Very simple, explainable change classification
    """
    if all("doc" in f.lower() or f.endswith(".md") for f in files_changed):
        return "documentation"
    if any("test" in f.lower() for f in files_changed):
        return "test_change"
    if any(f.endswith(".py") for f in files_changed):
        return "code_change"
    return "other"


def analyze_commit(commit_dir: Path):
    commit_hash = commit_dir.name.replace("commit_", "")

    files_changed, lines_added, lines_removed = get_diff_stats(commit_hash)
    change_type = classify_change(files_changed)

    size = lines_added + lines_removed
    scope = "small" if size < 50 else "moderate" if size < 200 else "large"

    report = {
        "raw_metrics": {
            "files_changed": files_changed,
            "lines_added": lines_added,
            "lines_removed": lines_removed,
            "change_type": change_type
        },
        "interpretation": {
            "severity": "low" if scope == "small" else "medium" if scope == "moderate" else "high",
            "meaning": (
                f"This commit introduces a {scope} {change_type} modification "
                f"affecting {len(files_changed)} file(s)."
            )
        },
        "summary": (
            f"This commit makes a {scope} {change_type} update. "
            f"It modifies {len(files_changed)} file(s) with "
            f"{lines_added} lines added and {lines_removed} lines removed. "
            "The change appears focused and intentional."
        )
    }

    output_path = commit_dir / "change_summary.json"
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"Code understanding completed for {commit_dir.name}")


if __name__ == "__main__":
    for commit_dir in DATASET_ROOT.iterdir():
        if commit_dir.is_dir() and commit_dir.name.startswith("commit_"):
            analyze_commit(commit_dir)
