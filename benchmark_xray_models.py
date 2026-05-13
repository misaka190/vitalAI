import argparse
import base64
import csv
import json
import math
import statistics
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from urllib import error, request


OLLAMA_URL = 'http://127.0.0.1:11434/api/chat'
PROMPT = (
    'Chest X-ray benchmark task. '
    'Reply with strict JSON only: '
    '{"label":"NORMAL or ABNORMAL","confidence":0-100}. '
    'No markdown. No extra text.'
)
DEFAULT_ABNORMAL_PATHOLOGIES = ('Pneumonia', 'Lung Opacity', 'Consolidation', 'Infiltration')


@dataclass
class Sample:
    path: Path
    true_label: str


@dataclass
class Prediction:
    model: str
    file_name: str
    true_label: str
    predicted_label: str
    confidence: float | None
    correct: bool
    latency_seconds: float
    raw_response: str
    note: str


def discover_samples(dataset_dir: Path) -> list[Sample]:
    samples: list[Sample] = []

    for path in sorted(dataset_dir.glob('IM-*.jpeg')):
        samples.append(Sample(path=path, true_label='NORMAL'))

    for path in sorted(dataset_dir.glob('person*.jpeg')):
        samples.append(Sample(path=path, true_label='ABNORMAL'))

    if not samples:
        raise FileNotFoundError(f'No IM-*.jpeg or person*.jpeg samples found in {dataset_dir}')

    return samples


def encode_image(path: Path) -> str:
    return base64.b64encode(path.read_bytes()).decode('utf-8')


def normalize_label(value: str) -> str:
    cleaned = value.strip().upper().replace('-', '_').replace(' ', '_')
    if cleaned in {'NORMAL', 'HEALTHY', 'GOOD'}:
        return 'NORMAL'
    if cleaned in {'ABNORMAL', 'PNEUMONIA', 'UNHEALTHY', 'BAD', 'DISEASED'}:
        return 'ABNORMAL'
    return cleaned


def extract_prediction(content: str) -> tuple[str, float | None, str]:
    note = ''
    try:
        payload = json.loads(content)
        label = normalize_label(str(payload.get('label', 'UNKNOWN')))
        confidence_raw = payload.get('confidence')
        confidence = None
        if isinstance(confidence_raw, (int, float)):
            confidence = float(confidence_raw)
        return label, confidence, note
    except json.JSONDecodeError:
        upper = content.upper()
        if 'ABNORMAL' in upper or 'PNEUMONIA' in upper:
            return 'ABNORMAL', None, 'Non-JSON response; label inferred from text.'
        if 'NORMAL' in upper or 'HEALTHY' in upper:
            return 'NORMAL', None, 'Non-JSON response; label inferred from text.'
        return 'UNKNOWN', None, 'Unable to parse model response.'


def call_ollama(model: str, image_path: Path, timeout_seconds: int) -> tuple[str, float]:
    body = {
        'model': model,
        'stream': False,
        'options': {
            'temperature': 0,
            'num_ctx': 1024,
            'num_predict': 24,
        },
        'messages': [
            {
                'role': 'user',
                'content': PROMPT,
                'images': [encode_image(image_path)],
            }
        ],
    }

    started = time.perf_counter()
    req = request.Request(
        OLLAMA_URL,
        data=json.dumps(body).encode('utf-8'),
        headers={'Content-Type': 'application/json'},
        method='POST',
    )

    with request.urlopen(req, timeout=timeout_seconds) as response:
        payload = json.loads(response.read().decode('utf-8'))

    latency = time.perf_counter() - started
    message = payload.get('message', {})
    content = str(message.get('content', '')).strip()
    return content, latency


def benchmark_ollama_model(model: str, samples: list[Sample], timeout_seconds: int) -> list[Prediction]:
    results: list[Prediction] = []

    for index, sample in enumerate(samples, start=1):
        print(f'[{model}] {index}/{len(samples)} -> {sample.path.name}', flush=True)
        try:
            raw_response, latency = call_ollama(model, sample.path, timeout_seconds)
            predicted_label, confidence, note = extract_prediction(raw_response)
        except error.HTTPError as exc:
            raw_response = exc.read().decode('utf-8', errors='replace')
            latency = math.nan
            predicted_label = 'ERROR'
            confidence = None
            note = f'HTTPError {exc.code}'
        except Exception as exc:  # noqa: BLE001
            raw_response = str(exc)
            latency = math.nan
            predicted_label = 'ERROR'
            confidence = None
            note = type(exc).__name__

        results.append(
            Prediction(
                model=model,
                file_name=sample.path.name,
                true_label=sample.true_label,
                predicted_label=predicted_label,
                confidence=confidence,
                correct=predicted_label == sample.true_label,
                latency_seconds=latency,
                raw_response=raw_response,
                note=note,
            )
        )

    return results


