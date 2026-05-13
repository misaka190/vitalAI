from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import os
import re
import ssl
import subprocess
import sys
import time
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Callable
from urllib import error, request


LABELS = ("healthy", "patient")
OPENAI_BASE_URL = "https://api.openai.com/v1"
GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"
ARK_BASE_URL = "https://ark.cn-beijing.volces.com/api/v3"
PROMPT = """You are evaluating a pediatric chest X-ray benchmark.

Task: classify the image into exactly one of these labels.
- healthy: normal chest X-ray, no clear pneumonia-like abnormality
- patient: abnormal chest X-ray from a sick patient, such as bacterial-pneumonia-like change

Return compact JSON only in this format:
{"label":"healthy|patient","confidence":0.0,"reason":"short explanation"}
"""


@dataclass
class DatasetItem:
    image_path: str
    file_name: str
    true_label: str


@dataclass
class PredictionRecord:
    provider: str
    model: str
    image_path: str
    file_name: str
    true_label: str
    predicted_label: str | None
    confidence: float | None
    reason: str | None
    raw_response: str | None
    latency_sec: float
    success: bool
    error: str | None


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Benchmark multimodal LLMs on the X-ray image set.")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parent), help="Dataset root directory")
    parser.add_argument("--limit", type=int, default=0, help="Optional limit on number of images")
    parser.add_argument(
        "--providers",
        default="openai,gemini,ark,ollama",
        help="Comma-separated providers to evaluate: openai, gemini, ark, ollama",
    )
    parser.add_argument(
        "--models",
        default="",
        help="Optional comma-separated model whitelist. Intended for use with a single provider.",
    )
    parser.add_argument(
        "--output-dir",
        default=str(Path(__file__).resolve().parent / "model_eval_reports"),
        help="Directory for JSON and Markdown reports",
    )
    return parser.parse_args()


def http_json(method: str, url: str, headers: dict[str, str], body: dict | None = None) -> dict:
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
    req = request.Request(url, data=data, headers=headers, method=method)
    context = build_ssl_context()
    try:
        with request.urlopen(req, timeout=180, context=context) as response:
            return json.loads(response.read().decode("utf-8"))
    except error.HTTPError as exc:
        details = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code} for {url}: {details[:1200]}") from exc
    except error.URLError as exc:
        raise RuntimeError(f"Network error for {url}: {exc}") from exc


def build_ssl_context() -> ssl.SSLContext:
    if os.getenv("XRAY_BENCHMARK_INSECURE_SSL") == "1":
        return ssl._create_unverified_context()

    bundle_path = os.getenv("SSL_CERT_FILE") or os.getenv("REQUESTS_CA_BUNDLE")
    if bundle_path and Path(bundle_path).exists():
        return ssl.create_default_context(cafile=bundle_path)

    try:
        import certifi  # type: ignore

        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def read_image_bytes(image_path: Path) -> tuple[str, str]:
    mime_type, _ = mimetypes.guess_type(str(image_path))
    if mime_type is None:
        mime_type = "image/jpeg"
    encoded = base64.b64encode(image_path.read_bytes()).decode("ascii")
    return mime_type, encoded


def build_dataset(root: Path, limit: int = 0) -> list[DatasetItem]:
    items: list[DatasetItem] = []
    for image_path in sorted(root.glob("*.jpeg")):
        file_name = image_path.name
        lower_name = file_name.lower()
        if lower_name.startswith("im-"):
            label = "healthy"
        elif lower_name.startswith("person"):
            label = "patient"
        else:
            continue

        items.append(
            DatasetItem(
                image_path=str(image_path),
                file_name=file_name,
                true_label=label,
            )
        )

    if limit > 0:
        items = items[:limit]
    return items


