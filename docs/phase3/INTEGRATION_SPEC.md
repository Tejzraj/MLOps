# MLOps Phase 3 – Common Team Integration Specification

**Repository:** https://github.com/likith1109/MLOps

**Purpose:** Establish common technical contracts for all three team members so that independent development and final integration happen smoothly.

This specification must be followed by all three team members and provided to Codex before individual implementation.

## 1. Existing System — Preserve and Extend

**Verified baseline:** commit `9d8078d26b138e1b75481821255a248a6716055f` serves B0 through a startup-only, single-worker loader. Phase 1 and Phase 2 have separate dependency environments. GHCR publishes source-only images after eligible main CI runs. This document defines future contracts. Private data and bundle access, W&B approvals and permissions, and dependency compatibility remain external prerequisites. Initial monitoring settings require empirical validation.

Retain the existing Phase 1 and Phase 2 implementations:

- DVC dataset and pipeline versioning.
- Existing Mohler ASAG dataset and grouped data splits.
- MLflow experiment tracking.
- W&B experiment tracking and Model Registry.
- Great Expectations data validation.
- Frozen B0 Random Forest model.
- FastAPI inference backend.
- Interview Preparation Streamlit website.
- Docker configuration.
- GitHub Actions CI/CD.
- GHCR container registry.
- Existing automated tests.

Do not rewrite working components unnecessarily.

Follow the existing AGENTS.md instructions throughout development.

## 2. Team Ownership

| Component | Owner |
|---|---|
| Model training and evaluation | Person 1 |
| W&B experiments and Model Registry | Person 1 |
| Model runtime and version management | Person 1 |
| Model promotion and rollback | Person 1 |
| Model governance and audit logging | Person 1 |
| Prediction logging | Person 2 |
| Drift detection and induction | Person 2 |
| Performance monitoring | Person 2 |
| Prometheus and Grafana | Person 2 |
| Interview Preparation website | Person 2 |
| Separate MLOps dashboard | Person 3 |
| Docker and Docker Compose | Person 3 |
| CI/CD and GHCR | Person 3 |
| Final system integration | Person 3, supported by Persons 1 and 2 |
| Component testing | Respective owner |
| End-to-end testing | All three |

## 3. Git Branching Strategy

All three members must start development from the same agreed and verified repository commit.

Branches:

- Person 1: `phase-3-model-governance`
- Person 2: `phase-3-monitoring`
- Person 3: `phase-3-dashboard-devops`
- Shared integration branch: `phase-3-integration`

One person should create and push the integration branch.

Create the integration branch from `9d8078d26b138e1b75481821255a248a6716055f` after verifying the remote. Person 2 can bring ongoing website work into their individual branch through a coordinated merge or PR. After the approved integration push, each teammate runs `git fetch origin`, verifies `git rev-parse origin/phase-3-integration` against the shared integration SHA, then runs `git switch -c <individual-branch> <shared-integration-sha>` using the branch names above.

Do not overwrite or discard existing uncommitted work.

Raise PRs into phase-3-integration rather than directly into main.

Merge incrementally as components become available.

## 4. Final Architecture

The system will contain:

1. Interview Preparation website — Streamlit.
2. Separate MLOps administration dashboard — Streamlit.
3. Shared FastAPI backend.
4. W&B Model Registry and experiment dashboard.
5. SQLite prediction and governance storage.
6. Evidently AI drift-detection subsystem.
7. Prometheus metrics collection.
8. Grafana monitoring dashboard.

Both Streamlit applications must communicate with the same FastAPI backend.

Neither Streamlit application should independently load, train or maintain a separate copy of the active model.

Model switching, rollback and drift induction must only be accessible through authorized administrative operations.

## 5. Service Names, Ports and URLs

Retain existing backend and frontend service names and ports.

| Service | Docker service name | Host port | Container port |
|---|---|---:|---:|
| FastAPI | backend | 8000 | 8000 |
| Interview Preparation website | frontend | 8501 | 8501 |
| MLOps dashboard | mlops-dashboard | 8502 | 8502 |
| Prometheus | prometheus | 9090 | 9090 |
| Grafana | grafana | 3000 | 3000 |

Local browser URLs:

- Interview Preparation: http://localhost:8501
- MLOps dashboard: http://localhost:8502
- FastAPI Swagger: http://localhost:8000/docs
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3000

Docker networking:

- Both Streamlit applications: http://backend:8000
- Prometheus scrape endpoint: http://backend:8000/metrics
- Grafana Prometheus data source: http://prometheus:9090

Use configurable URLs rather than hardcoding localhost inside containers.

Retain the existing localhost-only host bindings for the local demonstration. Public deployment, if required, must have appropriate authentication and network security.

Evidently AI can run as a Python monitoring component within the backend process for the initial implementation. A separate monitoring service is not mandatory.

## 6. Model Version Identifiers

Use three separate concepts consistently.

| Identifier | Meaning |
|---|---|
| model_version | Application-level immutable model bundle version |
| registry_artifact | Exact W&B artifact reference including its immutable version |
| configuration_id | Identifier of the specific model-training configuration |

Proposed versions:

| model_version | configuration_id | Description |
|---|---|---|
| 1.0.0 | B0 | Existing frozen Random Forest |
| 2.0.0 | P3-C1 | First new trained model candidate |
| 3.0.0 | P3-C2 | Second new trained candidate, if implemented |

The new candidate algorithms will be determined by Person 1's experiments.

The existing W&B Registry reference is:

`aroramahek21-r-v-c-e-org/wandb-registry-model/interview-answer-quality:v0`

Existing release alias, treated as write-once by team convention:

`bundle-v1.0.0`

For new models, record the actual W&B artifact version assigned by W&B. Do not assume that application version 2.0.0 necessarily corresponds to registry version v1.

Use the following approved moving alias names where supported, subject to operation-specific authorization:

- candidate
- production

Maintain a write-once release alias for each model bundle, such as bundle-v2.0.0.

Do not use latest as the authoritative deployment identifier.

The active backend model is the authoritative source for which model actually served a prediction.

