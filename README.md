# Multi-Agent Software Evolution System

A set of small Python agents that read the real commit history of a project, work out where the code is under strain, refactor it, and then ask a local LLM to modernize it. I built it as a course project in NLP, using [psf/requests](https://github.com/psf/requests) as the test subject.

Everything runs locally. The LLM step uses Qwen2.5-Coder 7B through Ollama, so there are no paid APIs and no model training.

## How it works

Each agent is a standalone script that reads the JSON left behind by the agents before it and writes its own report into the commit's folder.

1. **Build the dataset** (`scripts/build_dataset.py`). Picks logic-heavy commits from a local clone of requests and saves a snapshot of the core source for each one.
2. **Understand the change** (`code_understanding`). Summarizes what each commit touched.
3. **Look for pressure** (`architecture_guardian`, `dependency_evolution`, `regression_risk`). Checks imports and structure, tracks dependencies coming and going, and estimates regression risk from the kind of change and whether tests moved with it.
4. **Suggest and coordinate** (`refactor_suggestion`, `orchestrator`). Turns those signals into refactoring suggestions and a combined report per commit. `scripts/generate_decay_scores.py` and `scripts/plot_decay.py` turn the reports into a decay score over time.
5. **Plan** (`refactor_planner`). Picks a refactoring strategy for each commit.
6. **AST refactor** (`ast_refactor_engine`). Makes small, rule-based edits such as simplifying conditions and removing redundant comparisons.
7. **LLM refactor** (`llm_refactor_agent`). Sends each file to Qwen2.5-Coder with instructions to improve readability while keeping behavior the same.
8. **Validate and score** (`validation_agent`, `improvement_scoring`, `evaluation_metrics`). Parses every rewrite with Python's `ast` module, marks it safe, risky or failed, and rolls the numbers up into CSV, Excel and JSON tables.
9. **Chart it** (`visualization/dashboard.py`). Draws validation, runtime and improvement charts.

## Results

From `reports/evaluation_metrics.json`, on 34 commits from requests:

| What | Value |
|---|---|
| Files rewritten by the LLM | 37 |
| Rewrites that parsed as valid Python | 35 |
| Rewrites that failed | 2 |
| Average runtime per commit | about 124 seconds |

The validation step checks that each rewrite still parses. It doesn't run the requests test suite, so "valid" here means syntactically sound, not proven to behave the same.

## Running it

You'll need Python 3.10 or newer, Git, and [Ollama](https://ollama.com).

```bash
pip install -r requirements.txt
ollama pull qwen2.5-coder:7b

cd multi_agent_software_evolution
git clone https://github.com/psf/requests dataset/requests
python scripts/build_dataset.py
```

Then run the agents from the same folder, in this order:

```bash
python agents/code_understanding/agent.py
python agents/architecture_guardian/agent.py
python agents/dependency_evolution/agent.py
python agents/regression_risk/agent.py
python agents/refactor_suggestion/agent.py
python agents/orchestrator/agent.py
python scripts/generate_decay_scores.py
python agents/refactor_planner/agent.py
python agents/ast_refactor_engine/agent.py
python agents/llm_refactor_agent/agent.py
python agents/validation_agent/agent.py
python agents/improvement_scoring/agent.py
python agents/evaluation_metrics/agent.py
python visualization/dashboard.py
```

The `vscode_plugin` folder has a small extension that runs the last five steps from inside VS Code.

## What's in the repo

```
multi_agent_software_evolution/
  agents/           one folder per agent
  scripts/          dataset building and decay scoring
  dataset/          commit snapshots and every agent's output for requests
  reports/          final metrics tables
  visualization/    dashboard script and charts
  demo_trace/       one file followed through the whole pipeline
  vscode_plugin/    VS Code extension
```

## Ideas for later

- Run each project's own tests against the rewritten files
- Try more than one model and compare them
- Support languages other than Python

## Author

Abhiram Y, B.Tech in Artificial Intelligence, Amrita Vishwa Vidyapeetham

## License

All rights reserved. You're welcome to read the code here, but please ask me before you use, copy or change any of it. The details are in [LICENSE](LICENSE).
