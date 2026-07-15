import json
from pathlib import Path
import matplotlib.pyplot as plt

DATASET_ROOT = Path("dataset/requests_dataset/commits")


def load_decay_scores():
    path = DATASET_ROOT / "decay_scores.json"
    return json.loads(path.read_text(encoding="utf-8"))


def main():
    data = load_decay_scores()

    commits = list(range(len(data)))
    decay = [d["decay_score"] for d in data]
    arch = [d["components"]["architecture"] for d in data]
    deps = [d["components"]["dependencies"] for d in data]
    reg = [d["components"]["regression"] for d in data]

    # Plot 1: Overall decay trend
    plt.figure()
    plt.plot(commits, decay)
    plt.xlabel("Commit index")
    plt.ylabel("Decay score")
    plt.title("Software Decay Over Time")
    plt.show()

    # Plot 2: Component contributions
    plt.figure()
    plt.stackplot(commits, arch, deps, reg)
    plt.xlabel("Commit index")
    plt.ylabel("Score contribution")
    plt.title("Decay Score Components Over Time")
    plt.legend(["Architecture", "Dependencies", "Regression"])
    plt.show()


if __name__ == "__main__":
    main()