The initial active model is B0 1.0.0 until an approved candidate is promoted.

## 7. Model Bundle and Runtime Contract

Person 1 must preserve compatibility with the existing frozen B0 bundle.

All new models must expose a common inference interface supporting:

- question
- reference_answer
- candidate_answer

All models must return one of the existing four quality classes.

Model metadata must include:

- model_version.
- configuration_id.
- Exact registry artifact reference.
- Manifest SHA-256.
- Algorithm.
- Feature/preprocessing version.
- Supported quality classes.
- Evaluation metrics and evaluation-data identifiers.
- Model limitations.
- Whether the question is used as a feature.
- Approval status.

Use version-specific adapters if new models require different preprocessing or inference implementations.

Do not modify the original frozen B0 files or weaken the existing integrity checks.

The existing model loader checks module identities and source-code hashes. Ensure that different model versions cannot accidentally load incompatible modules under the same Python namespace.

If necessary, use separately namespaced adapters or isolated model runtimes.

Do not deserialize untrusted Joblib or pickle artifacts.

Serialize model-management operations. Verify trusted catalog identity, exact artifact version and digest when applicable, manifest SHA-256, files, compatibility and approval. Load and smoke-test the candidate while continuing to serve the current runtime. Under the management lock, recheck the expected active version and eligibility, then commit active version, previous version, activation timestamp, audit entry and Registry intent together in one governance SQLite transaction. Hold the publication lock across commit and the in-memory runtime pointer swap. Existing snapshots remain valid through inference and telemetry attribution.

Use one inference worker. Confirm B0 compatibility first and isolate incompatible adapters or runtimes only where necessary. Failed verification, loading or transaction leaves the current runtime in service. Record failed operations separately when storage is available and emit a sanitized operational error otherwise. On restart load the last committed version. If it is missing or corrupt, enter degraded mode, expose the committed target separately and require explicit recovery. Use trusted B0 for an uninitialized store. An unreadable governance store is a degraded condition. Keep frozen B0 unchanged.

## 8. Existing API Contracts — DO NOT BREAK

### POST /predict

Owner: Person 1.

Consumers: Person 2's Interview Preparation website and the monitoring inference workflow.

Request:

```json
{
  "question": "What is a stack?",
  "reference_answer": "A stack is a LIFO data structure.",
  "candidate_answer": "A stack follows last in first out."
}
```

Response:

```json
{
  "predicted_quality": "Excellent",
  "model_version": "1.0.0"
}
```

The prediction above is illustrative, not an actual model result.

Important:

- Preserve the existing three required string inputs.
- Reject empty and invalid inputs.
- Preserve existing error-response behaviour.
- Do not introduce required extra request fields.
- Preserve predicted_quality and model_version exactly.
- Model version must come from the runtime that generated the prediction, not a static configuration value.
- Do not invent confidence scores, feedback or numerical grades.

Optional request correlation can use an X-Request-ID response header without changing the existing response body.

### GET /health

Preserve existing response:

```json
{
  "status": "ok",
  "model_ready": true
}
```

The backend being alive does not necessarily mean a model is available.

### GET /model/info

Preserve existing response structure:

```json
{
  "model_version": "1.0.0",
  "supported_classes": [
    "Poor",
    "Needs Improvement",
    "Good",
    "Excellent"
  ],
  "question_used_as_feature": false,
  "limitations": []
}
```

The empty limitations array above is a schema illustration. The actual reviewed limitations must be retained and returned.

For new versions, all metadata must reflect the active model.

## 9. New Model Management APIs

Owner: Person 1.

Consumer: Person 3's MLOps dashboard.

### GET /models

Purpose: List registered/local model versions and their approval and availability status.

Response structure:

```json
{
  "models": [
    {
      "model_version": "1.0.0",
      "configuration_id": "B0",
      "algorithm": "RandomForestClassifier",
      "registry_artifact": "immutable W&B reference",
      "approval_status": "approved",
      "available_locally": true,
      "is_active": true
    }
  ]
}
```

Approval status enumeration:

- candidate
- approved
- rejected

Deployment status is represented separately by is_active.

A model can be registered without being approved or available locally.

### GET /models/active

```json
{
  "model_version": "1.0.0",
  "configuration_id": "B0",
  "previous_model_version": null,
  "persisted_target_version": null,
  "activated_at": null,
  "model_ready": true,
  "registry_sync_status": "not_configured"
}
```

previous_model_version and activated_at must reflect persisted real state when available.

### GET /models/evaluation

Returns the stored evaluation summaries of all model versions.

Optional query parameter: model_version.

Each evaluation summary should include:

- model_version.
- evaluation_split.
- dataset/split identifier.
- accuracy.
- macro_f1.
- weighted_f1.
- balanced_accuracy.
- per_class_metrics.
- confusion_matrix.
- wandb_run_url.

Metrics must be represented as decimals between 0 and 1.

Confusion-matrix order must be Poor, Needs Improvement, Good, Excellent, with rows representing actual labels and columns representing predicted labels.

Unavailable metrics must be null, not fabricated or zero-filled.

### POST /models/promote

Purpose: Activate an eligible approved model.

Request:

```json
{
  "model_version": "2.0.0",
  "reason": "Approved after evaluation and compatibility testing",
  "expected_active_version": "1.0.0"
}
```

expected_active_version prevents accidentally overwriting a concurrent model-management change.

Response structure:

```json
{
  "status": "success",
  "previous_model_version": "1.0.0",
  "active_model_version": "2.0.0",
  "audit_id": "generated-event-id",
  "registry_sync_status": "synced"
}
```

The above is an example of a successful operation, not an implemented result.

Reject unapproved, unavailable or invalid model versions.

Person 1 may implement approval through a reviewed model-release catalog and evaluation gate rather than adding unnecessary approval UI functionality.

### POST /models/rollback

Purpose: Restore the previous approved version.

Request:

```json
{
  "reason": "Rollback demonstration",
  "expected_active_version": "2.0.0"
}
```

Response structure:

