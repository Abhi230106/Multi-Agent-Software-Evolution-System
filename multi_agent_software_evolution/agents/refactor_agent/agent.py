import json
from pathlib import Path

DATASET_ROOT = Path("dataset/requests_dataset/commits")


def load_dependency_evolution():
    evo_file = DATASET_ROOT / "dependency_evolution.json"
    if not evo_file.exists():
        return []
    return json.loads(evo_file.read_text(encoding="utf-8", errors="ignore"))


def analyze_commit(commit_dir: Path, evolution_data):
    arch_file = commit_dir / "architecture_report.json"
    if not arch_file.exists():
        return

    arch = json.loads(arch_file.read_text(encoding="utf-8", errors="ignore"))

    suggestions = []

    # Rule 1: Many architectural violations
    if arch.get("violation_count", 0) > 5:
        suggestions.append({
            "type": "architecture_cleanup",
            "message": "High number of architectural violations detected. Consider reviewing module boundaries."
        })

    # Rule 2: Test-core coupling (soft advice)
    for v in arch.get("violations", []):
        if v.get("type") == "test_core_coupling":
            suggestions.append({
                "type": "testing_structure",
                "message": "Tests directly import core modules. This is acceptable but consider using public APIs where possible."
            })
            break

    # Rule 3: Dependency growth trend
    evo_entry = next((e for e in evolution_data if e["commit"] == commit_dir.name), None)
    if evo_entry and evo_entry.get("total_dependencies", 0) > 200:
        suggestions.append({
            "type": "dependency_reduction",
            "message": "High dependency count detected. Consider simplifying or modularizing heavily coupled files."
        })

    output = {
        "commit": commit_dir.name,
        "suggestions": suggestions
    }

    out_path = commit_dir / "refactor_suggestions.json"
    out_path.write_text(json.dumps(output, indent=2), encoding="utf-8")

    print(f"Refactor suggestions generated for {commit_dir.name}")


if __name__ == "__main__":
    evolution_data = load_dependency_evolution()

    for commit_dir in DATASET_ROOT.iterdir():
        if commit_dir.is_dir() and commit_dir.name.startswith("commit_"):
            analyze_commit(commit_dir, evolution_data)
