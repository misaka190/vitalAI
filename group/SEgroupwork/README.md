# VitalAI — Enterprise Chest X-ray Pneumonia Screening Assistant

> Submission for the **ITU FG-AINN Innovation Challenge on Generative AI Applications for Enterprise Scenarios Using OPEA** (AI for Good / ML5G, Challenge #492).
>
> **Vertical:** Healthcare · **License:** Apache-2.0

VitalAI is an AI-native, single-node decision-support application that screens
chest X-rays for pneumonia. It pairs a **local CNN-Transformer classifier** with
an **optional generative-AI second opinion** (Google Gemini), then fuses the two
into a single, explainable radiology-style report with an attention heatmap. The
design follows the **OPEA (Open Platform for Enterprise AI)** philosophy of
modular, composable, production-ready GenAI microservices (see
[TECHNICAL_REPORT.md](./TECHNICAL_REPORT.md)).

---

## System Overview

```
                      ┌───────────────────────────┐
  Browser  ──HTTP──▶  │  Frontend (Vue 3 + nginx)  │   port 8080
                      └─────────────┬─────────────┘
                                    │ REST (CORS, JSON/multipart)
                                    ▼
                      ┌───────────────────────────┐
                      │   Model Service (Python)   │   port 7891
                      │  ┌──────────────────────┐  │
                      │  │ Local CNN-Transformer │  │  DenseNet-121 + Transformer
                      │  │  + attention heatmap  │  │  encoder, sigmoid head
                      │  └──────────┬───────────┘  │
                      │             │ (uncertain cases)
                      │  ┌──────────▼───────────┐  │
                      │  │  Gemini reasoning     │──┼──▶ generativelanguage API
                      │  │  (optional, gated)    │  │   (optional)
                      │  └──────────┬───────────┘  │
                      │  ┌──────────▼───────────┐  │
                      │  │  Consensus / report   │  │  weighted fusion (0.6/0.4)
                      │  └──────────────────────┘  │
                      └───────────────────────────┘
```

- **Local-first inference.** A DenseNet-121 backbone feeds a Transformer encoder
  and a calibrated sigmoid classifier. Runs fully on CPU; no GPU required.
- **Explainability.** Every diagnosis returns a jet-colormap attention heatmap
  (base64 PNG) highlighting the regions that drove the prediction.
- **Optional GenAI review.** When enabled, uncertain cases (or all cases) are
  sent to Gemini for an independent read; results are fused into a consensus
  report. The API key stays server-side and is never exposed to the browser.
- **Composable microservice.** The backend is a self-contained REST service with
  a stable API surface (`/api/health`, `/api/diagnose`, `/api/diagnose-batch`,
  `/api/load-model`, `/api/load-default-model`), making it directly orchestrable
  by an OPEA GenAIComps pipeline.

### OPEA components used

| OPEA component | Status in this build | Where |
|----------------|---------------------|-------|
| **LLM** | ✅ Implemented — generative reasoning stage (Gemini today; swappable for an OPEA-hosted TGI/vLLM endpoint) | `analyze_with_gemini` in `model_service.py` |
| **Orchestration** | ✅ Implemented — multi-stage flow: local inference → gated LLM review → weighted consensus → report | `diagnose` / `build_combined_report` in `model_service.py` |
| RAG | ⬜ Not in this build — documented extension path | — |
| Vector DB | ⬜ Not in this build — documented extension path | — |
| Guardrails | ⬜ Not in this build — documented extension path | — |

See [TECHNICAL_REPORT.md](./TECHNICAL_REPORT.md) §3 for details and the planned
RAG / Vector-DB / Guardrails extensions.

---

## Repository Layout

| Path | Purpose |
|------|---------|
| `model_service.py` | Model service: stdlib HTTP server, CNN-Transformer inference, heatmaps, Gemini fusion |
| `fine_tune_pneumoniamnist.py` | Fine-tune the classifier head on PneumoniaMNIST |
| `requirements.txt` | Python dependencies (permissively licensed) |
| `trained_models/` | Bundled calibrated checkpoints (`.pth`) |
| `data/` | PneumoniaMNIST dataset (`.npz`) |
| `Frontend/` | Vue 3 + Vite dashboard (build served by nginx) |
| `Dockerfile.backend` | Container image for the model service |
| `Frontend/Dockerfile`, `Frontend/nginx.conf` | Container image for the web UI |
| `docker-compose.yml` | One-click multi-service deployment |
| `deploy.sh` | One-click deployment wrapper script |
| `LICENSE` | Apache License 2.0 |
| `TECHNICAL_REPORT.md` | Two-page technical report |

---

## Quick Start (One-Click Deployment)

### Option A — Docker Compose (recommended)

Requires Docker Engine with the Compose v2 plugin.

```bash
# From the project root:
./deploy.sh                 # build + start (Linux/macOS/WSL/Git-Bash)
# or, equivalently:
docker compose up --build
```

Then open:

- **Web dashboard:** http://localhost:8080
- **Model API health:** http://localhost:7891/api/health

Stop the stack:

```bash
./deploy.sh down            # or: docker compose down
```

> The bundled default model auto-loads at startup, so the service is ready to
> diagnose immediately. First build pulls CPU-only PyTorch wheels; the initial
> run completes well within the 10-minute clean-environment target.

### Option B — Local development (no Docker)

```bash
# 1. Backend
python -m venv .venv
. .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python model_service.py         # serves http://127.0.0.1:7891

# 2. Frontend (in a second terminal)
cd Frontend
npm install
npm run dev                     # serves http://localhost:5173
```

---

## Optional: Enable Gemini Second Opinion

The application runs **local-only** by default. To enable the generative-AI
review layer:

1. Copy the example env file and add your key:
   ```bash
   cp .env.local.example .env.local
   # edit .env.local and set GEMINI_API_KEY=...
   ```
2. Restart the stack (`./deploy.sh` or `docker compose up --build`).
   Compose reads `GEMINI_API_KEY` from your shell / `.env.local`.

Key settings (see `.env.local.example` for the full list):

| Variable | Default | Meaning |
|----------|---------|---------|
| `GEMINI_API_KEY` | *(empty)* | Enables Gemini review when set |
| `GEMINI_MODEL` | `gemini-3.5-flash` | Gemini model id |
| `GEMINI_REVIEW_MODE` | `uncertain` | `off` \| `uncertain` \| `all` |
| `GEMINI_MAX_WORKERS` | `3` | Max concurrent Gemini calls |
| `LOCAL_BATCH_SIZE` | `8` | Local inference batch size |

The API key is read only by `model_service.py` and is never sent to the browser.

---

## Using the App

1. Open the dashboard at http://localhost:8080.
2. On the **Analysis** / **Model API** page, the default model is already loaded
   (verify via the health indicator). You can also upload a custom `.pth`/`.pt`
   checkpoint.
3. Upload a chest X-ray image (JPEG/PNG). Optionally upload multiple images for
   batch diagnosis.
4. Review the result: pneumonia probability, risk level, attention heatmap, and
   a structured report. If Gemini review is enabled, a consensus section
   combines both models.

---

## Expected Outcomes

- Per-image prediction with pneumonia probability, calibrated confidence, and a
  risk level.
- An attention heatmap overlay for explainability.
- A structured, radiology-style report (findings, impression, recommendation).
- Optional consensus report when the Gemini layer is enabled.

> **Clinical disclaimer:** VitalAI is a research/decision-support prototype for
> the challenge. It is **not** a certified medical device and must not be used
> for real diagnosis without qualified clinical oversight.

---

## Hardware & Software Requirements

- Single node, **64 GB RAM or less**, **4-core CPU** (Intel preferred), **GPU optional**.
- Docker Engine + Compose v2 (for Option A), or Python 3.11+ and Node.js 20.19+/22.12+ (for Option B).
- No distributed / multi-node cluster required. Installation and initial run
  complete within ~10 minutes on a clean environment.

---

## Fine-tuning (optional)

Retrain only the classifier head on PneumoniaMNIST (dataset auto-downloaded and
MD5-verified from Zenodo):

```bash
python fine_tune_pneumoniamnist.py
# writes trained_models/pneumonia_finetuned_medmnist.pth
```

---

## Licensing & Third-Party Attribution

- This project is released under the **Apache License 2.0** (see [`LICENSE`](./LICENSE)).
- **Runtime dependencies** are permissively licensed and Apache-2.0/MIT
  compatible: PyTorch & torchvision (BSD-3-Clause), NumPy (BSD-3-Clause),
  Pillow (HPND), Vue / Vue Router / Vite / Tailwind CSS (MIT). No GPL/LGPL/AGPL
  dependencies are used.
- The bundled model checkpoints and the original team's CNN-Transformer training
  code (in the `aa47a205…` subfolder) are the authors' own work, distributed
  under Apache-2.0 (see the `LICENSE` in that subfolder).
- **Google Gemini** is used only as an optional external API and requires the
  user's own API key; no Gemini code or weights are redistributed.
- Dataset: **PneumoniaMNIST** (MedMNIST v2), released under CC BY 4.0.

---

## Contact

VitalAI Team — submitted to ITU FG-AINN / AI for Good ML5G Challenge #492.