def load_torchxrayvision_model(model_name: str, device: str):
    try:
        import torch
        import torchvision.transforms
        import torchxrayvision as xrv
    except ImportError as exc:
        raise SystemExit(
            'TorchXRayVision backend requires torch, torchvision, and torchxrayvision to be installed.'
        ) from exc

    model = xrv.models.get_model(model_name)
    transform = torchvision.transforms.Compose([
        xrv.datasets.XRayCenterCrop(),
        xrv.datasets.XRayResizer(getattr(model, 'input_resolution', 224)),
    ])

    if device == 'cuda' and not torch.cuda.is_available():
        raise SystemExit('CUDA was requested but is not available in this Python environment.')

    model = model.to(device)
    model.eval()
    return torch, xrv, model, transform


def classify_torchxrayvision_prediction(
    scores: dict[str, float],
    abnormal_pathologies: tuple[str, ...],
    threshold: float,
) -> tuple[str, float | None, str, str]:
    candidate_scores = [
        (pathology, scores[pathology])
        for pathology in abnormal_pathologies
        if pathology in scores
    ]

    if not candidate_scores:
        if not scores:
            return 'UNKNOWN', None, 'No pathology scores were returned.', '{}'

        top_pathology, top_score = max(scores.items(), key=lambda item: item[1])
        predicted_label = 'ABNORMAL' if top_score >= threshold else 'NORMAL'
        confidence = top_score if predicted_label == 'ABNORMAL' else 1 - top_score
        raw_response = json.dumps({'scores': scores}, ensure_ascii=True)
        note = f'Fallback to max pathology {top_pathology}={top_score:.4f}'
        return predicted_label, confidence * 100, note, raw_response

    top_pathology, top_score = max(candidate_scores, key=lambda item: item[1])
    predicted_label = 'ABNORMAL' if top_score >= threshold else 'NORMAL'
    confidence = top_score if predicted_label == 'ABNORMAL' else 1 - top_score
    raw_response = json.dumps(
        {
            'scores': {pathology: round(value, 6) for pathology, value in candidate_scores},
            'top_pathology': top_pathology,
            'top_score': round(top_score, 6),
            'threshold': threshold,
        },
        ensure_ascii=True,
    )
    note = f'Top abnormal pathology {top_pathology}={top_score:.4f}'
    return predicted_label, confidence * 100, note, raw_response


def call_torchxrayvision(
    model_name: str,
    image_path: Path,
    torch_module,
    xrv_module,
    model,
    transform,
    device: str,
    abnormal_pathologies: tuple[str, ...],
    threshold: float,
) -> tuple[str, float | None, str, str, float]:
    started = time.perf_counter()
    image = xrv_module.utils.load_image(str(image_path))
    image = transform(image)
    tensor = torch_module.from_numpy(image).unsqueeze(0).to(device)

    with torch_module.no_grad():
        outputs = model(tensor).detach().cpu().numpy()[0]

    latency = time.perf_counter() - started
    scores = {
        pathology: float(score)
        for pathology, score in zip(model.pathologies, outputs)
        if pathology
    }
    predicted_label, confidence, note, raw_response = classify_torchxrayvision_prediction(
        scores,
        abnormal_pathologies,
        threshold,
    )
    return predicted_label, confidence, note, raw_response, latency


def benchmark_torchxrayvision_model(
    model_name: str,
    samples: list[Sample],
    device: str,
    abnormal_pathologies: tuple[str, ...],
    threshold: float,
) -> list[Prediction]:
    torch_module, xrv_module, model, transform = load_torchxrayvision_model(model_name, device)
    results: list[Prediction] = []

    for index, sample in enumerate(samples, start=1):
        print(f'[{model_name}] {index}/{len(samples)} -> {sample.path.name}', flush=True)
        try:
            predicted_label, confidence, note, raw_response, latency = call_torchxrayvision(
                model_name,
                sample.path,
                torch_module,
                xrv_module,
                model,
                transform,
                device,
                abnormal_pathologies,
                threshold,
            )
        except Exception as exc:  # noqa: BLE001
            raw_response = str(exc)
            latency = math.nan
            predicted_label = 'ERROR'
            confidence = None
            note = type(exc).__name__

        results.append(
            Prediction(
                model=f'torchxrayvision:{model_name}',
                file_name=sample.path.name,
                true_label=sample.true_label,
                predicted_label=predicted_label,
                confidence=confidence,
                correct=predicted_label == sample.true_label,
                latency_seconds=latency,
                raw_response=raw_response,
                note=note,
            )
        )

    return results