def parse_prediction(raw_text: str) -> tuple[str | None, float | None, str | None]:
    text = raw_text.strip()
    json_candidate = text

    if not json_candidate.startswith("{"):
        match = re.search(r"\{.*\}", text, flags=re.DOTALL)
        if match:
            json_candidate = match.group(0)

    label: str | None = None
    confidence: float | None = None
    reason: str | None = None

    try:
        parsed = json.loads(json_candidate)
        if isinstance(parsed, dict):
            raw_label = str(parsed.get("label", "")).strip().lower()
            if raw_label in LABELS:
                label = raw_label
            raw_confidence = parsed.get("confidence")
            if isinstance(raw_confidence, (int, float)):
                confidence = float(raw_confidence)
            elif isinstance(raw_confidence, str):
                conf_match = re.search(r"([0-9]+(?:\.[0-9]+)?)", raw_confidence)
                if conf_match:
                    numeric = float(conf_match.group(1))
                    confidence = numeric / 100.0 if numeric > 1 else numeric
            raw_reason = parsed.get("reason")
            if raw_reason is not None:
                reason = str(raw_reason).strip()
    except json.JSONDecodeError:
        pass

    lowered = text.lower()
    if label is None:
        if re.search(r"\bhealthy\b|\bnormal\b", lowered):
            label = "healthy"
        elif re.search(r"\bpatient\b|\bpneumonia\b|\babnormal\b|\binfection\b", lowered):
            label = "patient"

    if confidence is None:
        conf_match = re.search(r"([0-9]+(?:\.[0-9]+)?)\s*%", lowered)
        if conf_match:
            confidence = float(conf_match.group(1)) / 100.0

    if reason is None and text:
        reason = text[:280]

    return label, confidence, reason


def call_openai(model: str, image_path: Path) -> tuple[str, float]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise RuntimeError("OPENAI_API_KEY is not configured")

    mime_type, encoded = read_image_bytes(image_path)
    payload = {
        "model": model,
        "temperature": 0,
        "max_tokens": 180,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": PROMPT},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:{mime_type};base64,{encoded}"},
                    },
                ],
            }
        ],
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    started = time.perf_counter()
    response = http_json("POST", f"{OPENAI_BASE_URL}/chat/completions", headers, payload)
    latency = time.perf_counter() - started
    raw_text = response["choices"][0]["message"]["content"]
    return raw_text, latency


def call_gemini(model: str, image_path: Path) -> tuple[str, float]:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured")

    mime_type, encoded = read_image_bytes(image_path)
    payload = {
        "contents": [
            {
                "parts": [
                    {"text": PROMPT},
                    {"inlineData": {"mimeType": mime_type, "data": encoded}},
                ]
            }
        ],
        "generationConfig": {
            "temperature": 0,
            "responseMimeType": "application/json",
        },
    }
    headers = {"Content-Type": "application/json"}
    started = time.perf_counter()
    response = http_json(
        "POST",
        f"{GEMINI_BASE_URL}/{model}:generateContent?key={api_key}",
        headers,
        payload,
    )
    latency = time.perf_counter() - started
    candidates = response.get("candidates") or []
    if not candidates:
        raise RuntimeError(f"No Gemini candidates returned: {json.dumps(response)[:1200]}")
    parts = candidates[0].get("content", {}).get("parts", [])
    if not parts:
        raise RuntimeError(f"No Gemini parts returned: {json.dumps(response)[:1200]}")
    raw_text = parts[0].get("text", "")
    return raw_text, latency


def call_ollama(model: str, image_path: Path) -> tuple[str, float]:
    mime_type, encoded = read_image_bytes(image_path)
    del mime_type
    payload = {
        "model": model,
        "prompt": PROMPT,
        "stream": False,
        "format": "json",
        "images": [encoded],
    }
    headers = {"Content-Type": "application/json"}
    started = time.perf_counter()
    response = http_json("POST", "http://127.0.0.1:11434/api/generate", headers, payload)
    latency = time.perf_counter() - started
    raw_text = response.get("response", "")
    return raw_text, latency


def call_ark(model: str, image_path: Path) -> tuple[str, float]:
    api_key = os.getenv("ARK_API_KEY")
    if not api_key:
        raise RuntimeError("ARK_API_KEY is not configured")

    mime_type, encoded = read_image_bytes(image_path)
    payload = {
        "model": model,
        "temperature": 0,
        "max_tokens": 180,
        "messages": [
            {
                "role": "user",
                "content": [
                    {"type": "text", "text": PROMPT},
                    {
                        "type": "image_url",
                        "image_url": {"url": f"data:{mime_type};base64,{encoded}"},
                    },
                ],
            }
        ],
    }
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    started = time.perf_counter()
    response = http_json("POST", f"{ARK_BASE_URL}/chat/completions", headers, payload)
    latency = time.perf_counter() - started
    raw_text = response["choices"][0]["message"]["content"]
    return raw_text, latency