```json
{
  "status": "success",
  "previous_model_version": "2.0.0",
  "active_model_version": "1.0.0",
  "audit_id": "generated-event-id",
  "registry_sync_status": "synced"
}
```

Rollback must use the validated model-management process, not an arbitrary file path supplied by the client.

If there is no eligible previous version, return an explicit failure without changing the active model.

### GET /governance/audit

Returns model approval, promotion, rollback and failed-operation records.

Optional query parameters:

- limit
- offset
- model_version
- action

Return newest records first.

### Complete management response fields

JSON objects use the fields shown in examples. Fields are required in responses unless described as query or request options. Versions and identifiers are strings, timestamps use UTC RFC 3339, booleans are JSON booleans, counts are nonnegative integers, and class strings use section 21. Requests reject unknown fields. A model catalog entry uses a nullable registry_artifact if private/local only. Catalog entries are ordered by numeric version ascending. Endpoint bodies may be omitted only on GET.

- `GET /models/active` returns 200 even when degraded. model_version and configuration_id identify the serving runtime and are null when unavailable. persisted_target_version identifies the committed version or null for an uninitialized or unreadable store. previous_model_version and activated_at are nullable persisted metadata. model_ready is true exactly when a runtime is serving. Registry sync uses section 22.
- `POST /models/promote` requires model_version, reason and expected_active_version. Rollback requires reason and expected_active_version. Reason is a trimmed nonempty string of at most 500 characters. expected_active_version is a nullable string and compares with the serving version under the management lock. Use null for explicit recovery when no runtime is serving. In recovery, rollback targets the eligible committed predecessor. Unknown target is 404. Stale precondition, current target, ineligible target or missing predecessor is 409. Known unavailable bundle or unavailable governance store is 503. Successful responses use the fields shown above with nullable previous_model_version, a nonnull active_model_version and audit_id.
- `GET /models/evaluation?model_version=1.0.0` returns `{"items":[]}` when no summaries are available for a known version. Unknown versions return 404. An illustrative summary is `{"model_version":"1.0.0","evaluation_split":"test","dataset_split_id":"example-reused-benchmark","accuracy":null,"macro_f1":null,"weighted_f1":null,"balanced_accuracy":null,"per_class_metrics":null,"confusion_matrix":null,"wandb_run_url":null}`. Split and dataset identifiers are nonempty strings. Rates are nullable ratios. per_class_metrics is null or an array in class order of `{"quality_class":"Poor","precision":null,"recall":null,"f1":null,"support":null}` objects with nullable rates and support counts. confusion_matrix is null or a 4-by-4 array of counts in the stated order. wandb_run_url is a nullable URL string.
- `GET /governance/audit?limit=50&offset=0` uses the section 17 page envelope. An illustrative item is `{"audit_id":"event-id","timestamp":"2026-11-30T00:00:00Z","action":"promotion","actor":"dashboard-service","previous_model_version":"1.0.0","requested_model_version":"2.0.0","resulting_model_version":"1.0.0","reason":"Reviewed release","outcome":"failure","error_code":"model_not_approved","registry_sync_status":"not_configured"}`. Version fields, reason and error_code are nullable. action and outcome use section 15. The model_version filter matches any of the three version fields. Registry sync on the audit record reflects the state at event creation. Audit storage failures return 503 for audit reads.

## 10. Shared Prediction Logging Contract

Owner: Person 2.

Person 1 integrates the agreed logging interface with the inference runtime.

Prediction logging must happen in the backend rather than the Interview Preparation website.

Use the following shared metadata schema.

| Field | Type | Meaning |
|---|---|---|
| prediction_id | string | UUID identifying the prediction/request |
| timestamp | string | UTC ISO 8601 timestamp |
| model_version | string or null | Actual model used, null if unavailable |
| predicted_quality | string or null | Predicted class |
| latency_ms | float | Inference duration in milliseconds |
| candidate_word_count | integer or null | Candidate-answer word count |
| candidate_char_count | integer or null | Candidate-answer character count |
| reference_word_count | integer or null | Reference-answer word count |
| reference_char_count | integer or null | Reference-answer character count |
| lexical_similarity | float or null | Model-independent lexical similarity |
| lexical_oov_ratio | float or null | Out-of-vocabulary ratio relative to fixed reference vocabulary |
| feature_schema_version | string | Monitoring feature definition version |
| source | string | user, simulation_normal or simulation_drift |
| scenario | string or null | Drift scenario identifier |
| batch_id | string or null | Monitoring batch identifier |
| ground_truth | string or null | Valid human-derived label, when available |
| status | string | success or error |
| error_code | string or null | Sanitized failure category |

Use feature_schema_version `1.0.0` initially.

Do not store raw answers, raw questions, credentials or personal information.

Person 2 is responsible for implementing the logging functions and SQLite schema.

Person 1 is responsible for ensuring that the actual prediction result and runtime metadata are passed consistently to the logging component.

Proposed shared interface:

```python
record_prediction(event: PredictionEvent) -> None
```

Person 2 should expose this through a separate monitoring module.

Both regular and simulated inference must use the same prediction execution and logging path.

Do not duplicate prediction logic in the monitoring subsystem.

Simulation source and ground-truth metadata must be controlled internally by authorized monitoring operations, not trusted from arbitrary public prediction requests.

Measure latency with a monotonic timer.

Logging or monitoring failures should not crash successful user inference. Record operational logging failures and expose degraded monitoring status.

### Shared execution and retention

Person 1 passes `capture_runtime() -> RuntimeSnapshot | None` and `execute_prediction(payload: PredictionRequest, *, runtime: RuntimeSnapshot, context: PredictionContext) -> PredictionResponse` to Person 2's initialization. A snapshot contains the predictor and immutable serving metadata. PredictionContext contains source, scenario, batch_id and ground_truth with the event schema types. The public route builds a user context with the other fields null. Person 2 provides `extract_monitoring_features(candidate_answer: str, reference_answer: str) -> MonitoringFeatures` and `record_prediction(event: PredictionEvent) -> None`. MonitoringFeatures contains the six nullable features and schema version. The shared execution path assembles the event and assigns a server UUID.

