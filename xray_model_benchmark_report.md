# Chest X-ray Model Benchmark Report

## Scope

- Dataset root: `D:\VITALAI前端`
- Label rule: `IM-*.jpeg` = `NORMAL`, `person*.jpeg` = `ABNORMAL`
- Current sample count: 40 images total
- Goal: evaluate multiple general-purpose multimodal models on the local chest X-ray set and compare accuracy

## Environment

- OS: Windows
- Runtime: Ollama 0.5.9
- Inference device: CPU only
- GPU status: no compatible GPU detected by Ollama
- Available system memory reported by Ollama during tests: about 6 to 7 GiB free

## Tested Models

| Model | Type | Status | Observed Result |
| --- | --- | --- | --- |
| moondream | general vision-language model | Installed and smoke-tested | Failed at runtime during first image inference |
| llava-phi3 | general vision-language model | Installed and smoke-tested | Image accepted, model loaded, but single-image inference was too slow to complete in a practical time window on CPU |
| llava | general vision-language model | Partial download only | Not benchmarked because it is larger than `llava-phi3` and expected to be slower on the same CPU-only machine |

## Verified Findings

### 1. moondream

- Installation succeeded.
- A one-image smoke test was executed with `IM-0115-0001.jpeg`.
- The benchmark script completed and wrote output files:
  - `moondream_smoke_predictions.csv`
  - `moondream_smoke_report.md`
- Result: no valid classification was produced.
- Recorded failure:
  - HTTP 500 from Ollama API
  - runner crash with `GGML_ASSERT(i01 >= 0 && i01 < ne01) failed`
  - Ollama logged `llama runner terminated` with `exit status 0xc0000409`

### 2. llava-phi3

- Installation succeeded.
- Multiple smoke-test attempts were executed with the same image.
- The benchmark script was adjusted to reduce prompt size, output tokens, and context window.
- Verified on the Ollama server:
  - reduced request path loaded `n_ctx = 4096`, `n_ctx_per_seq = 1024`
  - KV cache still consumed about `1536 MiB`
  - CLIP image encoding alone took about `55-58 seconds` for one image
- CLI path also accepted the image successfully, which confirms the model can parse the local file path.
- Practical blocker: even one image remained too slow on the current CPU-only environment to make a 40-image accuracy benchmark realistic.

### 3. llava

- Download was started and reached a high partial state earlier.
- It was intentionally stopped after `llava-phi3` proved too slow, because `llava` is larger and would not improve turnaround on the same machine.

## Accuracy Outcome

No model completed a full 40-image benchmark on the current machine, so a reliable cross-model accuracy table could not be produced in this environment.

The only completed output with per-image records is the `moondream` smoke test, and that result is a runtime failure rather than a valid prediction.

## Generated Artifacts

- `benchmark_xray_models.py`
- `moondream_smoke_predictions.csv`
- `moondream_smoke_report.md`
- `xray_model_benchmark_report.md`

## Conclusion

The limiting factor is not dataset discovery or automation. Those parts are working.

The blocking issue is inference feasibility under the current local environment:

- `moondream` is unstable for this workload on the present Ollama/Windows/CPU stack.
- `llava-phi3` is stable enough to load but too slow for practical per-image benchmarking on CPU only.
- Larger local vision models are not a realistic fallback on this machine.

## What Is Needed For A Real Accuracy Report

One of the following is required:

1. A GPU-capable environment for local Ollama vision inference.
2. Access to hosted multimodal APIs such as GPT-4o, Gemini, or Claude with valid API credentials.
3. Permission to upgrade Ollama and reselect newer compatible small vision models.