def list_openai_models() -> list[str]:
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return []
    headers = {"Authorization": f"Bearer {api_key}"}
    response = http_json("GET", f"{OPENAI_BASE_URL}/models", headers)
    ids = sorted(item["id"] for item in response.get("data", []))

    preferred = ["gpt-4.1", "gpt-4.1-mini", "gpt-4o", "gpt-4o-mini"]
    selected = [model for model in preferred if model in ids]
    if selected:
        return selected

    fallback = []
    for model in ids:
        if not re.match(r"^(gpt-|o[134])", model):
            continue
        if re.search(r"audio|realtime|transcribe|tts|embed|image", model):
            continue
        fallback.append(model)
    return fallback[:6]


def list_gemini_models() -> list[str]:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        return []
    response = http_json("GET", f"{GEMINI_BASE_URL}/models?key={api_key}", {})
    names = sorted(model["name"] for model in response.get("models", []))

    preferred_prefixes = ["models/gemini-2.5-pro", "models/gemini-2.5-flash", "models/gemini-2.0-flash"]
    selected: list[str] = []
    for prefix in preferred_prefixes:
        matches = [name for name in names if name.startswith(prefix)]
        if matches:
            selected.append(matches[-1])

    if selected:
        return selected

    fallback = []
    for name in names:
        lowered = name.lower()
        if "gemini" not in lowered:
            continue
        if re.search(r"embed|imagen|tts|aqa|vision-preview", lowered):
            continue
        fallback.append(name)
    return fallback[:6]


def list_ollama_models() -> list[str]:
    try:
        result = subprocess.run(
            ["ollama", "list"],
            check=True,
            capture_output=True,
            text=True,
        )
    except (FileNotFoundError, subprocess.CalledProcessError):
        return []

    names: list[str] = []
    lines = [line.strip() for line in result.stdout.splitlines() if line.strip()]
    for line in lines[1:]:
        model_name = line.split()[0]
        if re.search(r"llava|vl|vision|bakllava|minicpm", model_name.lower()):
            names.append(model_name)
    return names


def list_ark_models() -> list[str]:
    api_key = os.getenv("ARK_API_KEY")
    if not api_key:
        return []

    headers = {"Authorization": f"Bearer {api_key}"}
    response = http_json("GET", f"{ARK_BASE_URL}/models", headers)
    candidates: list[str] = []

    for model in response.get("data", []):
        modalities = model.get("modalities") or {}
        inputs = modalities.get("input_modalities") or []
        outputs = modalities.get("output_modalities") or []
        model_id = model.get("id")
        model_name = str(model.get("name", ""))
        lowered = f"{model_id} {model_name}".lower()

        if not model_id:
            continue
        if "image" not in inputs or "text" not in outputs:
            continue
        if re.search(r"ui-tars|code|embedding|seedream|seedance", lowered):
            continue

        candidates.append(str(model_id))

    return sorted(set(candidates))


def discover_models(requested_providers: list[str]) -> tuple[dict[str, list[str]], list[dict[str, str]]]:
    discovered: dict[str, list[str]] = {}
    skipped: list[dict[str, str]] = []

    if "openai" in requested_providers:
        try:
            models = list_openai_models()
            if models:
                discovered["openai"] = models
            else:
                skipped.append({"provider": "openai", "reason": "No configured or discoverable OpenAI chat-vision models"})
        except Exception as exc:
            skipped.append({"provider": "openai", "reason": str(exc)})

    if "gemini" in requested_providers:
        try:
            models = list_gemini_models()
            if models:
                discovered["gemini"] = models
            else:
                skipped.append({"provider": "gemini", "reason": "No configured or discoverable Gemini multimodal models"})
        except Exception as exc:
            skipped.append({"provider": "gemini", "reason": str(exc)})

    if "ark" in requested_providers:
        try:
            models = list_ark_models()
            if models:
                discovered["ark"] = models
            else:
                skipped.append({"provider": "ark", "reason": "No discoverable Ark multimodal text models"})
        except Exception as exc:
            skipped.append({"provider": "ark", "reason": str(exc)})

    if "ollama" in requested_providers:
        try:
            models = list_ollama_models()
            if models:
                discovered["ollama"] = models
            else:
                skipped.append({"provider": "ollama", "reason": "No local Ollama vision models are installed"})
        except Exception as exc:
            skipped.append({"provider": "ollama", "reason": str(exc)})

    if os.getenv("ARK_API_KEY") and "ark" not in requested_providers:
        skipped.append({"provider": "ark", "reason": "ARK_API_KEY exists, but no Ark endpoint/model mapping is configured in this benchmark"})

    if os.getenv("DEEPSEEK_BASE_URL") and not os.getenv("DEEPSEEK_API_KEY"):
        skipped.append({"provider": "deepseek", "reason": "DEEPSEEK_BASE_URL exists, but DEEPSEEK_API_KEY is not configured"})

    return discovered, skipped