Invalid body, preprocessing rejection and unavailable runtime increment the operational error counter only. An inference failure after preprocessing and snapshot capture increments the error counter and writes one error row with the captured version and null prediction. Successful inference writes one success row. Feature extraction failures use null features and degrade monitoring readiness. Write failures increment the logging-error counter. Measure inference using a monotonic clock, excluding telemetry work.

Limit logs to administrators. The initial configurable row retention is 30 days using UTC event timestamps, including row-level backups and exports. Maintain separate audit and historical assessment retention. No raw text, credentials, or user identifiers are persisted. Keep reference artifacts private and review aggregate exports before publication.

## 11. Agreed Monitoring Feature Definitions

To ensure comparability across model versions, use model-independent input features for primary data drift monitoring.

Initial features:

1. candidate_word_count
2. candidate_char_count
3. reference_word_count
4. reference_char_count
5. lexical_similarity
6. lexical_oov_ratio

Person 2 must implement the same feature extraction function for both reference and incoming data.

Schema 1.0.0 normalizes with Unicode NFKC, then casefolds, collapses runs of Unicode whitespace to one ASCII space, and strips leading and trailing whitespace. Retain HTML and punctuation in normalized text. Word tokens are matches of Python Unicode regex `[^\W_]+`. Count tokens with repetitions. Count Unicode code points in normalized text, including spaces and punctuation.

Lexical similarity is token-set intersection size divided by union size, null for an empty union. OOV is the number of candidate tokens absent from the vocabulary divided by candidate token count, including repeats. Use the union of normalized candidate and reference tokens from the versioned training partition; record dataset ID and vocabulary digest. OOV is null if the candidate token list is empty or vocabulary unavailable. Empty text yields zero counts. Missing or invalid text yields null counts and null derived features depending on it. Drop nulls per feature and report valid support. Require sufficient support before declaring drift.

Do not confuse the monitoring lexical_similarity feature with the actual model's internal cosine-similarity feature.

Use the same fixed vocabulary, tokenizer and normalization rules throughout comparable monitoring windows.

If feature definitions change, increment the monitoring feature schema version and regenerate the reference baseline.

Model-specific feature drift can be added separately, using appropriate version-specific baselines.

Person 1 must provide feature and preprocessing documentation.

Person 2 owns the monitoring feature extraction implementation.

## 12. Drift Reference and Monitoring Strategy

### Reference data

Use the existing versioned training dataset as the initial source of reference input features. Keep the cohort fixed across model versions and identify it by dataset revision, split and deterministic selection configuration.

Preserve question-level grouping and dataset provenance.

Do not modify the frozen train, validation and test splits.

For prediction drift, calculate reference prediction distributions separately for each deployed model version using the same documented reference cohort.

Record the reference dataset identifier and cohort selection details.

### Monitoring windows

Proposed initial settings for the demonstration:

- Minimum sample size: 30 valid predictions.
- Rolling monitoring window: 100 predictions.
- Monitoring interval: 30 seconds.
- Normal simulation batch: 100 predictions.
- Drift simulation batch: 100 predictions.
- Random seed: 42.
- Grafana refresh interval: 5 seconds.
- Prometheus scrape interval: 5 seconds.

These are starting configuration values, not experimentally validated drift thresholds.

Person 2 must validate them with normal and deliberately drifted batches and document any necessary adjustments.

All configurable values must be stored in shared Phase 3 configuration rather than hardcoded.

Group monitoring windows by model version, traffic source and monitoring feature schema version.

Exclude simulation traffic from actual-user monitoring windows by default.

Do not mix predictions from different model versions into a single prediction-drift assessment.

When insufficient data exist, monitoring status must be insufficient_data rather than no_drift.

### Drift thresholds

Person 2 must document the Evidently statistical method and threshold used for each feature.

Use actual reference-vs-current comparisons.

Define overall drift status using an explicit, configurable fraction of drifted features.

Calibrate the thresholds against normal batches and induced-drift scenarios before finalizing.

Do not invent generic drift scores or threshold lines that are inconsistent with Evidently's statistical methods.

### Performance monitoring

Calculate model performance only for batches with valid ground-truth labels.

For modified synthetic answers, leave ground_truth as null unless valid labels have been obtained.

The existing test set has already been evaluated in earlier phases. Any repeated test evaluation must be described as a reused benchmark, not a new independent test.

## 13. Monitoring APIs

Owner: Person 2.

Consumer: Person 3's MLOps dashboard.

### GET /monitoring/predictions

Returns privacy-safe prediction records.

Supported query parameters:

- limit — default 50, maximum 200.
- offset — default 0.
- model_version.
- predicted_quality.
- source.
- start_time.
- end_time.

Response:

```json
{
  "items": [],
  "total": 0,
  "limit": 50,
  "offset": 0
}
```

The items array contains records matching the shared prediction logging schema.

### POST /monitoring/run-normal

Runs a reproducible baseline-like inference batch.

Request:

```json
{
  "batch_size": 100,
  "seed": 42
}
```

### POST /monitoring/induce-drift

Request:

```json
{
  "scenario": "unrelated_answers",
  "batch_size": 100,
  "seed": 42
}
```

Supported scenario identifiers:

- short_answers
- long_answers
- unrelated_answers
- vocabulary_shift
- quality_distribution_shift

The quality_distribution_shift scenario may use explicitly selected labeled examples where appropriate.

Both batch-operation endpoints return:

```json
{
  "run_id": "generated-run-id",
  "status": "queued",
  "model_version": "1.0.0"
}
```

Return HTTP 202 for accepted asynchronous jobs. Examples throughout sections 9 and 13 illustrate wire formats.

Person 2 implements background execution so the Streamlit dashboard does not have to wait for an entire monitoring batch within one HTTP request.

Pin each simulation run to the active runtime when the job is accepted and record that version. Do not mix different versions in one batch.

Bound batch sizes and concurrent jobs.

### GET /monitoring/runs/{run_id}

Returns simulation progress and results.

