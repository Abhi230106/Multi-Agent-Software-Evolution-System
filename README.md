# Multi-Agent Software Evolution Framework

An AI-powered multi-agent framework that automatically analyzes, refactors, validates, and evaluates software evolution across real Git commit histories using AST-based transformations and Large Language Models (LLMs).

---

## Overview

Software systems continuously evolve through thousands of commits, making manual code modernization expensive and time-consuming. This project proposes an autonomous multi-agent framework that extracts real-world Git commits, performs structural and semantic refactoring, validates correctness, evaluates improvements, and generates comprehensive reports and visualizations.

The framework combines traditional static analysis with Large Language Models to modernize legacy code while preserving functionality.

---

## Key Features

- Automatic Git commit dataset extraction
- AST-based structural refactoring
- LLM-based semantic code modernization
- Validation of refactored code
- Software improvement scoring
- Runtime and performance analysis
- Automatic report generation
- Interactive evaluation metrics
- Visualization dashboard
- Human-readable commit summaries

---

## Framework Architecture

```
Git Repository
      │
      ▼
Dataset Extraction Agent
      │
      ▼
Planning Agent
      │
      ▼
AST Refactoring Agent
      │
      ▼
LLM Refactoring Agent
      │
      ▼
Validation Agent
      │
      ▼
Improvement Scoring Agent
      │
      ▼
Evaluation Metrics Agent
      │
      ▼
Visualization Dashboard
```

---

## Technologies Used

- Python
- AST (Abstract Syntax Tree)
- Ollama
- Qwen2.5-Coder 7B
- Pandas
- OpenPyXL
- JSON
- Git
- VS Code Extension API

---

## Project Pipeline

### 1. Dataset Extraction

The framework extracts real software evolution history from Git repositories.

- Reads commit history
- Selects logic-rich commits
- Creates repository snapshots
- Stores commit metadata

---

### 2. Planning Agent

Determines the refactoring strategy for each commit.

Outputs:

- refactor_plan.json

---

### 3. AST Refactoring Agent

Performs deterministic code transformations without changing software behavior.

Examples include:

- Simplifying conditional statements
- Removing redundant comparisons
- Improving code readability
- Standardizing syntax

Outputs:

- Refactored Python files
- AST reports

---

### 4. LLM Refactoring Agent

Uses Qwen2.5-Coder through Ollama to improve code quality while preserving functionality.

Tasks include:

- Modern Python syntax
- Better naming
- Cleaner logic
- Improved maintainability

Outputs:

- *_llm.py
- llm_refactor_report.json

---

### 5. Validation Agent

Ensures generated code remains syntactically correct and classifies files as:

- Safe
- Risky
- Failed

Outputs:

- validation_report.json

---

### 6. Improvement Scoring Agent

Evaluates code quality improvements.

Metrics include:

- Readability
- Maintainability
- Structural improvements

Outputs:

- improvement_report.json

---

### 7. Evaluation Metrics

Aggregates project-wide statistics including:

- Validation success
- Runtime
- Improvement rate
- Files processed

Outputs:

- evaluation_metrics.json
- commit_metrics_table.csv
- commit_metrics_table.xlsx

---

### 8. Visualization Dashboard

Automatically generates charts illustrating:

- Validation success
- Runtime
- Improvement statistics
- Software evolution trends

---

## Project Structure

```
dataset/
│
├── requests_dataset/
│   ├── commits/
│   ├── refactored_output/
│   └── llm_refactored_output/
│
agents/
│
├── dataset_builder/
├── planning_agent/
├── ast_refactor_agent/
├── llm_refactor_agent/
├── validation_agent/
├── improvement_scoring/
└── evaluation_metrics/
│
reports/
│
├── evaluation_metrics.json
├── commit_metrics_table.csv
└── commit_metrics_table.xlsx
│
visualization/
│
├── validation_chart.png
├── improvement_chart.png
├── runtime_chart.png
└── scale_chart.png
```

---

## Experimental Evaluation

The framework was evaluated using real commit histories extracted from the open-source Requests GitHub repository.

Evaluation included:

- Multiple real Git commits
- Structural refactoring
- LLM-assisted modernization
- Automated validation
- Runtime analysis
- Improvement scoring

---

## Example Outputs

Generated artifacts include:

- Refactored Python source files
- Validation reports
- Improvement reports
- Runtime statistics
- Excel evaluation tables
- Visualization charts

---

## Future Enhancements

- Multi-LLM support
- Reinforcement Learning for strategy selection
- Automatic regression testing
- CI/CD integration
- GitHub Pull Request generation
- Multi-language support
- Docker deployment
- Cloud-based distributed execution

---

## Authors

**Abhiram Y**

B.Tech Artificial Intelligence

---

## License

This project is developed for academic and research purposes.