def evaluate_model(
    provider: str,
    model: str,
    dataset: list[DatasetItem],
    caller: Callable[[str, Path], tuple[str, float]],
) -> list[PredictionRecord]:
    records: list[PredictionRecord] = []
    for item in dataset:
        image_path = Path(item.image_path)
        try:
            raw_text, latency = caller(model, image_path)
            predicted_label, confidence, reason = parse_prediction(raw_text)
            success = predicted_label in LABELS
            error_message = None if success else "Model response could not be parsed into a valid label"
            records.append(
                PredictionRecord(
                    provider=provider,
                    model=model,
                    image_path=item.image_path,
                    file_name=item.file_name,
                    true_label=item.true_label,
                    predicted_label=predicted_label,
                    confidence=confidence,
                    reason=reason,
                    raw_response=raw_text,
                    latency_sec=latency,
                    success=success,
                    error=error_message,
                )
            )
        except Exception as exc:
            records.append(
                PredictionRecord(
                    provider=provider,
                    model=model,
                    image_path=item.image_path,
                    file_name=item.file_name,
                    true_label=item.true_label,
                    predicted_label=None,
                    confidence=None,
                    reason=None,
                    raw_response=None,
                    latency_sec=0.0,
                    success=False,
                    error=str(exc),
                )
            )
    return records


def summarize_model(records: list[PredictionRecord]) -> dict[str, object]:
    successful = [record for record in records if record.success and record.predicted_label in LABELS]
    total = len(records)
    successful_total = len(successful)
    correct = sum(1 for record in successful if record.predicted_label == record.true_label)

    tp = sum(1 for record in successful if record.true_label == "patient" and record.predicted_label == "patient")
    tn = sum(1 for record in successful if record.true_label == "healthy" and record.predicted_label == "healthy")
    fp = sum(1 for record in successful if record.true_label == "healthy" and record.predicted_label == "patient")
    fn = sum(1 for record in successful if record.true_label == "patient" and record.predicted_label == "healthy")

    precision = tp / (tp + fp) if (tp + fp) else 0.0
    recall = tp / (tp + fn) if (tp + fn) else 0.0
    specificity = tn / (tn + fp) if (tn + fp) else 0.0
    f1 = 2 * precision * recall / (precision + recall) if (precision + recall) else 0.0
    accuracy = correct / successful_total if successful_total else 0.0
    failure_count = total - successful_total

    avg_latency = sum(record.latency_sec for record in successful) / successful_total if successful_total else 0.0
    avg_confidence_values = [record.confidence for record in successful if record.confidence is not None]
    avg_confidence = (
        sum(avg_confidence_values) / len(avg_confidence_values)
        if avg_confidence_values
        else None
    )

    wrong_examples = [
        {
            "file_name": record.file_name,
            "true_label": record.true_label,
            "predicted_label": record.predicted_label,
            "reason": record.reason,
        }
        for record in successful
        if record.predicted_label != record.true_label
    ][:8]

    return {
        "provider": records[0].provider if records else "",
        "model": records[0].model if records else "",
        "total": total,
        "successful": successful_total,
        "failures": failure_count,
        "correct": correct,
        "accuracy": accuracy,
        "precision_patient": precision,
        "recall_patient": recall,
        "specificity_healthy": specificity,
        "f1_patient": f1,
        "avg_latency_sec": avg_latency,
        "avg_confidence": avg_confidence,
        "confusion_matrix": {"tp": tp, "tn": tn, "fp": fp, "fn": fn},
        "wrong_examples": wrong_examples,
    }