```json
{
  "run_id": "generated-run-id",
  "status": "running",
  "processed": 40,
  "total": 100,
  "model_version": "1.0.0",
  "result_id": null,
  "error_code": null
}
```

Run status enumeration:

- queued
- running
- completed
- failed

Progress values must be derived from real processing.

### GET /monitoring/status

Optional query parameters:

- model_version
- source

Response structure:

```json
{
  "model_version": "1.0.0",
  "data_drift_status": "insufficient_data",
  "prediction_drift_status": "insufficient_data",
  "drifted_feature_count": null,
  "total_monitored_features": 6,
  "drifted_feature_share": null,
  "sample_size": 0,
  "reference_dataset_id": "configured-reference-id",
  "feature_schema_version": "1.0.0",
  "last_checked_at": null,
  "features": [],
  "performance": {
    "labeled_sample_count": 0,
    "accuracy": null,
    "macro_f1": null,
    "per_class_recall": null
  }
}
```

Drift status enumeration:

- no_drift
- drift_detected
- insufficient_data
- unavailable

Each feature-level result must contain:

- name.
- statistical_method.
- score.
- threshold.
- drift_detected.

Do not compare scores from different statistical methods as though they have identical interpretations.

### GET /monitoring/history

Returns timestamped monitoring assessments.

Supports model_version, source, limit and offset.

Each assessment must include the model version, reference identifier, scenario, feature schema version, sample size and monitoring window.

### POST /monitoring/reset

Purpose: Start a new simulation monitoring window for both simulation sources. Serialize reset with job acceptance and return 409 simulation_busy while any job is queued or running. Keep existing prediction records and historical assessments. Cancellation is outside scope.

It must not delete real production prediction logs or historical drift evidence.

Recovery should subsequently be demonstrated by processing a normal batch and recalculating drift.

### GET /metrics

Prometheus-compatible plaintext metrics endpoint.

Person 2 owns its implementation and metric definitions.

Person 3 uses the agreed service name and scrape configuration.

### Complete monitoring response fields

- The predictions list uses the section 10 event fields and section 17 page envelope, ordered newest first with an ID tie-breaker. Time filters are inclusive start and exclusive end UTC RFC 3339. Version, class and source filters match exactly.
- Both simulation requests require batch_size (positive integer within the configured maximum) and seed (integer in 0 through 4294967295). Drift additionally requires a listed scenario string. The 202 response and run response use the fields shown above. processed and total are counts, result_id is null until an assessment exists, and error_code is nullable and required on failed runs. Persist run state and mark interrupted queued/running jobs failed with `interrupted` after restart. No model returns 503 and capacity exhaustion returns 429. Unknown run returns 404.
- Status defaults to the serving version and user source. An explicit unknown model version returns 404. The example above includes all top-level status fields. In degraded mode set unavailable drift statuses for missing dependencies, with null statistics that cannot be calculated. model_version, reference_dataset_id and last_checked_at may be null. feature_schema_version is the requested partition's active schema. Each feature object has `{"name":"lexical_similarity","statistical_method":null,"score":null,"threshold":null,"drift_detected":null}` with nullable method string, numeric values and boolean. Performance counts labeled observations, uses nullable ratios for accuracy and macro_f1, and uses null or a map from all four canonical classes to nullable recall ratios for per_class_recall.
- `GET /monitoring/history?model_version=1.0.0&source=simulation_drift&limit=50&offset=0` uses the same page envelope. Each item is the complete status object plus `{"result_id":"assessment-id","source":"simulation_drift","scenario":"short_answers","window":{"start_time":"2026-11-30T00:00:00Z","end_time":"2026-11-30T00:00:30Z","max_predictions":100}}`. Scenario and empty-window timestamps are nullable. History is newest first with an ID tie-breaker.
- `POST /monitoring/reset` accepts an empty JSON object or no body, returns 200 with `{"status":"reset","reset_at":"2026-11-30T00:00:00Z"}`, and establishes a new simulation window boundary without deleting retained evidence. `GET /metrics` has no body or query and returns the section 14 Prometheus exposition.

## 14. Prometheus Metrics Contract

Use the following metric names and types.

| Metric | Type |
|---|---|
| interview_predictions_total | Counter |
| interview_prediction_errors_total | Counter |
| interview_inference_duration_seconds | Histogram |
| interview_data_drift_detected | Gauge |
| interview_prediction_drift_detected | Gauge |
| interview_drifted_feature_share | Gauge |
| interview_drifted_features | Gauge |
| interview_monitoring_sample_size | Gauge |
| interview_feature_drift_detected | Gauge |
| interview_feature_drift_score | Gauge |
| interview_model_accuracy | Gauge |
| interview_model_macro_f1 | Gauge |
| interview_model_class_recall | Gauge |
| interview_monitoring_last_run_timestamp_seconds | Gauge |
| interview_active_model | Gauge |
| interview_prediction_logging_errors_total | Counter |
| interview_monitoring_ready | Gauge |

Never use request IDs, timestamps, answer text or user identifiers as Prometheus labels.

Prometheus metrics use seconds for inference latency. SQLite and the administrative API expose latency_ms.

For drifted_feature_share, use a ratio between 0 and 1.

For drift detection gauges, use 1 for detected and 0 for not detected, but expose readiness separately so insufficient-data conditions are not interpreted as confirmed absence of drift.

Unavailable metrics must not be represented as valid zero measurements.

The active-model gauge must indicate exactly one active version when a model is ready.

Person 2 must provide Grafana dashboard JSON and Prometheus scrape/alert configuration.

Person 3 provision these configurations through Docker.

### Metric labels and units

Use these exact label sets.