def safe_mean(values: list[float]) -> float | None:
    valid = [value for value in values if not math.isnan(value)]
    if not valid:
        return None
    return statistics.mean(valid)


def summarize(results: list[Prediction]) -> list[dict[str, Any]]:
    grouped: dict[str, list[Prediction]] = {}
    for item in results:
        grouped.setdefault(item.model, []).append(item)

    summaries: list[dict[str, Any]] = []
    for model, items in grouped.items():
        total = len(items)
        correct = sum(1 for item in items if item.correct)
        normal_total = sum(1 for item in items if item.true_label == 'NORMAL')
        abnormal_total = sum(1 for item in items if item.true_label == 'ABNORMAL')
        normal_correct = sum(
            1 for item in items if item.true_label == 'NORMAL' and item.predicted_label == 'NORMAL'
        )
        abnormal_correct = sum(
            1 for item in items if item.true_label == 'ABNORMAL' and item.predicted_label == 'ABNORMAL'
        )
        avg_latency = safe_mean([item.latency_seconds for item in items])

        summaries.append(
            {
                'model': model,
                'total': total,
                'correct': correct,
                'accuracy': correct / total if total else 0,
                'normal_total': normal_total,
                'normal_correct': normal_correct,
                'normal_accuracy': normal_correct / normal_total if normal_total else 0,
                'abnormal_total': abnormal_total,
                'abnormal_correct': abnormal_correct,
                'abnormal_accuracy': abnormal_correct / abnormal_total if abnormal_total else 0,
                'avg_latency_seconds': avg_latency,
            }
        )

    summaries.sort(key=lambda row: (-row['accuracy'], row['model']))
    return summaries


def write_predictions_csv(path: Path, results: list[Prediction]) -> None:
    with path.open('w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow([
            'model',
            'file_name',
            'true_label',
            'predicted_label',
            'confidence',
            'correct',
            'latency_seconds',
            'note',
            'raw_response',
        ])
        for item in results:
            writer.writerow([
                item.model,
                item.file_name,
                item.true_label,
                item.predicted_label,
                '' if item.confidence is None else f'{item.confidence:.2f}',
                item.correct,
                '' if math.isnan(item.latency_seconds) else f'{item.latency_seconds:.3f}',
                item.note,
                item.raw_response,
            ])