def build_markdown_report(report: dict[str, object]) -> str:
    dataset = report["dataset"]
    summaries = sorted(report["model_summaries"], key=lambda item: item["accuracy"], reverse=True)
    skipped = report["skipped_providers"]

    lines = [
        "# X-ray General LLM Benchmark Report",
        "",
        f"- Generated at: {report['generated_at']}",
        f"- Dataset root: {report['dataset_root']}",
        f"- Total images: {dataset['total']}",
        f"- Healthy images: {dataset['healthy']}",
        f"- Patient images: {dataset['patient']}",
        "",
        "## Summary",
        "",
        "| Provider | Model | Accuracy | Precision (patient) | Recall (patient) | F1 | Failures | Avg latency (s) |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |",
    ]

    for summary in summaries:
        lines.append(
            "| {provider} | {model} | {accuracy:.2%} | {precision_patient:.2%} | {recall_patient:.2%} | {f1_patient:.2%} | {failures} | {avg_latency_sec:.2f} |".format(
                **summary
            )
        )

    if skipped:
        lines.extend(["", "## Skipped Or Unavailable Providers", ""])
        for item in skipped:
            lines.append(f"- {item['provider']}: {item['reason']}")

    for summary in summaries:
        lines.extend(
            [
                "",
                f"## {summary['provider']} / {summary['model']}",
                "",
                f"- Accuracy: {summary['accuracy']:.2%}",
                f"- Patient precision: {summary['precision_patient']:.2%}",
                f"- Patient recall: {summary['recall_patient']:.2%}",
                f"- Patient F1: {summary['f1_patient']:.2%}",
                f"- Healthy specificity: {summary['specificity_healthy']:.2%}",
                f"- Failures: {summary['failures']}",
                f"- Confusion matrix: TP {summary['confusion_matrix']['tp']}, TN {summary['confusion_matrix']['tn']}, FP {summary['confusion_matrix']['fp']}, FN {summary['confusion_matrix']['fn']}",
            ]
        )

        if summary["wrong_examples"]:
            lines.extend(["", "Wrong examples:"])
            for example in summary["wrong_examples"]:
                lines.append(
                    f"- {example['file_name']}: true={example['true_label']}, predicted={example['predicted_label']}, note={example['reason']}"
                )

    lines.extend(
        [
            "",
            "## Note",
            "",
            "This benchmark compares model outputs against filename-derived labels supplied in the workspace. It is a model-evaluation artifact, not a clinical diagnosis report.",
        ]
    )

    return "\n".join(lines) + "\n"


def main() -> int:
    args = parse_args()
    root = Path(args.root).resolve()
    output_dir = Path(args.output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    dataset = build_dataset(root, args.limit)
    if not dataset:
        print(f"No matching images found under {root}", file=sys.stderr)
        return 1

    requested_providers = [provider.strip().lower() for provider in args.providers.split(",") if provider.strip()]
    requested_models = [model.strip() for model in args.models.split(",") if model.strip()]

    if requested_models and len(requested_providers) != 1:
        print("--models can only be used when exactly one provider is selected.", file=sys.stderr)
        return 1

    discovered_models, skipped_providers = discover_models(requested_providers)
    if not discovered_models:
        print("No runnable model providers were discovered.", file=sys.stderr)
        return 1

    if requested_models:
        only_provider = requested_providers[0]
        discovered_models = {only_provider: requested_models}

    callers: dict[str, Callable[[str, Path], tuple[str, float]]] = {
        "openai": call_openai,
        "gemini": call_gemini,
        "ark": call_ark,
        "ollama": call_ollama,
    }

    all_records: list[PredictionRecord] = []
    model_summaries: list[dict[str, object]] = []

    for provider, models in discovered_models.items():
        for model in models:
            print(f"Evaluating {provider}/{model} on {len(dataset)} images...", flush=True)
            records = evaluate_model(provider, model, dataset, callers[provider])
            all_records.extend(records)
            model_summaries.append(summarize_model(records))

    generated_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    report = {
        "generated_at": generated_at,
        "dataset_root": str(root),
        "dataset": {
            "total": len(dataset),
            "healthy": sum(1 for item in dataset if item.true_label == "healthy"),
            "patient": sum(1 for item in dataset if item.true_label == "patient"),
        },
        "requested_providers": requested_providers,
        "discovered_models": discovered_models,
        "skipped_providers": skipped_providers,
        "model_summaries": model_summaries,
        "predictions": [asdict(record) for record in all_records],
    }

    stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    json_path = output_dir / f"xray_llm_benchmark_{stamp}.json"
    md_path = output_dir / f"xray_llm_benchmark_{stamp}.md"
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    md_path.write_text(build_markdown_report(report), encoding="utf-8")

    print(f"JSON report written to: {json_path}")
    print(f"Markdown report written to: {md_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())