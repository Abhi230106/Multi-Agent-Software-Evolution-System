import json
from pathlib import Path

DATASET_ROOT = Path("dataset/requests_dataset/commits")


def analyze_commit(commit_dir: Path):
    snapshot_dir = commit_dir / "snapshot"
    summary_file = commit_dir / "change_summary.json"

    if not snapshot_dir.exists() or not summary_file.exists():
        return

    # Load change summary safely
    raw = summary_file.read_text(encoding="utf-8", errors="ignore").strip()
    try:
        summary = json.loads(raw)
    except json.JSONDecodeError:
        summary = {}

    change_type = summary.get("change_type") or summary.get("type") or "unknown"

    # Collect test files
    test_files = list(snapshot_dir.rglob("test_*.py"))
    has_tests = len(test_files) > 0

    # Heuristic risk scoring
    risk_score = 0
    reasons = []

    if change_type in {"bug_fix", "refactor"}:
        risk_score += 2
        reasons.append("Code-modifying change detected.")

    if not has_tests:
        risk_score += 3
        reasons.append("No test files found in snapshot.")

    if "dependency" in change_type:
        risk_score += 2
        reasons.append("Dependency-related change may affect multiple modules.")

    risk_level = "low"
    if risk_score >= 4:
        risk_level = "high"
    elif risk_score >= 2:
        risk_level = "medium"

    report = {
        "commit": commit_dir.name,
        "change_type": change_type,
        "risk_score": risk_score,
        "risk_level": risk_level,
        "reasons": reasons,
        "test_files_detected": len(test_files)
    }

    out_path = commit_dir / "regression_report.json"
    out_path.write_text(json.dumps(report, indent=2), encoding="utf-8")

    print(f"Regression risk assessed for {commit_dir.name}")


if __name__ == "__main__":
    for commit_dir in DATASET_ROOT.iterdir():
        if commit_dir.is_dir() and commit_dir.name.startswith("commit_"):
            analyze_commit(commit_dir)