| Series | Labels | Unit |
|---|---|---|
| interview_predictions_total | model_version, predicted_quality, source | Successful predictions |
| interview_prediction_errors_total | model_version, source | Rejected or failed attempts |
| interview_inference_duration_seconds | model_version, source | Seconds |
| interview_data_drift_detected, interview_prediction_drift_detected | model_version, source | Boolean gauge |
| interview_drifted_feature_share | model_version, source | Ratio |
| interview_drifted_features, interview_monitoring_sample_size | model_version, source | Count |
| interview_feature_drift_detected, interview_feature_drift_score | model_version, source, feature | Boolean or method-specific unit |
| interview_model_accuracy, interview_model_macro_f1 | model_version, source | Ratio |
| interview_model_class_recall | model_version, source, quality_class | Ratio |
| interview_monitoring_last_run_timestamp_seconds | model_version, source | Unix epoch seconds |
| interview_active_model | model_version | Boolean gauge |
| interview_prediction_logging_errors_total | model_version, source | Failed writes |
| interview_monitoring_ready | None | Boolean gauge |

Use `unavailable` as the model_version label on errors without a captured runtime. Export only active feature-schema statistics for each version/source pair and remove stale gauges on schema changes. Omit unavailable measurements, including unknown drift flags and unavailable performance. Emit monitoring_ready as zero for degraded telemetry and one when operational. Insufficient data is represented independently by omitted drift gauges and the status API. Emit active_model as one for the serving version and remove the prior series on swap. Emit no active_model series in degraded mode.

## 15. Governance and Audit Contract

Person 1 owns model-management audit records.

Proposed fields:

| Field | Meaning |
|---|---|
| audit_id | Unique event identifier |
| timestamp | UTC timestamp |
| action | approval, promotion, rollback or rejection |
| actor | Authenticated administrator identifier or configured service identity |
| previous_model_version | Previous active version |
| requested_model_version | Requested version |
| resulting_model_version | Actual version after operation |
| reason | Sanitized administrative justification |
| outcome | success or failure |
| error_code | Sanitized failure category |
| registry_sync_status | W&B synchronization status |

Audit records must not contain administrator tokens, credentials, absolute private paths or raw answers.

Define model acceptance criteria before training additional candidates.

Use macro-F1 as the main model-selection criterion, alongside Good-class recall, compatibility, integrity and regression checks.

Additional promotion thresholds must be documented before inspecting final benchmark results.

Person 2 supplies drift thresholds, monitoring frequency, privacy and escalation policies.

Person 3 displays governance documentation and actual audit evidence.

Automatic retraining and automatic model promotion are outside the mandatory Phase 3 scope.

## 16. Administrative Authentication

Use a shared server-side administrator token for the initial local demonstration. Require a separate dashboard access token at the server-side gate before rendering controls or making administrative API requests. Fail closed when either relevant secret is absent. Dashboard and backend credentials are provisioned through environment secrets.

Environment variable:

`MLOPS_ADMIN_TOKEN`

HTTP header:

`Authorization: Bearer <token>`

Administrative operations must be authenticated by FastAPI.

Protect:

