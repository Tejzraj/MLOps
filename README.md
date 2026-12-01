## Phase 2 ML/backend contribution

Start with **[the teammate setup and Streamlit/API handoff](docs/phase2/teammate_handoff.md)**. It covers the verified private B0 v1.0.0 ZIP, checksum verification, isolated API installation and INTERVIEW_MODEL_BUNDLE. Model binaries and datasets are not in Git.

## Phase 3 MLOps Dashboard & DevOps (Workstream 3)

See **[the Phase 3 MLOps Dashboard & DevOps runbook](docs/phase3/dashboard_and_devops.md)** and **[the dashboard README](mlops_dashboard/README.md)** for the separate Streamlit administration dashboard (`port 8502`), Docker Compose profiles (`monitoring` for Prometheus `9090` / Grafana `3000`), `.env.example` secret requirements, and GHCR CI/CD integration based on [`docs/phase3/INTEGRATION_SPEC.md`](docs/phase3/INTEGRATION_SPEC.md).

B0 is privately registered in W&B, but teammate Registry Viewer access is blocked by the current plan; use the private ZIP temporarily and do not run cloud retrieval yet. Nine historical experiment runs remain offline. Phase 1 source, DVC pipeline and MLflow records are preserved. This contribution adds experiments, Pytest, GX validation and local FastAPI inference; Docker, CI/CD, monitoring and deployment are outside this contribution.

---

<div align="center">

<img src="docs/assets/banner.svg" alt="AI-Based Interview Preparation Assistant" width="100%" />

# AI-Based Interview Preparation Assistant

### A reproducible MLOps foundation for interview-answer quality classification

<<<<<<< HEAD
**Data validation → Preprocessing → TF-IDF features → Baseline training → Evaluation**