def load_predictions_csv(paths: list[Path]) -> list[Prediction]:
    loaded: list[Prediction] = []
    for path in paths:
        with path.open('r', newline='', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                latency_text = (row.get('latency_seconds') or '').strip()
                confidence_text = (row.get('confidence') or '').strip()
                loaded.append(
                    Prediction(
                        model=row.get('model', ''),
                        file_name=row.get('file_name', ''),
                        true_label=row.get('true_label', ''),
                        predicted_label=row.get('predicted_label', ''),
                        confidence=float(confidence_text) if confidence_text else None,
                        correct=str(row.get('correct', '')).strip().lower() == 'true',
                        latency_seconds=float(latency_text) if latency_text else math.nan,
                        raw_response=row.get('raw_response', ''),
                        note=row.get('note', ''),
                    )
                )
    return loaded


def format_percent(value: float) -> str:
    return f'{value * 100:.2f}%'


def write_markdown_report(path: Path, dataset_dir: Path, summaries: list[dict[str, Any]], results: list[Prediction]) -> None:
    timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
    lines = [
        '# Chest X-ray Vision Model Benchmark',
        '',
        f'- Generated at: {timestamp}',
        f'- Dataset directory: {dataset_dir}',
        f'- Ground-truth rule: `IM-*.jpeg` = NORMAL, `person*.jpeg` = ABNORMAL',
        f'- Sample count: {len(results) // max(len(summaries), 1)} per model',
        '',
        '## Summary',
        '',
        '| Model | Accuracy | Normal Accuracy | Abnormal Accuracy | Avg Latency (s) | Correct / Total |',
        '| --- | --- | --- | --- | --- | --- |',
    ]

    for row in summaries:
        avg_latency = '-' if row['avg_latency_seconds'] is None else f"{row['avg_latency_seconds']:.2f}"
        lines.append(
            '| {model} | {accuracy} | {normal_accuracy} | {abnormal_accuracy} | {latency} | {correct}/{total} |'.format(
                model=row['model'],
                accuracy=format_percent(row['accuracy']),
                normal_accuracy=format_percent(row['normal_accuracy']),
                abnormal_accuracy=format_percent(row['abnormal_accuracy']),
                latency=avg_latency,
                correct=row['correct'],
                total=row['total'],
            )
        )

    lines.extend([
        '',
        '## Notes',
        '',
        '- This is a small filename-labeled benchmark, not a clinical validation study.',
        '- The tested models are general-purpose vision-language models, not specialized radiology systems.',
        '- Any model output should be treated as experimental only.',
        '',
        '## Error Cases',
        '',
        '| Model | File | Truth | Prediction | Note |',
        '| --- | --- | --- | --- | --- |',
    ])

    for item in results:
        if not item.correct:
            note = item.note or item.raw_response[:120].replace('\n', ' ')
            lines.append(
                f'| {item.model} | {item.file_name} | {item.true_label} | {item.predicted_label} | {note} |'
            )

    path.write_text('\n'.join(lines) + '\n', encoding='utf-8')


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description='Benchmark chest X-ray models on filename-labeled images.')
    parser.add_argument(
        '--dataset-dir',
        default=str(Path(__file__).resolve().parent),
        help='Directory containing IM-*.jpeg and person*.jpeg images.',
    )
    parser.add_argument(
        '--backend',
        choices=('ollama', 'torchxrayvision'),
        default='ollama',
        help='Inference backend to use.',
    )
    parser.add_argument(
        '--models',
        nargs='+',
        help='Model names to benchmark. Use Ollama model names or TorchXRayVision weight names.',
    )
    parser.add_argument(
        '--input-csv',
        nargs='*',
        default=[],
        help='Existing prediction CSV files to merge into the final summary.',
    )
    parser.add_argument(
        '--timeout-seconds',
        type=int,
        default=180,
        help='Per-image inference timeout for network backends such as Ollama.',
    )
    parser.add_argument(
        '--output-prefix',
        default='xray_benchmark',
        help='Prefix for the generated CSV and Markdown files.',
    )
    parser.add_argument(
        '--limit',
        type=int,
        default=0,
        help='Limit the number of samples for a quick smoke test. 0 means use all samples.',
    )
    parser.add_argument(
        '--device',
        choices=('cpu', 'cuda'),
        default='cpu',
        help='Execution device for the TorchXRayVision backend.',
    )
    parser.add_argument(
        '--abnormal-pathologies',
        nargs='+',
        default=list(DEFAULT_ABNORMAL_PATHOLOGIES),
        help='TorchXRayVision pathology outputs treated as abnormal evidence.',
    )
    parser.add_argument(
        '--threshold',
        type=float,
        default=0.5,
        help='TorchXRayVision decision threshold after operating-point normalization.',
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    dataset_dir = Path(args.dataset_dir).resolve()
    existing_csvs = [Path(value).resolve() for value in args.input_csv]

    if not args.models and not existing_csvs:
        raise SystemExit('Provide --models for inference and/or --input-csv for report aggregation.')

    results: list[Prediction] = load_predictions_csv(existing_csvs)

    samples: list[Sample] = []
    if args.models:
        samples = discover_samples(dataset_dir)
        if args.limit > 0:
            samples = samples[: args.limit]

    abnormal_pathologies = tuple(args.abnormal_pathologies)

    for model in args.models or []:
        if args.backend == 'ollama':
            results.extend(benchmark_ollama_model(model, samples, args.timeout_seconds))
        else:
            results.extend(
                benchmark_torchxrayvision_model(
                    model,
                    samples,
                    args.device,
                    abnormal_pathologies,
                    args.threshold,
                )
            )

    if not results:
        raise SystemExit('No benchmark results available to write.')

    summaries = summarize(results)
    csv_path = dataset_dir / f'{args.output_prefix}_predictions.csv'
    md_path = dataset_dir / f'{args.output_prefix}_report.md'
    write_predictions_csv(csv_path, results)
    write_markdown_report(md_path, dataset_dir, summaries, results)

    print(f'Wrote predictions to {csv_path}')
    print(f'Wrote report to {md_path}')
    print(json.dumps(summaries, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())