- GET /models and all /models/* subroutes
- /governance/*
- /monitoring/*

The MLOps dashboard must restrict its administrator interface and send the token server-side.

Do not expose the token to browser-side JavaScript or commit it to Git.

The Interview Preparation website must not receive the administrator token.

The normal /predict, /health and /model/info endpoints retain their existing intended access behaviour.

Prometheus /metrics access must be restricted to the trusted monitoring network or suitably protected.

Grafana must not use anonymous public administrator access.

This token-based approach is intended for our local academic demonstration. A public production deployment would require stronger identity and access-management controls.

## 17. HTTP Error Convention

Preserve existing Phase 2 endpoint errors.

For new endpoints, use:

| HTTP status | Meaning |
|---|---|
| 200 | Successful request |
| 202 | Monitoring job accepted |
| 401 | Missing or invalid authentication |
| 403 | Operation forbidden |
| 404 | Unknown version, job or resource |
| 409 | Incompatible state, unapproved model or conflicting operation |
| 422 | Invalid request payload |
| 429 | Too many monitoring jobs or requests |
| 500 | Internal execution failure |
| 503 | Required model/service unavailable |

New operational error structure:

```json
{
  "detail": {
    "code": "model_not_approved",
    "message": "The requested model is not approved for activation."
  }
}
```

Do not include raw exception traces, secrets, filesystem paths or input answers in API responses.

The dashboard must display meaningful error messages and must not report success when an operation failed.

### Shared encoding

Paginated responses use `{"items":[],"total":0,"limit":50,"offset":0}`. total counts matching rows before paging. limit is an integer from 1 through 200 with default 50, and offset is a nonnegative integer with default 0. Invalid queries and bodies on new endpoints return 422 with `{"detail":{"code":"invalid_request","message":"Request validation failed."}}`. Preserve the Phase 2 endpoint-specific validation behavior. New operational errors always use detail.code and detail.message strings. Use `authentication_required` (401, with Bearer challenge), `forbidden` (403), `not_found` (404), `state_conflict` or a specific conflict code (409), `job_capacity_exceeded` (429), `internal_error` (500), and `service_unavailable` (503). For example reset during a run returns `{"detail":{"code":"simulation_busy","message":"A simulation job is queued or running."}}` with HTTP 409. Sanitize all messages.

## 18. Persistent Storage and Environment Variables

Use separate storage ownership for model state and monitoring data to minimize database conflicts.

Proposed runtime directories inside the backend container:

```text
/runtime/
  models/
  governance/governance.sqlite3
  monitoring/predictions.sqlite3
  monitoring/references/

```

Model bundles should be mounted read-only where feasible.

Active state, audit and Registry retry intent share governance.sqlite3. Governance and monitoring directories require writable persistent storage for SQLite files and sidecars.

Person 3 configures storage permissions for the backend container's non-root user.

Person 1 must implement safe active-state persistence, including recovery after restart.

Person 2 must ensure prediction and monitoring records persist across restarts.

Grafana and Prometheus require their own persistent volumes.

### Environment variables

| Variable | Purpose |
|---|---|
| INTERVIEW_MODEL_BUNDLE | Existing Phase 2 fallback bundle path |
| INTERVIEW_MODEL_CATALOG | Trusted version catalog path |
| MLOPS_GOVERNANCE_DB | Shared governance SQLite path |
| MLOPS_ADMIN_SERVICE_ID | Audit service identity |
| MLOPS_DASHBOARD_ACCESS_TOKEN | Separate server-side dashboard access credential |
| MLOPS_MONITORING_DB | Prediction/monitoring database path |
| MLOPS_REFERENCE_DIR | Monitoring reference-data directory |
| MLOPS_ADMIN_TOKEN | Administrative API authentication |
| BACKEND_URL | Shared API URL for Streamlit applications |
| BACKEND_TIMEOUT_SECONDS | API request timeout |
| FRONTEND_MODE | Existing frontend operating-mode setting |
| WANDB_API_KEY | Secret for authorized Registry operations |
| WANDB_BASE_URL | Proposed Phase 3 override of the configured W&B host |
| WANDB_ENTITY | Authorized W&B entity |
| WANDB_PROJECT | Existing W&B experiment project |
| WANDB_REGISTRY_MODEL | Registry model collection reference |
| WANDB_DASHBOARD_URL | Link to W&B experiments |
| GRAFANA_URL | Browser-accessible Grafana URL |
| GF_SECURITY_ADMIN_PASSWORD | Grafana administrator password |

Retain existing COMPOSE_MODEL_BUNDLE, COMPOSE_BACKEND_UID, COMPOSE_BACKEND_GID and related Compose configuration where required for compatibility.

Person 3 maintains a shared .env.example containing placeholders, never real credentials.

The system should support a local demonstration using pre-verified model bundles without requiring a W&B download for every prediction.

If Registry synchronization is unavailable, clearly report the synchronization status. Do not falsely claim that a local model change is reflected in W&B.

## 19. Proposed Directory Ownership

Retain existing project directories.

```text
MLOps/
├── src/
│   ├── api/
│   │   ├── app.py
│   │   ├── model_runtime.py
│   │   ├── model_routes.py
│   │   └── monitoring_routes.py
│   ├── inference/
│   ├── models/
│   │   └── phase3/
│   ├── governance/
│   └── monitoring/
├── frontend/
├── mlops_dashboard/
├── monitoring/
│   ├── prometheus/
│   └── grafana/
├── configs/
├── docs/
│   └── phase3/
├── reports/
│   └── phase3/
├── tests/
├── compose.yaml
├── compose.ghcr.yaml
├── params.yaml
└── .github/
    └── workflows/
```

Ownership:

- Existing src/api/model_runtime.py and new model-management routes — Person 1.
- New src/models/phase3/ — Person 1.
- New src/governance/ — Person 1.
- New src/monitoring/ and monitoring routes — Person 2.
- monitoring/prometheus/ and monitoring/grafana/ — Person 2.
- frontend/ application code — Person 2.
- mlops_dashboard/ — Person 3.
- Dockerfiles, Compose and GitHub Actions — Person 3.
- Shared API application wiring — Person 1, coordinating with Persons 2 and 3.

Person 1 owns the final changes to src/api/app.py to avoid simultaneous incompatible modifications.

Person 2 develops monitoring routes and exposes the logging/monitoring initialization interfaces separately.

Person 3 coordinates integration through PRs.

## 20. Dependencies and Configuration Management

Use Python 3.11 for all Phase 3 components.

Preserve the frozen Phase 2 inference dependency requirements until compatibility has been verified.

Suggested new dependency files:

- requirements-phase3-models.txt — Person 1.
- requirements-phase3-monitoring.txt — Person 2.
- mlops_dashboard/requirements.txt — Person 3.

Person 2 continues maintaining the Interview Preparation frontend's application dependencies.

Person 3 consolidates compatible runtime dependencies into the final backend container build.

Do not blindly upgrade Scikit-learn, NumPy, Pandas, Joblib, FastAPI or Pydantic.

Evidently and any new model-training libraries may introduce dependency conflicts with the existing frozen inference environment.

Validate compatibility before finalizing the combined environment.

If incompatible dependencies are unavoidable, introduce an isolated monitoring or model runtime instead of breaking B0.

Use params.yaml for all hyperparameters, paths, monitoring settings and thresholds. Coordinate changes to params.yaml, DVC and shared constraints across owners.

Each person must document the exact installed package versions after testing.

## 21. Data and Class Conventions

Retain existing dataset columns:

- question_id
- question
- reference_answer
- candidate_answer
- score_grader1
- score_grader2
- score_avg
- quality_label

Class mapping:

| Numerical label | Quality class |
|---:|---|
| 0 | Poor |
| 1 | Needs Improvement |
| 2 | Good |
| 3 | Excellent |

Use exact capitalization and spacing throughout all APIs, databases and dashboards.

Continue using grouped splits by question_id.

Do not generate new ground-truth labels using an LLM.

Do not tune models on test data.

Do not overwrite existing Phase 1 and Phase 2 model artifacts or evaluation reports.

## 22. W&B Integration

Person 1 owns:

- New model training runs.
- Evaluation metrics and experiment comparisons.
- Artifact packaging.
- Registry versions and release aliases.
- Model approval status.
- Production alias synchronization.
- Model cards.

Person 3 must display links to the existing W&B dashboard and Registry rather than rebuilding experiment tracking.

Do not transfer raw prediction logs to W&B by default.

Person 2 may publish sanitized aggregate monitoring metrics to W&B if useful, but W&B is not the primary prediction-log database.

Phase 2 records a teammate Viewer invitation blocker. Use the verified private bundle handoff until Registry permissions are available. Require explicit approval and verify permissions before artifact publication or alias changes. Pin the exact artifact version, artifact digest and bundle manifest SHA-256. Local promotion and rollback complete independently of W&B.

Registry states are `not_configured` (no approved sync target), `pending` (durable authorized intent queued), `synced` (remote alias verified against intended immutable artifact), and `failed` (attempt failed verification or execution). Retry transient failures with configurable bounded backoff, resume persisted work on restart, and require operator correction for permissions or configuration errors. Serialize remote updates and intent changes and supersede stale intents. Local serving remains authoritative.

Retain the private, checksum-verified model bundle handoff as a fallback if Registry access is unavailable.

## 23. Mandatory Integration Handoffs

### Person 1 must provide Person 2

- Stable /predict request and response contract.
- Runtime model-version metadata.
- Model catalog and approved-version identifiers.
- Shared inference execution interface.
- Model preprocessing documentation.
- Reference data access instructions.
- Model-version change notification/interface.
- New model bundles for compatibility testing.

Person 2 can develop using B0 before new versions are available.

### Person 2 must provide Person 1

- PredictionEvent schema.
- record_prediction interface.
- Monitoring feature extraction interface.
- Monitoring initialization/shutdown requirements.
- Monitoring API router.
- Simulation inference requirements.
- Website compatibility requirements.
- Monitoring dependency requirements.

Person 1 integrates these hooks into the shared backend.

### Person 1 must provide Person 3

- Model-management endpoints and OpenAPI schema.
- Model catalog and evaluation summaries.
- Governance audit API.
- W&B experiment and Registry links.
- Model bundle retrieval instructions.
- Required runtime dependencies and environment variables.
- Model persistence and startup requirements.
- Actual test evidence.

### Person 2 must provide Person 3

- Monitoring endpoints and OpenAPI schema.
- Prediction-log and drift-result schemas.
- Grafana dashboard JSON.
- Prometheus configuration.
- Metrics definitions.
- Database and reference-data persistence requirements.
- Updated Interview Preparation website.
- Frontend dependencies, entry point and startup commands.
- Required environment variables.
- Actual test evidence.

### Person 3 must provide Persons 1 and 2

- Final Docker networking and service URLs.
- Shared environment variable conventions.
- Runtime volume paths and permissions.
- Dependency compatibility decisions.
- Administrative authentication configuration.
- CI/CD test commands.
- Startup instructions.
- Integration test failures and required fixes.

## 24. CI/CD and Testing

Preserve existing Phase 1 and Phase 2 tests.

New tests must cover:

Person 1:

- Model compatibility.
- Artifact integrity.
- Invalid version rejection.
- Unapproved model rejection.
- Safe model activation.
- Failed activation recovery.
- Correct active-version persistence.
- Rollback.
- Authentication.
- Accurate prediction-version attribution.

Person 2:

- Prediction logging.
- Logging privacy.
- Reference feature consistency.
- Normal monitoring.
- Induced drift.
- Insufficient-data handling.
- Version-specific prediction drift.
- Simulation isolation.
- Monitoring metrics.
- Website prediction and version-display compatibility.

Person 3:

- Administrative dashboard API integration.
- Authentication integration.
- Correct error display.
- Container health checks.
- Prometheus scraping.
- Grafana provisioning.
- Complete stack startup.
- Persistent volumes.
- End-to-end inference, drift, switching and rollback.

CI must not require live private W&B credentials for ordinary unit tests.

Use appropriately labeled test fixtures or mock external calls for isolated CI testing.

Production runtime and final demonstrations must use real verified model bundles and actual calculated results.

Maintain immutable image references in GHCR. Preserve the main-only publication gate after required checks. Cover PRs to phase-3-integration and new files in CI path filters. Coordinate Docker COPY rules, .dockerignore and the GHCR build-context allowlist while excluding private data and bundles.

Do not claim automatic deployment merely because images are published.

## 25. Final Integration Order

Stage 0 — All three:

- Verify the common starting commit.
- Confirm existing tests and inference work.
- Accept the shared API and schema specification.
- Establish branches.
- Resolve dependency and credential requirements.

Stage 1 — Parallel development:

- Person 1: Model training, W&B, version management and governance.
- Person 2: Logging, drift detection, Grafana and Interview Preparation website.
- Person 3: MLOps dashboard and infrastructure.

Stage 2 — Early integration:

- Agree on shared prediction hooks.
- Integrate logging into existing B0 inference.
- Connect model and monitoring routers.
- Connect Streamlit applications to real APIs.
- Integrate Prometheus and Grafana.

Stage 3 — New model integration:

- Package and register additional models.
- Generate version-specific monitoring reference distributions.
- Verify approval and model compatibility.
- Test switching and rollback.
- Verify prediction version attribution across both applications.

Stage 4 — Complete stack:

- Run Docker Compose.
- Test persistent volumes and restarts.
- Run automated tests.
- Build and publish verified images.
- Resolve integration failures.

Stage 5 — Final demonstration:

- Start the complete stack on one laptop.
- Generate a prediction through the Interview Preparation website.
- Show the prediction log and active version.
- Show W&B experiments and registered models.
- Run a normal batch.
- Induce drift.
- Show actual detection and live Grafana updates.
- Restore normal conditions and demonstrate recovery.
- Switch to an eligible model version.
- Make another prediction from the Interview Preparation website.
- Roll back and verify the restored version.
- Show governance audit records and automated test results.
- Present the complete MLOps pipeline.

If no new model passes production acceptance criteria, keep B0 as the production model and perform the version-switching demonstration in a clearly identified test environment.

## 26. Common Instructions for Codex

Every team member must provide this specification to Codex before their individual implementation instructions.

Codex must:

1. Inspect the actual repository and current branch before modifying anything.
2. Read and follow AGENTS.md.
3. Verify existing code, API contracts and dependencies against this specification.
4. Report any discrepancies before making incompatible changes.
5. Preserve existing Phase 1 and Phase 2 functionality.
6. Modify only files within the assigned workstream unless shared changes are explicitly coordinated.
7. Follow the agreed API schemas, identifiers and environment variables.
8. Avoid duplicate implementations of another person's responsibilities.
9. Implement and run relevant tests.
10. Never fabricate training, evaluation, monitoring or test results.
11. Never weaken existing tests to obtain passing results.
12. Never expose credentials, private model files or raw prediction records.
13. Document all new files, dependencies, startup commands and integration requirements.
14. Report all incomplete tasks, limitations and external blockers.
15. Do not merge into main or push changes without the team member's approval.

Any required deviation from this specification must be communicated to all three members and updated in the common specification before incompatible implementations are introduced.

The proposed Phase 3 contracts become the agreed implementation standard once all three team members approve them.