[![Python](https://img.shields.io/badge/Python-3.11-FF6B00?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![DVC](https://img.shields.io/badge/DVC-Pipeline-FF8C00?style=for-the-badge&logo=dvc&logoColor=white)](https://dvc.org/)
[![MLflow](https://img.shields.io/badge/MLflow-Experiment_Tracking-FFA726?style=for-the-badge&logo=mlflow&logoColor=white)](https://mlflow.org/)
[![Scikit-learn](https://img.shields.io/badge/Scikit--learn-Baseline_ML-FF6B00?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![Course](https://img.shields.io/badge/Course-AI252TA%20%7C%20Semester%20V-FF8C00?style=flat-square)](https://github.com/Tejzraj/MLOps)
=======
<!-- Technology Badges -->
[![Python 3.11+](https://img.shields.io/badge/Python-3.11-FF6B00?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![DVC](https://img.shields.io/badge/DVC-v3.67_Data_Ops-FF8C00?style=for-the-badge&logo=dvc&logoColor=white)](https://dvc.org/)
[![MLflow](https://img.shields.io/badge/MLflow-Tracking_&_Registry-FFA726?style=for-the-badge&logo=mlflow&logoColor=white)](https://mlflow.org/)
[![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-Modeling-FF6B00?style=for-the-badge&logo=scikit-learn&logoColor=white)](https://scikit-learn.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Serving_(Phase_2)-1A1A1A?style=for-the-badge&logo=fastapi&logoColor=FF8C00)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Containers_(Phase_2)-1A1A1A?style=for-the-badge&logo=docker&logoColor=FF8C00)](https://www.docker.com/)
[![GitHub Actions](https://img.shields.io/badge/CI%2FCD-Actions_(Phase_2)-1A1A1A?style=for-the-badge&logo=github-actions&logoColor=FF8C00)](https://github.com/features/actions)
[![Evidently](https://img.shields.io/badge/Evidently-Drift_Ops_(Phase_3)-1A1A1A?style=for-the-badge&logo=datadog&logoColor=FF8C00)](https://www.evidentlyai.com/)

<!-- Project & Academic Badges -->
[![Course](https://img.shields.io/badge/Course-AI252TA%3A%20MLOps-FF6B00?style=flat-square&logo=bookstack&logoColor=white)](https://github.com/Tejzraj/MLOps)
[![Semester](https://img.shields.io/badge/Semester-V-FF8C00?style=flat-square)](https://github.com/Tejzraj/MLOps)
[![Status](https://img.shields.io/badge/Project_Stage-Phase_1%20(Development_%26_Reproducibility)-FFA726?style=flat-square)](docs/PROJECT_STATUS.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-0D1117?style=flat-square&logo=opensourceinitiative&logoColor=white)](LICENSE)
>>>>>>> teammate/main
[![SDG 4](https://img.shields.io/badge/UN%20SDG-4%20Quality%20Education-FF6B00?style=flat-square)](https://sdgs.un.org/goals/goal4)
[![SDG 8](https://img.shields.io/badge/UN%20SDG-8%20Decent%20Work-FF8C00?style=flat-square)](https://sdgs.un.org/goals/goal8)

</div>

---

## Project overview

The **AI-Based Interview Preparation Assistant** is a machine-learning project designed to help candidates practise technical and behavioural interview questions. Its planned model takes an interview question and a candidate's answer, predicts an answer-quality category, and can later support useful feedback.

This repository focuses on the **MLOps lifecycle** behind that model: data validation, reproducible preprocessing, leakage-aware feature building, baseline model training, evaluation, and experiment tracking.

<<<<<<< HEAD
> [!IMPORTANT]
> **Current status:** The Phase 1 code and automated test foundation have been implemented. The test suite and DVC pipeline graph have been checked, but a compatible, labelled dataset is not yet available at `data/raw/interview_data.csv`. Therefore, a complete real-data `dvc repro`, real model training, and held-out evaluation have **not** yet been demonstrated. No model-performance numbers are claimed.
=======
> [!NOTE]
> **Status:** Phase 1 (Development & Reproducibility) is finished through test evaluation; see [`reports/phase1/phase1_report.md`](reports/phase1/phase1_report.md). Phase 2 ML experiments, data validation and local FastAPI serving are implemented on phase-2-model-api; no model is deployed. See the Phase 2 handoff below. Faculty review of the dataset change is pending.

---

## Quick Start (Phase 1)

**Prerequisites:** Python 3.11, Git, `make`.

```bash
# 1. Clone and enter the repository
git clone https://github.com/Tejzraj/MLOps.git
cd MLOps

# 2. Create virtual environment and install dependencies
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. Allow MLflow file store (required for local tracking)
export MLFLOW_ALLOW_FILE_STORE=true

# 4. Download the Mohler ASAG dataset (open_ended split) from Hugging Face
python src/data/download_mohler.py

# 5. Run the full DVC pipeline (data → split → features → train → evaluate)
dvc repro

# 6. Run tests
python -m pytest -q
```

**Dataset:** Mohler ASAG (Short Answer Grading) — `nkazi/MohlerASAG` on Hugging Face, subset `cleaned`, split `open_ended`, 2,273 rows, 81 questions, CC BY 4.0 license (Mohler, Bunescu & Mihalcea 2011). The `data/external/mohler/open_ended.parquet` is DVC-tracked; teammates must run the download command above because the DVC remote (`~/dvc_storage`) is local-only and `dvc pull` will not work for them.

**Files not in Git (enforced by `.gitignore`):** `data/`, `models/*.joblib`, `mlruns/`, `.env`. Commit only code, config, and `dvc.lock`/`*.dvc` pointer files.

> [!NOTE]
> **Phase 1 is complete through evaluation.** The quickstart runs the full pipeline through test evaluation. See [`reports/phase1/phase1_report.md`](reports/phase1/phase1_report.md) for results, limitations, and reproducibility details. Phase 2 (serving, CI/CD) is planned next.
>>>>>>> teammate/main

## Current milestone

| Component | Status | Evidence / next action |
|---|---|---|
| Project structure and environment | Complete | `pyproject.toml`, `requirements.txt`, `Makefile` |
| Dataset schema and annotation rubric | Documented | `docs/dataset/` |
| Data validation and loading | Implemented; unit-tested | `src/data/validation.py`, `src/data/load_data.py` |
| Preprocessing and grouped data splits | Implemented; unit-tested | `src/data/preprocess.py` |
| TF-IDF feature pipeline | Implemented; unit-tested | `src/features/build_features.py` |
| Baseline training with MLflow logging | Implemented; unit-tested | `src/models/train_baseline.py` |
| Evaluation and report generation | Implemented; unit-tested | `src/evaluation/evaluate.py` |
| DVC pipeline definition | Defined; `dvc dag` checked | `dvc.yaml` |
| Automated tests and code-quality checks | Reported passing in the latest development check | Commands below |
| Real-data end-to-end reproduction | **Pending** | Obtain a compatible, appropriately licensed labelled dataset |
| API, Docker, CI/CD, monitoring | Planned | Later project phases |

<<<<<<< HEAD
For the detailed status, see [`docs/PROJECT_STATUS.md`](docs/PROJECT_STATUS.md). The latest source audit is in [`docs/dataset/CS_FUNDAMENTALS_SOURCE_AUDIT.md`](docs/dataset/CS_FUNDAMENTALS_SOURCE_AUDIT.md), and the reproduction notes are in [`docs/reproducibility/REPRODUCIBILITY.md`](docs/reproducibility/REPRODUCIBILITY.md).
=======
```text
========================================================================================
                                 PROJECT PROGRESSION
========================================================================================
Phase 0: Foundation & Environment    [████████████████████] 100% (Completed)
Phase 1: Development & Reproduce     [████████████████░░]  80% (In Progress)
Phase 2: Serving & CI/CD Pipeline    [░░░░░░░░░░░░░░░░░░░░]   0% (Planned)
Phase 3: Observability & Governance  [░░░░░░░░░░░░░░░░░░░░]   0% (Planned)
========================================================================================
CURRENT ACTIVE PHASE : PHASE 1 — DEVELOPMENT & REPRODUCIBILITY
NEXT MILESTONE       : PHASE 1 REPORT & PHASE 2 PLANNING
========================================================================================
```
>>>>>>> teammate/main

## ML problem

**Inputs:** an interview question and a candidate's written answer.  
**Target:** a four-class answer-quality label.

<<<<<<< HEAD
| Label | Category | General interpretation |
|---:|---|---|
| 0 | Poor | Incorrect, irrelevant, or incoherent response |
| 1 | Needs Improvement | Partially relevant response missing important concepts |
| 2 | Good | Mostly correct and clearly explained response |
| 3 | Excellent | Detailed, accurate response that may explain trade-offs and edge cases |

These definitions are an annotation rubric, not a claim that the model has already learned or validated these categories. Final labels require suitable candidate responses and a consistent annotation process.
=======
```text
Phase 1 Execution Flow:
Dataset Specification ──► Dataset Acquisition ──► EDA ──► Feature Engineering ──► Baseline Model ──► MLflow Tracking
    [COMPLETED]             [COMPLETED]         [COMPLETED]    [COMPLETED]            [COMPLETED]           [COMPLETED]
```

| Lifecycle Component | Status | Artifact / Documentation Reference |
| :--- | :---: | :--- |
| **Dataset Specification** | `[x] COMPLETED` | [`docs/dataset/DATASET_SPECIFICATION.md`](docs/dataset/DATASET_SPECIFICATION.md) |
| **Labeling Guidelines & Rubric** | `[x] COMPLETED` | [`docs/dataset/LABELING_GUIDELINES.md`](docs/dataset/LABELING_GUIDELINES.md) |
| **Data Collection Protocol** | `[x] COMPLETED` | [`docs/dataset/DATA_COLLECTION.md`](docs/dataset/DATA_COLLECTION.md) |
| **Faculty Approval Dossier** | `[x] COMPLETED` | [`docs/dataset/DATASET_APPROVAL.md`](docs/dataset/DATASET_APPROVAL.md) |
| **Faculty Committee Review** | `[ ] PENDING` | pending |
| **Dataset Acquisition & DVC Tracking** | `[x] COMPLETED` | `data/raw/interview_data.parquet` (DVC-tracked via `dvc.lock`) |
| **Exploratory Data Analysis (EDA)** | `[x] COMPLETED` | [`notebooks/01_data_exploration.ipynb`](notebooks/01_data_exploration.ipynb) |
| **Feature Engineering Pipeline** | `[x] COMPLETED` | [`notebooks/03_feature_engineering.ipynb`](notebooks/03_feature_engineering.ipynb), `src/features/build_features.py` |
| **Baseline Model Training (Logistic Regression)** | `[x] COMPLETED` | [`notebooks/04_baseline_models.ipynb`](notebooks/04_baseline_models.ipynb), `src/models/train_baseline.py` |
| **Comparison Model Training (Random Forest)** | `[x] COMPLETED` | `src/models/train_compare.py`, `models/rf_model.joblib` |
| **MLflow Experiment Tracking** | `[x] COMPLETED` | `mlruns/`, experiment: `interview-answer-quality-baseline` |
| **Full Pipeline Reproducibility (`dvc repro`)** | `[x] COMPLETED` | Verified: two consecutive runs skip all stages |
| **Phase 1 Synthesis Report** | `[x] COMPLETED` | [`reports/phase1/phase1_report.md`](reports/phase1/phase1_report.md) |
>>>>>>> teammate/main

### Important data requirement

A question-and-reference-answer collection alone is **not** enough to train this supervised classifier. Training requires candidate responses paired with defensible quality labels. Do not substitute reference answers for candidate answers or invent labels merely to make the pipeline run.

<<<<<<< HEAD
The intended dataset schema is documented in [`docs/dataset/DATASET_SPECIFICATION.md`](docs/dataset/DATASET_SPECIFICATION.md). Feature construction should use the question and candidate-answer text; target labels, scores, and other label-derived fields must not leak into the model inputs. Data splits should keep related examples grouped by question to reduce leakage.

## Pipeline architecture
=======
**Dataset Used:** Mohler Short-Answer Grading (ASAG) corpus — `nkazi/MohlerASAG` on Hugging Face, subset `cleaned`, split `open_ended`, 2,273 candidate answers across 81 questions from one introductory data-structures course (University of North Texas), CC BY 4.0 license. Replaces the earlier synthetic interview data specification.

```
┌─────────────────────────────────┐       ┌─────────────────────────────────┐
│       Interview Question        │   +   │        Candidate Answer         │
└────────────────┬────────────────┘       └────────────────┬────────────────┘
                 │                                         │
                 └────────────────────┬────────────────────┘
                                      │
                                      ▼
                      ┌───────────────────────────────┐
                      │    ML Feature Extraction      │
                      │  (TF-IDF / Length / Reference  │
                      │   Similarity / 2,824 features) │
                      └───────────────┬───────────────┘
                                      │
                                      ▼
                      ┌───────────────────────────────┐
                      │ Answer Quality Classification │
                      └───────────────┬───────────────┘
                                      │
          ┌──────────────┬────────────┴────────────┬──────────────┐
          ▼              ▼                         ▼              ▼
       Class 0        Class 1                    Class 2        Class 3
      [ Poor ]  [ Needs Improvement ]           [ Good ]     [ Excellent ]
```

### Problem Definition
- **Input:** Interview question (`question`), reference answer (`reference_answer`), candidate answer (`candidate_answer`).
- **Target Output:** 4-class ordinal quality classification (`quality_label` $\in \{0, 1, 2, 3\}$) derived from `score_avg` (mean of two human graders, 0–5) using thresholds: Poor $\le$ 2.0, Needs Improvement $\le$ 3.5, Good $\le$ 4.5, Excellent $\le$ 5.0.
- **Evaluation Criteria (from Mohler dataset human scores):**
  - **Class 0 (Poor):** score_avg in [0.0, 2.0)
  - **Class 1 (Needs Improvement):** score_avg in [2.0, 3.5)
  - **Class 2 (Good):** score_avg in [3.5, 4.5)
  - **Class 3 (Excellent):** score_avg in [4.5, 5.0]

---

## End-to-End MLOps Architecture
>>>>>>> teammate/main

```mermaid
flowchart TD
    A["Raw labelled dataset<br/>data/raw/interview_data.csv"] --> B["Load and validate<br/>src/data/load_data.py"]
    B --> C["Normalize and split by group<br/>src/data/preprocess.py"]
    C --> D["Train / validation / test data"]
    D --> E["Fit TF-IDF on training data<br/>src/features/build_features.py"]
    E --> F["Train baseline classifier<br/>src/models/train_baseline.py"]
    F --> G["Evaluate on held-out test data<br/>src/evaluation/evaluate.py"]
    F <--> H["MLflow tracking"]
    G --> I["Metrics and confusion matrix"]
    J["DVC pipeline: dvc.yaml"] -. "orchestrates stages" .-> B
```

The intended split is **70% train / 10% validation / 20% test**, with grouping by question ID. The vectorizer must be fitted on training data only. The test set is reserved for final evaluation rather than model selection.

## Technology stack

<<<<<<< HEAD
| Technology | Purpose |
|---|---|
| Python | Pipeline implementation |
| Pandas / NumPy | Tabular data processing |
| scikit-learn | TF-IDF and baseline classifiers |
| DVC | Pipeline orchestration and data/artifact versioning |
| MLflow | Experiment parameters, metrics, and artifact tracking |
| pytest | Automated tests |
| Ruff / Black | Linting and formatting |
| FastAPI / Docker / GitHub Actions | Planned serving and delivery work |
| Evidently / Prometheus / Grafana | Planned monitoring and observability |
=======
| Domain | Tool / Technology | Status | Role in Pipeline |
| :--- | :--- | :---: | :--- |
| **Language** | **Python 3.11+** | ![Active](https://img.shields.io/badge/Active-FF6B00?style=flat-square) | Core runtime environment across entire pipeline |
| **Data Ops** | **Pandas, NumPy** | ![Active](https://img.shields.io/badge/Active-FF6B00?style=flat-square) | Numerical transformations, dataframes, and sanitization |
| **Data Versioning** | **DVC (Data Version Control)** | ![Active](https://img.shields.io/badge/Active-FF6B00?style=flat-square) | Git-independent dataset versioning and pipeline orchestration |
| **Machine Learning** | **Scikit-learn** | ![Active](https://img.shields.io/badge/Active-FF6B00?style=flat-square) | Baseline classifiers, TF-IDF vectorization, evaluation metrics |
| **Prototyping** | **Jupyter Lab / Notebooks** | ![Active](https://img.shields.io/badge/Active-FF6B00?style=flat-square) | Exploratory data analysis, error inspection, visualization |
| **Experimentation** | **MLflow** | ![Active](https://img.shields.io/badge/Active-FF6B00?style=flat-square) | Experiment tracking, hyperparameter logging, model registry |
| **Testing** | **PyTest & Coverage** | ![Active](https://img.shields.io/badge/Active-FF6B00?style=flat-square) | Unit, integration, and model invariance testing (25 tests passing) |
| **Serving API** | **FastAPI & Uvicorn** | ![Planned P2](https://img.shields.io/badge/Phase_2-1A1A1A?style=flat-square) | High-performance REST service for real-time inference |
| **Containerization** | **Docker** | ![Planned P2](https://img.shields.io/badge/Phase_2-1A1A1A?style=flat-square) | Multi-stage, reproducible microservice container builds |
| **CI/CD** | **GitHub Actions** | ![Planned P2](https://img.shields.io/badge/Phase_2-1A1A1A?style=flat-square) | Automated linting, test execution, container push |
| **Observability** | **Evidently AI** | ![Planned P3](https://img.shields.io/badge/Phase_3-1A1A1A?style=flat-square) | Text drift detection, data quality, and model degradation |
| **Metrics & UI** | **Prometheus & Grafana** | ![Planned P3](https://img.shields.io/badge/Phase_3-1A1A1A?style=flat-square) | System metric scraping and real-time operations dashboard |
>>>>>>> teammate/main

## Quickstart

### 1. Clone and set up the environment

<<<<<<< HEAD
=======
### Legend
- `[x]` Completed
- `[~]` In Progress
- `[ ]` Not Started / Planned

```
Phase 0 ───► Phase 1 ───► Phase 2 ───► Phase 3 ───► Phase 4 ───► Phase 5
Foundation   Dev & Repro  Production   Observability Continuous ML Governance
 [100%]         [0%]         [0%]         [0%]         [0%]         [0%]
```

<details open>
<summary><strong>Phase 0 — Project Foundation & Architecture (COMPLETED)</strong></summary>

- [x] Repository initialized with clean remote tracking on `main`
- [x] Full MLOps directory hierarchy initialized (`src/`, `data/`, `notebooks/`, `docs/`, `tests/`)
- [x] Central parameter management configured (`params.yaml`, `configs/config.yaml`)
- [x] Dependency management configured (`requirements.txt`, `requirements-dev.txt`, `pyproject.toml`)
- [x] DVC pipeline blueprint initialized (`dvc.yaml`)
- [x] Developer automation scripts added (`Makefile`)
- [x] Project governance and licensing created (`LICENSE`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `CHANGELOG.md`)
- [x] Custom SVG asset and architecture documentation authored
</details>

<details open>
<summary><strong>Phase 1 — Development & Reproducibility (CURRENT FOCUS)</strong></summary>

- [x] Dataset specification, labeling guidelines, and data collection protocol authored (`docs/dataset/`)
- [x] Faculty review dossier prepared (`docs/dataset/DATASET_APPROVAL.md`)
- [ ] Faculty committee review and formal approval (pending)
- [x] DVC initialized with pipeline blueprint (`dvc.yaml`, `dvc.lock`)
- [x] Dataset acquired: Mohler ASAG (`nkazi/MohlerASAG`), `open_ended` split, 2,273 answers, 81 questions, CC BY 4.0
- [x] Dataset versioned with DVC (`data/raw/interview_data.parquet` tracked in `dvc.lock`)
- [x] Data quality checks and schema verification implemented (`src/data/load_data.py`, `src/data/preprocess.py`)
- [x] Exploratory Data Analysis completed (`notebooks/01_data_exploration.ipynb`, executed)
- [x] Data preprocessing and cleaning pipeline implemented (`src/data/preprocess.py`)
- [x] Grouped (GroupShuffleSplit) train / validation / test partitioning executed (grouped by `question_id`, 56/8/17 questions)
- [x] Feature engineering pipeline constructed: TF-IDF (up to 5,000 terms, 1-2-grams; 2,818 kept) + 5 length features + 1 reference similarity = 2,824 features (`src/features/build_features.py`)
- [x] Baseline Logistic Regression model trained and logged (`src/models/train_baseline.py`, `models/baseline_model.joblib`)
- [x] Comparison Random Forest model trained and evaluated (`src/models/train_compare.py`, `models/rf_model.joblib`)
- [x] MLflow experiment tracking integrated (hyperparameters, metrics, confusion matrices in `mlruns/`)
- [x] Model selection rule implemented and applied (CV f1_macro tie → validation f1_macro tie-break → Random Forest selected)
- [x] Test evaluation completed (Logistic Regression macro-F1 0.3669, Random Forest macro-F1 0.3925, majority baseline 0.1868)
- [x] Full pipeline reproducibility verified using `dvc repro` (two consecutive runs skip all stages)
- [x] Phase 1 synthesis report authored in `reports/phase1/phase1_report.md`
</details>

<details>
<summary><strong>Phase 2 — Productionization & Deployment (PLANNED)</strong></summary>

- [ ] PyTest test suite implemented (unit tests, integration tests, schema tests)
- [ ] Model behavioral and linguistic invariance tests added
- [ ] Model risk, edge-case, and latency profiling conducted
- [ ] MLflow Model Registry integration with stage transitions (`Staging`, `Production`)
- [ ] FastAPI REST inference service built with Pydantic payload validation
- [ ] Multi-stage Docker container built and optimized for inference
- [ ] GitHub Actions CI pipeline configured (lint, test, build)
- [ ] Continuous Deployment workflow configured to cloud environment
</details>

<details>
<summary><strong>Phase 3 — Observability & Continuous Monitoring (PLANNED)</strong></summary>

- [ ] Structured request/response logging framework deployed
- [ ] Evidently AI integrated for data drift and vocabulary shift detection
- [ ] Prometheus metrics exporter configured for inference latency and class counts
- [ ] Grafana / Power BI operational dashboard configured
- [ ] Simulated production data generation script created
- [ ] Data and concept drift experiment simulated and documented
</details>

<details>
<summary><strong>Phase 4 — Continuous ML & Automated Retraining (PLANNED)</strong></summary>

- [ ] Automated drift-triggered retraining orchestrator designed
- [ ] Shadow model deployment and automated candidate comparison evaluation
- [ ] Automated rollback mechanism on performance degradation
- [ ] Continuous model artifact promotion into Model Registry
</details>

<details>
<summary><strong>Phase 5 — Governance, Compliance & Auditability (PLANNED)</strong></summary>

- [ ] Mitchell et al. Model Card authored (`docs/governance/model_card.md`)
- [ ] Dataset provenance and ethical assessment document completed
- [ ] Fairness and dialectal bias evaluation report published
- [ ] Comprehensive academic viva demonstration and reproducible run documentation
</details>

---

## Repository Structure

```text
MLOps/
│
├── README.md                          # Project documentation and architectural overview
├── LICENSE                            # Open-source MIT License
├── CONTRIBUTING.md                    # Developer guidelines and Git workflows
├── CODE_OF_CONDUCT.md                 # Contributor Covenant Code of Conduct
├── CHANGELOG.md                       # Release notes and milestone log
├── .gitignore                         # Comprehensive Python, DVC, and artifact ignores
├── .gitattributes                     # LF normalization and binary file tracking
├── requirements.txt                   # Production ML & MLOps dependencies
├── requirements-dev.txt               # Development, linting, and testing dependencies
├── pyproject.toml                     # Modern build system, ruff, black, and pytest configuration
├── Makefile                           # Developer automation commands
├── dvc.yaml                           # DVC reproducible pipeline stages
├── params.yaml                        # Centralized pipeline hyperparameters
│
├── configs/
│   └── config.yaml                    # Global system and logging configurations
│
├── data/
│   ├── raw/                           # Raw immutable QA datasets (DVC-tracked)
│   ├── interim/                       # Cleaned intermediate QA data
│   ├── processed/                     # Final train/val/test splits
│   └── README.md                      # Dataset specification and governance
│
├── notebooks/                         # Interactive Jupyter scaffolds for Phase 1
│   ├── 01_data_exploration.ipynb      # EDA and quality distribution analysis
│   ├── 02_data_preprocessing.ipynb    # Text sanitization and grouped splitting
│   ├── 03_feature_engineering.ipynb   # TF-IDF and syntactic feature extraction
│   └── 04_baseline_models.ipynb       # Baseline models & MLflow experiment runs
│
├── src/                               # Modular source package
│   ├── __init__.py
│   ├── data/                          # Ingestion, validation, and cleaning logic
│   │   └── __init__.py
│   ├── features/                      # Feature extractors and text transformers
│   │   └── __init__.py
│   ├── models/                        # Baseline modeling and training scripts
│   │   └── __init__.py
│   ├── evaluation/                    # Metric computation and evaluation plots
│   │   └── __init__.py
│   └── utils/                         # Shared utilities, YAML loaders, logging
│       └── __init__.py
│
├── models/                            # Serialized model weights (.joblib, DVC-tracked)
│   └── .gitkeep
│
├── reports/                           # Generated evaluation outputs and documentation
│   ├── figures/                       # Confusion matrices and distribution plots
│   │   └── .gitkeep
│   └── phase1/
│       └── README.md                  # Phase 1 evaluation report placeholder
│
├── tests/                             # PyTest test suite
│   └── README.md                      # Testing architecture and execution guide
│
├── mlruns/                            # Local MLflow tracking experiments (ignored by Git)
│   └── .gitkeep
│
├── docs/                              # Technical documentation hub
│   ├── PROJECT_STATUS.md              # Live milestone status dashboard
│   ├── assets/
│   │   └── banner.svg                 # Neon orange futuristic control center banner
│   ├── architecture/README.md         # System design and component interactions
│   ├── dataset/README.md              # Dataset approval and annotation rubrics
│   ├── experiments/README.md          # Experiment tracking and MLflow protocol
│   ├── mlops/README.md                # CI/CD, Docker, and reproducibility specifications
│   └── governance/README.md           # Model cards, ethics, and bias analysis
│
└── .github/                           # GitHub repository configuration
    ├── workflows/                     # GitHub Actions CI/CD workflows
    │   └── .gitkeep
    ├── ISSUE_TEMPLATE/
    │   ├── bug_report.md              # Structured bug report template
    │   └── feature_request.md         # Structured feature proposal template
    └── PULL_REQUEST_TEMPLATE.md       # Pull request checklist
```

---

## Academic Alignment & Sustainable Development Goals

### Course Context
- **Course Title:** Machine Learning Operations
- **Course Code:** `AI252TA`
- **Academic Semester:** Semester V

### Demonstrable MLOps Core Competencies
1. **Data Lifecycle Management:** Decoupled storage, versioning, and provenance via DVC.
2. **Reproducible Experimentation:** Controlled hyperparameter tracking and model metrics via MLflow.
3. **Engineering Rigor:** Automated linting (`ruff`), formatting (`black`), testing (`pytest`), and environment isolation.
4. **Production Architecture:** Microservice inference (`FastAPI`) inside standardized container images (`Docker`).
5. **Observability & Continuous Learning:** Automated drift surveillance (`Evidently`) and metric dashboards (`Prometheus`/`Grafana`).
6. **Governance & Responsible AI:** Detailed Model Cards, candidate data privacy enforcement, and evaluation fairness.

### United Nations Sustainable Development Goals
- **SDG 4 (Quality Education):** Provides students and job candidates with objective, automated, and accessible assessment of interview communication quality, closing access gaps to elite interview coaching.
- **SDG 8 (Decent Work & Economic Growth):** Equips job seekers with personalized feedback to identify weak knowledge areas, improving employability and economic mobility.

---

## Planned Viva & Live Demonstration Milestones

```text
┌─────────────────────────────────────────────────────────────────────────────────┐
│                          PROJECT DEMONSTRATION MATRIX                           │
├─────────┬──────────────────────────────────────────┬────────────────────────────┤
│ Phase   │ Demonstration Workflow                   │ Expected Artifacts         │
├─────────┼──────────────────────────────────────────┼────────────────────────────┤
│ Phase 1 │ Raw Data ➔ DVC Repro ➔ EDA ➔ MLflow Runs │ DVC DAG, MLflow UI Metrics, Phase 1 Report │
│ Phase 2 │ Model Registry ➔ FastAPI ➔ Docker ➔ CI/CD│ OpenAPI Docs, Docker Image │
│ Phase 3 │ Prod Simulation ➔ Drift Detection ➔ Train│ Evidently Drift Reports    │
└─────────┴──────────────────────────────────────────┴────────────────────────────┘
```

> [!IMPORTANT]
> The demonstration workflows above represent formal academic deliverables. Phase 1 is complete through test evaluation with artifacts in `reports/phase1/phase1_report.md`. Phase 2 is planned next.

---

## Data Privacy & Security Governance

1. **Zero Personally Identifiable Information (PII):** Candidate answers and question datasets must be fully scrubbed of names, personal identifiers, contact details, and proprietary organizational data.
2. **Secret Hygiene:** No API keys, database credentials, or environment secrets may ever be committed to Git. Local secrets are stored in `.env` (strictly enforced by `.gitignore`).
3. **Model & Data Integrity:** Large dataset files and model binaries are managed exclusively via DVC and MLflow artifacts, ensuring the Git repository remains lightweight and auditable.
4. **Fairness & Dialectal Neutrality:** Language models will be assessed for stylistic bias to ensure non-native phrasing is not unfairly penalized when technical content is correct.

---

## Quickstart & Local Setup

### 1. Prerequisites
- Python 3.11+
- Git & Git LFS
- Make (optional, for developer shortcut commands)

### 2. Clone Repository
>>>>>>> teammate/main
```bash
git clone https://github.com/Tejzraj/MLOps.git
cd MLOps

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt
```

If your local `.venv` is already configured, activate it instead of recreating it.

### 2. Run the automated tests

The tests use test fixtures and are intended to run without the real interview dataset.

```bash
python -m pytest tests/
```

### 3. Run code-quality checks

```bash
ruff check src/ tests/
black --check src/ tests/
git diff --check
```

### 4. Inspect the DVC pipeline

```bash
dvc dag
```

This displays the pipeline dependency graph. It does not prove that the pipeline has completed successfully on a real dataset.

### 5. Run the end-to-end pipeline

First place a **compatible, appropriately licensed and labelled** dataset at:

```text
data/raw/interview_data.csv
```

The file must satisfy the required schema in [`docs/dataset/DATASET_SPECIFICATION.md`](docs/dataset/DATASET_SPECIFICATION.md), including candidate answers and quality labels.

Then run:

```bash
dvc repro
```

Until that input exists, `dvc repro` is expected to stop at the data-loading stage. This is a missing-input condition, not a successful end-to-end reproduction.

### 6. Open MLflow

```bash
mlflow ui --port 5000
```

Then visit `http://localhost:5000`. Actual runs and metrics will be visible only after a pipeline execution logs them to the configured tracking store.

## Repository map

```text
MLOps/
├── configs/                 # Runtime and tracking configuration
├── data/
│   ├── raw/                  # Required source dataset (not included)
│   ├── interim/              # Loaded intermediate data
│   └── processed/            # Train / validation / test splits
├── docs/
│   ├── dataset/              # Schema, annotation rubric, source audit
│   ├── reproducibility/      # Reproduction notes
│   └── PROJECT_STATUS.md     # Current project status
├── models/                   # Generated vectorizer and model artifacts
├── notebooks/                # Exploratory analysis notebooks
├── reports/                  # Generated metrics and audit reports
├── src/
│   ├── data/                 # Loading, validation, preprocessing
│   ├── features/             # Feature construction
│   ├── models/               # Baseline training
│   ├── evaluation/           # Held-out evaluation
│   └── utils/                # Shared configuration and utilities
├── tests/                    # Automated test suite
├── dvc.yaml                  # DVC stage definitions
├── params.yaml               # Pipeline parameters
└── pyproject.toml             # Tool and test configuration
```

## Roadmap

- [x] Define the project structure, dataset schema, and quality rubric
- [x] Implement the data-processing, feature, training, and evaluation code
- [x] Add automated tests and define the DVC pipeline
- [ ] Acquire or curate a permitted, labelled candidate-response dataset
- [ ] Validate dataset quality, label consistency, and group splits
- [ ] Run the complete pipeline on real data and record actual metrics
- [ ] Compare baseline models and document error analysis
- [ ] Add an inference API and containerization
- [ ] Add CI/CD automation
- [ ] Add monitoring, drift analysis, and governance documentation

Progress should be updated only when a milestone has evidence. Unit tests validate code behaviour on test fixtures; they do not replace a real-data training and evaluation run.

## Responsible data use

- Use datasets whose licences and reuse permissions permit the intended use.
- Do not redistribute third-party materials without permission.
- Remove personal identifiers and confidential information from candidate responses.
- Record dataset provenance and annotation methodology.
- Evaluate whether writing style, language fluency, or dialect may unfairly affect scores.
- Treat predicted quality as practice feedback, not as a definitive measure of a person's ability or employability.

## Academic context

- **Course:** AI252TA — Machine Learning Operations
- **Semester:** V
- **UN SDG 4:** Quality Education — supports accessible interview practice and learning.
- **UN SDG 8:** Decent Work and Economic Growth — aims to help candidates practise job-interview skills.

## Maintainer

Maintained by [Tejzraj](https://github.com/Tejzraj). See [`CONTRIBUTING.md`](CONTRIBUTING.md) for contribution guidance.
