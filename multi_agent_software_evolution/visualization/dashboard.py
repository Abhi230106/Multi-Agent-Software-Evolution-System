import json
from pathlib import Path
import matplotlib.pyplot as plt

plt.rcParams["figure.autolayout"] = True

metrics_file = Path(
    "dataset/requests_dataset/llm_refactored_output/evaluation_metrics.json"
)

data = json.loads(
    metrics_file.read_text(
        encoding="utf-8"
    )
)

safe = data["safe_rewrites"]
risky = data["risky_rewrites"]
failed = data["failed_rewrites"]

improvement = float(
    data["improvement_rate"].replace(
        "%",""
    )
)

runtime = float(
    data["average_runtime_per_commit"]
    .replace(" sec","")
)

commits = data["commits_analyzed"]

files=data["files_processed"]


# ===============================
# CHART 1
# Validation Results
# ===============================

fig=plt.figure(figsize=(10,6))

labels=["Safe","Risky","Failed"]

values=[safe,risky,failed]

bars=plt.bar(
    labels,
    values
)

plt.title(
"Autonomous Rewrite Validation Results",
fontsize=14,
fontweight='bold'
)

plt.ylabel(
"Number of Files"
)

plt.xlabel(
"Validation Category"
)

for bar in bars:

    y=bar.get_height()

    plt.text(

        bar.get_x()
        +
        bar.get_width()/2,

        y+0.5,

        str(int(y)),

        ha='center'
    )

plt.figtext(

0.5,

-0.08,

"Shows how many rewritten files passed structural validation checks.",

ha='center',

fontsize=9
)

plt.savefig(
"visualization/validation_chart.png"
)

plt.close()


# ===============================
# CHART 2
# Improvement
# ===============================

fig=plt.figure(
figsize=(10,6)
)

plt.pie(

[
improvement,
100-improvement
],

labels=[

f"Improved ({improvement:.1f}%)",

f"Unchanged ({100-improvement:.1f}%)"

],

autopct='%1.1f%%'

)

plt.title(

"Autonomous Refactoring Outcome Distribution",

fontsize=14,

fontweight='bold'

)

plt.figtext(

0.5,

-0.08,

"Represents proportion of files with measurable improvements after refactoring.",

ha='center',

fontsize=9

)

plt.savefig(
"visualization/improvement_chart.png"
)

plt.close()


# ===============================
# CHART 3
# Runtime
# ===============================

fig=plt.figure(
figsize=(10,6)
)

bars=plt.bar(

["Average Runtime"],

[runtime]

)

plt.ylabel(
"Seconds"
)

plt.title(

"Framework Runtime Performance",

fontsize=14,

fontweight='bold'

)

for bar in bars:

    y=bar.get_height()

    plt.text(

        bar.get_x()
        +
        bar.get_width()/2,

        y+0.01,

        f"{runtime:.2f}s",

        ha='center'
    )

plt.figtext(

0.5,

-0.08,

"Average time required to process one commit through the autonomous pipeline.",

ha='center',

fontsize=9

)

plt.savefig(
"visualization/runtime_chart.png"
)

plt.close()


# ===============================
# CHART 4
# Project Scale
# ===============================

fig=plt.figure(
figsize=(10,6)
)

bars=plt.bar(

["Commits","Files"],

[commits,files]

)

plt.ylabel(
"Count"
)

plt.title(

"Dataset Processing Scale",

fontsize=14,

fontweight='bold'

)

for bar in bars:

    y=bar.get_height()

    plt.text(

        bar.get_x()
        +
        bar.get_width()/2,

        y+0.5,

        str(int(y)),

        ha='center'
    )

plt.figtext(

0.5,

-0.08,

"Shows workload size processed by the framework during experimentation.",

ha='center',

fontsize=9

)

plt.savefig(
"visualization/scale_chart.png"
)

plt.close()

print(
"\nProfessional dashboard generated successfully."
)