# VitalAI — Technical Report

**Challenge:** ITU FG-AINN Innovation Challenge on Generative AI Applications for
Enterprise Scenarios Using OPEA (AI for Good / ML5G #492)
**Vertical:** Healthcare · **License:** Apache-2.0

## 1. Problem & Business Value

Radiology departments face rising chest X-ray volumes and uneven access to
specialist reads, especially in primary-care and resource-constrained settings.
Pneumonia is a high-incidence, time-sensitive condition where a fast,
explainable pre-read improves triage. **VitalAI** is an AI-native decision-support
assistant that screens chest X-rays for pneumonia on **commodity, single-node,
CPU-only hardware**, returning a calibrated probability, an attention heatmap for
explainability, and a structured radiology-style report. An **optional
generative-AI second opinion** (Google Gemini) is fused with the local model to
raise confidence on borderline cases. The enterprise value is faster triage,
consistent reporting, transparent reasoning, and a deployment footprint that fits
inside a hospital or clinic without cloud dependence.

## 2. System Architecture

VitalAI is a two-tier, composable microservice application:

- **Model Service (Python).** A dependency-light HTTP microservice
  (`http.server.ThreadingHTTPServer`, no heavy web framework) exposing a stable
  REST API. The core model is a **CNN-Transformer**: a DenseNet-121 backbone
  extracts spatial features, a learned projection + class token feeds a
  Transformer encoder, and a calibrated sigmoid head outputs the pneumonia
  probability. Attention weights are rendered as a jet-colormap heatmap
  (base64 PNG) for explainability. LRU caches, a thread-safe inference lock,
  batch inference, and a bounded worker semaphore provide predictable
  throughput and memory behavior.
- **GenAI Review Layer (optional).** A gated integration with Google Gemini.
  A configurable policy (`off` / `uncertain` / `all`) sends only borderline
  cases (probability within a configurable band) to Gemini, minimizing external
  calls and cost. Local and Gemini outputs are combined by a weighted-consensus
  reporter (local 0.6 / Gemini 0.4). The API key is server-side only and never
  reaches the browser.
- **Frontend (Vue 3 + Vite + Tailwind).** A dashboard SPA (Analysis, Model API
  console, Reports, Settings) that talks to the service over CORS-enabled REST.
  The backend URL is build-time configurable via `VITE_MODEL_SERVICE_URL`.

**API surface:** `GET /api/health`, `POST /api/diagnose`,
`POST /api/diagnose-batch`, `POST /api/load-model`,
`POST /api/load-default-model`.

## 3. Alignment with OPEA (Components Used)

VitalAI is built as a set of **modular, composable GenAI microservices** that map
directly onto OPEA's architecture rather than as a monolith. Two OPEA component
categories are realized in the current implementation, and the remainder are
documented as the production extension path.

**Implemented component categories:**

- **LLM (generative reasoning).** VitalAI incorporates an LLM inference stage: an
  optional generative-AI reviewer (currently Google Gemini) produces an
  independent radiology read for chest X-rays. It is invoked through a clean,
  interchangeable "LLM reasoning" boundary (`analyze_with_gemini` in
  `model_service.py`), so the backend can be pointed at an **OPEA-hosted LLM
  endpoint** (e.g., TGI / vLLM served under OPEA GenAIComps) with no frontend
  change. This is a true LLM component in the pipeline, not a placeholder.
- **Orchestration.** The service implements an explicit multi-stage
  orchestration flow: `local CNN-Transformer inference → gated LLM review
  (off/uncertain/all policy) → weighted consensus fusion (local 0.6 / LLM 0.4) →
  structured report`. This is exactly the megaservice pattern OPEA's
  `ServiceOrchestrator` formalizes (frontend → orchestrator → inference comp →
  LLM comp → consensus), and the current orchestration logic can be lifted into
  an OPEA orchestrator directly because each stage already exposes/consumes a
  stable REST contract.

**Documented extension path (not in the current build):** RAG, Vector DB, and
Guardrails are not part of this submission. A natural next iteration adds a RAG +
Vector-DB component to ground the LLM read in curated radiology guidelines, and a
Guardrails component to enforce the clinical-disclaimer and safety policy — all
as additional OPEA GenAIComps behind the same orchestrator.

**Supporting alignment:**

- **Pluggable model backends.** `/api/load-model` and `/api/load-default-model`
  let the inference component swap checkpoints at runtime, matching OPEA's
  model-serving abstraction.
- **Evaluation & metrics.** The classifier is validated with accuracy,
  precision, recall, specificity, and F1 (see `fine_tune_pneumoniamnist.py`),
  consistent with OPEA's GenAIEval-style evaluation methodology.
- **Deployment model.** Containerized services + one-click Compose mirror the
  OPEA deployment pattern; the same components can be promoted to Kubernetes/Helm
  for production scale-out.

> Scope note: within the challenge's single-node, 10-minute, CPU-only envelope,
> the submission ships the composable microservices and their OPEA-aligned
> contracts; a full OPEA GenAIComps cluster deployment is documented as the
> production path rather than bundled, to respect the hardware/runtime limits.

## 4. Performance, Efficiency & Usability

- **Footprint.** CPU-only PyTorch inference; the calibrated checkpoint is ~61 MB
  and the service runs comfortably within a 12 GB memory limit — well inside the
  64 GB / 4-core budget.
- **Throughput.** Batch endpoint, LRU diagnosis/Gemini caches, bounded
  concurrency, and configurable JPEG downscaling for Gemini uploads keep latency
  and external cost low. Gemini review is gated to uncertain cases by default.
- **Usability.** The default model auto-loads at startup
  (`VITALAI_AUTOLOAD_MODEL=1`), so the stack is diagnosis-ready immediately after
  `docker compose up`. Results include a human-readable report plus a heatmap,
  making the reasoning transparent to clinicians.
- **Startup.** One-click Docker Compose build + run completes within the
  10-minute clean-environment target using CPU-only wheels.

## 5. Deployment

```bash
./deploy.sh            # or: docker compose up --build
# Dashboard: http://localhost:8080   API: http://localhost:7891/api/health
```

Two containers (`model-service`, `frontend`) run on a single node. Optional
Gemini review is enabled by setting `GEMINI_API_KEY` in `.env.local`.

## 6. Licensing & Compliance

Apache-2.0 for the project; all runtime dependencies are BSD/MIT/HPND
(PyTorch, torchvision, NumPy, Pillow, Vue/Vite/Tailwind) — no GPL/LGPL/AGPL.
Gemini is an optional external API using the user's own key (no weights/code
redistributed). Dataset: PneumoniaMNIST / MedMNIST v2 (CC BY 4.0). VitalAI is a
research prototype and not a certified medical device.
