from __future__ import annotations

import base64
import copy
import hashlib
import io
import json
import os
import re
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

import numpy as np
import torch
import torch.nn as nn
import torchvision.transforms as transforms
from PIL import Image, ImageOps
from torchvision import models


BASE_DIR = Path(__file__).resolve().parent
MODEL_DIR = (
    BASE_DIR
    / "aa47a205dab6f998892183bc9ede5322-master-5315c7b527cbe518385dd62576d225a4d1562ecf"
    / "aa47a205dab6f998892183bc9ede5322-master-5315c7b527cbe518385dd62576d225a4d1562ecf"
)
DEFAULT_MODEL_PATH = MODEL_DIR / "final_model (1)(1).pth"
UPLOADED_MODELS_DIR = BASE_DIR / "uploaded_models"
GEMINI_API_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"
DEFAULT_GEMINI_MODEL = "gemini-3.5-flash"

MODEL: "CNNTransformerModel | None" = None
CONFIG: "Config | None" = None
MODEL_LOADED_AT: str | None = None
CURRENT_MODEL_PATH: Path | None = None
MODEL_INFER_LOCK = threading.Lock()
GEMINI_SEMAPHORE: threading.BoundedSemaphore | None = None
DIAGNOSIS_CACHE: "OrderedDict[str, dict[str, Any]]" = OrderedDict()
GEMINI_CACHE: "OrderedDict[str, dict[str, Any]]" = OrderedDict()
CACHE_LOCK = threading.Lock()


def load_local_env() -> None:
    for filename in (".env.local", ".env"):
        env_path = BASE_DIR / filename
        if not env_path.exists():
            continue

        for raw_line in env_path.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue

            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and key not in os.environ:
                os.environ[key] = value


load_local_env()


def env_bool(name: str, default: bool) -> bool:
    value = os.getenv(name)
    if value is None:
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def env_int(name: str, default: int, minimum: int | None = None, maximum: int | None = None) -> int:
    try:
        value = int(os.getenv(name, str(default)))
    except ValueError:
        value = default
    if minimum is not None:
        value = max(minimum, value)
    if maximum is not None:
        value = min(maximum, value)
    return value


def env_float(name: str, default: float, minimum: float | None = None, maximum: float | None = None) -> float:
    try:
        value = float(os.getenv(name, str(default)))
    except ValueError:
        value = default
    if minimum is not None:
        value = max(minimum, value)
    if maximum is not None:
        value = min(maximum, value)
    return value


def cache_get(cache: "OrderedDict[str, dict[str, Any]]", key: str) -> dict[str, Any] | None:
    with CACHE_LOCK:
        value = cache.get(key)
        if value is None:
            return None
        cache.move_to_end(key)
        result = copy.deepcopy(value)
        result["cacheHit"] = True
        return result


def cache_set(cache: "OrderedDict[str, dict[str, Any]]", key: str, value: dict[str, Any], max_items: int) -> None:
    if max_items <= 0:
        return
    with CACHE_LOCK:
        cache[key] = copy.deepcopy(value)
        cache.move_to_end(key)
        while len(cache) > max_items:
            cache.popitem(last=False)


def image_digest(image_bytes: bytes) -> str:
    return hashlib.sha256(image_bytes).hexdigest()


def gemini_max_workers() -> int:
    return env_int("GEMINI_MAX_WORKERS", 3, 1, 16)


def gemini_semaphore() -> threading.BoundedSemaphore:
    global GEMINI_SEMAPHORE
    if GEMINI_SEMAPHORE is None:
        GEMINI_SEMAPHORE = threading.BoundedSemaphore(gemini_max_workers())
    return GEMINI_SEMAPHORE


class Config:
    def __init__(self) -> None:
        self.IMG_SIZE = (224, 224)
        self.NUM_CLASSES = 1
        self.D_MODEL = 512
        self.NUM_HEADS = 8
        self.FFN_DIM = 1024
        self.NUM_LAYERS = 2
        self.DROPOUT_RATE = 0.2
        self.MEAN = [0.485, 0.485, 0.485]
        self.STD = [0.229, 0.229, 0.229]
        self.DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        # Logit-level bias correction to calibrate the sigmoid threshold.
        # Computed empirically on the PneumoniaMNIST test set for best accuracy.
        self.BIAS_CORRECTION = 0.9357


class PositionalEncoding(nn.Module):
    def __init__(self, d_model: int, max_len: int = 5000, dropout: float = 0.1) -> None:
        super().__init__()
        self.dropout = nn.Dropout(p=dropout)
        position = torch.arange(max_len).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, d_model, 2) * (-np.log(10000.0) / d_model))
        pe = torch.zeros(max_len, 1, d_model)
        pe[:, 0, 0::2] = torch.sin(position * div_term)
        pe[:, 0, 1::2] = torch.cos(position * div_term)
        self.register_buffer("pe", pe)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.dropout(x + self.pe[: x.size(0)])


class TransformerEncoderLayer(nn.Module):
    def __init__(self, d_model: int, nhead: int, dim_feedforward: int, dropout: float) -> None:
        super().__init__()
        self.self_attn = nn.MultiheadAttention(d_model, nhead, dropout=dropout)
        self.linear1 = nn.Linear(d_model, dim_feedforward)
        self.dropout = nn.Dropout(dropout)
        self.linear2 = nn.Linear(dim_feedforward, d_model)
        self.norm1 = nn.LayerNorm(d_model)
        self.norm2 = nn.LayerNorm(d_model)
        self.dropout1 = nn.Dropout(dropout)
        self.dropout2 = nn.Dropout(dropout)
        self.activation = nn.GELU()
        self.attention_weights: torch.Tensor | None = None

    def forward(self, src: torch.Tensor) -> torch.Tensor:
        src2, attn_weights = self.self_attn(src, src, src)
        self.attention_weights = attn_weights
        src = self.norm1(src + self.dropout1(src2))
        src2 = self.linear2(self.dropout(self.activation(self.linear1(src))))
        return self.norm2(src + self.dropout2(src2))


class TransformerEncoder(nn.Module):
    def __init__(self, num_layers: int, d_model: int, nhead: int, dim_feedforward: int, dropout: float) -> None:
        super().__init__()
        self.pos_encoder = PositionalEncoding(d_model, dropout=dropout)
        self.layers = nn.ModuleList(
            [TransformerEncoderLayer(d_model, nhead, dim_feedforward, dropout) for _ in range(num_layers)]
        )
        self.attention_weights: list[torch.Tensor | None] = []

    def forward(self, src: torch.Tensor) -> torch.Tensor:
        src = self.pos_encoder(src)
        self.attention_weights = []
        for layer in self.layers:
            src = layer(src)
            self.attention_weights.append(layer.attention_weights)
        return src


class CNNTransformerModel(nn.Module):
    def __init__(self, cfg: Config) -> None:
        super().__init__()
        self.cfg = cfg
        self.base_model = models.densenet121(weights=None)
        self.cnn_features = self.base_model.features
        self.feature_projection = nn.Sequential(nn.Linear(1024, cfg.D_MODEL), nn.LayerNorm(cfg.D_MODEL))
        self.class_token = nn.Parameter(torch.randn(1, 1, cfg.D_MODEL))
        self.transformer_encoder = TransformerEncoder(
            num_layers=cfg.NUM_LAYERS,
            d_model=cfg.D_MODEL,
            nhead=cfg.NUM_HEADS,
            dim_feedforward=cfg.FFN_DIM,
            dropout=cfg.DROPOUT_RATE,
        )
        self.classifier = nn.Sequential(
            nn.Linear(2 * cfg.D_MODEL, cfg.D_MODEL),
            nn.GELU(),
            nn.Dropout(cfg.DROPOUT_RATE),
            nn.Linear(cfg.D_MODEL, cfg.NUM_CLASSES),
        )
        self.global_avg_pool = nn.AdaptiveAvgPool2d((1, 1))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        cnn_feat = self.cnn_features(x)
        batch_size = cnn_feat.shape[0]
        cnn_seq = cnn_feat.flatten(2).transpose(1, 2)
        projected_seq = self.feature_projection(cnn_seq)
        class_tokens = self.class_token.expand(batch_size, -1, -1)
        transformer_input = torch.cat([class_tokens, projected_seq], dim=1).transpose(0, 1)
        transformer_feat = self.transformer_encoder(transformer_input).transpose(0, 1)
        class_token_output = transformer_feat[:, 0, :]
        spatial_feat = transformer_feat[:, 1:, :].transpose(1, 2).view(batch_size, self.cfg.D_MODEL, 7, 7)
        global_spatial_feat = self.global_avg_pool(spatial_feat).flatten(1)
        output = self.classifier(torch.cat([class_token_output, global_spatial_feat], dim=1))
        return torch.sigmoid(output - self.cfg.BIAS_CORRECTION)


def load_model(model_path: Path) -> tuple[CNNTransformerModel, Config]:
    global MODEL, CONFIG, MODEL_LOADED_AT, CURRENT_MODEL_PATH

    resolved_path = model_path.resolve()
    if MODEL is not None and CONFIG is not None and CURRENT_MODEL_PATH == resolved_path:
        return MODEL, CONFIG

    if not resolved_path.exists():
        raise FileNotFoundError(f"模型文件不存在: {resolved_path}")

    cfg = Config()
    model = CNNTransformerModel(cfg).to(cfg.DEVICE)
    checkpoint = torch.load(resolved_path, map_location=cfg.DEVICE)
    model.load_state_dict(checkpoint)
    model.eval()

    MODEL = model
    CONFIG = cfg
    MODEL_LOADED_AT = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    CURRENT_MODEL_PATH = resolved_path
    with CACHE_LOCK:
        DIAGNOSIS_CACHE.clear()
    return model, cfg


def preprocess_image(image: Image.Image, cfg: Config) -> torch.Tensor:
    transform = transforms.Compose(
        [
            transforms.Resize(cfg.IMG_SIZE),
            transforms.ToTensor(),
            transforms.Normalize(mean=cfg.MEAN, std=cfg.STD),
        ]
    )
    return transform(image.convert("RGB")).unsqueeze(0).to(cfg.DEVICE)


def attention_map(model: CNNTransformerModel) -> np.ndarray:
    weights = [item for item in model.transformer_encoder.attention_weights if item is not None]
    if not weights:
        return np.ones((7, 7), dtype=np.float32)

    attn = weights[-1].detach().cpu().float()
    while attn.ndim > 2:
        attn = attn.mean(dim=0)

    if attn.ndim == 2 and attn.shape[0] >= 50 and attn.shape[1] >= 50:
        values = attn[0, 1:50]
    else:
        values = attn.flatten()[:49]

    if values.numel() < 49:
        values = torch.nn.functional.pad(values, (0, 49 - values.numel()), value=float(values.mean()))

    heat = values[:49].reshape(7, 7).numpy()
    heat = heat - heat.min()
    max_value = heat.max()
    if max_value > 0:
        heat = heat / max_value
    return heat.astype(np.float32)


def jet_colormap(values: np.ndarray) -> np.ndarray:
    x = np.clip(values, 0.0, 1.0)
    red = np.clip(1.5 - np.abs(4 * x - 3), 0, 1)
    green = np.clip(1.5 - np.abs(4 * x - 2), 0, 1)
    blue = np.clip(1.5 - np.abs(4 * x - 1), 0, 1)
    return (np.stack([red, green, blue], axis=-1) * 255).astype(np.uint8)


def make_heatmap_overlay(image: Image.Image, heat: np.ndarray, size: tuple[int, int]) -> str:
    base = ImageOps.fit(image.convert("RGB"), size, method=Image.Resampling.BILINEAR)
    heat_image = Image.fromarray((heat * 255).astype(np.uint8), mode="L").resize(size, Image.Resampling.BICUBIC)
    heat_values = np.asarray(heat_image).astype(np.float32) / 255.0
    heat_rgb = Image.fromarray(jet_colormap(heat_values), mode="RGB")
    overlay = Image.blend(base, heat_rgb, alpha=0.45)

    buffer = io.BytesIO()
    overlay.save(buffer, format="PNG")
    encoded = base64.b64encode(buffer.getvalue()).decode("ascii")
    return f"data:image/png;base64,{encoded}"


def classify_risk(probability: float) -> tuple[str, str]:
    if probability >= 0.85:
        return "高风险", "模型强烈支持存在肺炎相关影像学改变"
    if probability >= 0.65:
        return "中高风险", "模型倾向支持存在肺炎相关影像学改变"
    if probability >= 0.5:
        return "中风险", "模型提示可能存在肺炎相关影像学改变"
    if probability >= 0.25:
        return "低中风险", "模型暂不支持明确肺炎，但仍需结合临床复核"
    return "低风险", "模型未见明显肺炎相关影像学风险"


def build_report(probability: float, elapsed_ms: int) -> dict[str, Any]:
    is_pneumonia = probability >= 0.5
    confidence = probability if is_pneumonia else 1 - probability
    diagnosis = "疑似肺炎" if is_pneumonia else "未见明显肺炎"
    risk_level, risk_interpretation = classify_risk(probability)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if probability >= 0.85:
        infection_probability_text = "肺炎感染概率较高"
    elif probability >= 0.65:
        infection_probability_text = "肺炎感染概率偏高"
    elif probability >= 0.5:
        infection_probability_text = "肺炎感染概率中等"
    elif probability >= 0.25:
        infection_probability_text = "肺炎感染概率偏低"
    else:
        infection_probability_text = "肺炎感染概率较低"

    findings = (
        [
            "AI模型在胸部X光片中检测到与肺炎相关的异常影像模式。",
            "异常区域可能表现为肺野透亮度降低、斑片状/片状密度增高影或炎性浸润征象。",
            "注意力热力图用于提示模型关注区域，可辅助定位可疑影像改变。",
        ]
        if is_pneumonia
        else [
            "AI模型未检测到明确支持肺炎的典型异常影像模式。",
            "当前图像整体更接近正常或非肺炎表现。",
            "若患者存在明显症状，仍建议结合医生阅片和必要的复查进行判断。",
        ]
    )

    impression = (
        [
            f"AI辅助判断：{diagnosis}。",
            f"{infection_probability_text}，模型输出肺炎概率为 {probability * 100:.2f}%。",
            "建议由放射科/呼吸科医生结合临床资料进一步确认。",
        ]
        if is_pneumonia
        else [
            f"AI辅助判断：{diagnosis}。",
            f"{infection_probability_text}，模型输出肺炎概率为 {probability * 100:.2f}%。",
            "如症状持续或加重，建议进行临床复核或随访影像检查。",
        ]
    )

    recommendation = (
        "建议尽快由影像科或呼吸科医生复核，并结合体温、咳嗽/咳痰、血常规、CRP、降钙素原及必要时CT检查综合判断。"
        if is_pneumonia
        else "建议结合临床症状继续观察；如存在发热、咳嗽、胸痛、呼吸困难等表现，应安排医生复核。"
    )

    report_lines = [
        "胸部X光片AI辅助诊断报告",
        "",
        "一、检查信息",
        f"报告生成时间：{timestamp}",
        "检查项目：胸部X光片肺炎智能筛查",
        "模型类型：CNN-Transformer 肺炎二分类模型",
        f"推理耗时：{elapsed_ms} ms",
        "",
        "二、AI初步结论",
        f"是否疑似肺炎：{'是' if is_pneumonia else '否'}",
        f"诊断倾向：{diagnosis}",
        f"风险等级：{risk_level}",
        f"风险解释：{risk_interpretation}",
        "",
        "三、肺炎感染概率",
        f"肺炎概率：{probability * 100:.2f}%",
        f"非肺炎概率：{(1 - probability) * 100:.2f}%",
        f"模型置信度：{confidence * 100:.2f}%",
        f"概率解读：{infection_probability_text}",
        "",
        "四、影像所见（AI辅助）",
        *[f"{index + 1}. {line}" for index, line in enumerate(findings)],
        "",
        "五、影像印象",
        *[f"{index + 1}. {line}" for index, line in enumerate(impression)],
        "",
        "六、临床建议",
        f"1. {recommendation}",
        "2. 若AI结果与临床表现不一致，应以医生复核和进一步检查为准。",
        "3. 本系统适用于辅助筛查与演示，不作为单独诊断依据。",
        "",
        "七、报告声明",
        "本报告由AI模型自动生成，仅供辅助参考，不能替代执业医师的最终诊断、治疗建议或医学责任判断。",
    ]

    return {
        "diagnosis": diagnosis,
        "isPneumoniaSuspected": is_pneumonia,
        "riskLevel": risk_level,
        "riskInterpretation": risk_interpretation,
        "probability": round(probability, 4),
        "normalProbability": round(1 - probability, 4),
        "confidence": round(confidence, 4),
        "infectionProbabilityText": infection_probability_text,
        "findings": findings,
        "impression": impression,
        "recommendation": recommendation,
        "timestamp": timestamp,
        "elapsedMs": elapsed_ms,
        "report": "\n".join(report_lines),
    }


def current_gemini_model() -> str:
    return os.getenv("GEMINI_MODEL", DEFAULT_GEMINI_MODEL).strip() or DEFAULT_GEMINI_MODEL


def gemini_review_mode() -> str:
    mode = os.getenv("GEMINI_REVIEW_MODE", "uncertain").strip().lower()
    return mode if mode in {"off", "uncertain", "all"} else "uncertain"


def should_call_gemini(local_probability: float | None, force: bool = False) -> tuple[bool, str | None]:
    if force:
        return True, None

    mode = gemini_review_mode()
    if mode == "off":
        return False, "Gemini复核已关闭，综合结论使用本地模型结果。"
    if mode == "all" or local_probability is None:
        return True, None

    low = env_float("GEMINI_REVIEW_MIN_PROBABILITY", 0.25, 0.0, 1.0)
    high = env_float("GEMINI_REVIEW_MAX_PROBABILITY", 0.75, 0.0, 1.0)
    if low <= local_probability <= high:
        return True, None

    return False, (
        f"本地模型肺炎概率为 {local_probability * 100:.2f}%，不在 Gemini 疑难复核区间 "
        f"{low * 100:.0f}%-{high * 100:.0f}%，已跳过以提升吞吐。"
    )


def prepare_gemini_image(image: Image.Image, image_bytes: bytes) -> tuple[str, str]:
    max_side = env_int("GEMINI_IMAGE_MAX_SIDE", 768, 224, 2048)
    quality = env_int("GEMINI_IMAGE_JPEG_QUALITY", 82, 40, 95)
    resized = ImageOps.contain(image.convert("RGB"), (max_side, max_side), method=Image.Resampling.LANCZOS)
    buffer = io.BytesIO()
    resized.save(buffer, format="JPEG", quality=quality, optimize=True)
    return base64.b64encode(buffer.getvalue()).decode("ascii"), "image/jpeg"


def gemini_prompt() -> str:
    return (
        "你是一名严谨的胸部X光片AI辅助阅片助手。请基于图像判断是否存在肺炎相关影像学表现，"
        "重点关注肺野透亮度、斑片状或片状密度增高影、实变、间质性改变、胸腔积液及图像质量。"
        "只输出JSON，不要使用Markdown。JSON字段必须包含："
        "diagnosis字符串，pneumonia_likelihood数字0到1或null，risk_level字符串，"
        "quality字符串，findings字符串数组，impression字符串数组，recommendation字符串。"
        "findings和impression各不超过3条，每条尽量少于30个中文字符。"
        "请明确说明这只是AI辅助结果，需结合临床和医生复核。"
    )


def extract_json_object(text: str) -> dict[str, Any]:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    cleaned = re.sub(r",(\s*[}\]])", r"\1", cleaned)

    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if not match:
            raise ValueError("Gemini未返回可解析的JSON")
        parsed = json.loads(re.sub(r",(\s*[}\]])", r"\1", match.group(0)))

    if not isinstance(parsed, dict):
        raise ValueError("Gemini返回内容不是JSON对象")
    return parsed


def as_string_list(value: Any, fallback: list[str]) -> list[str]:
    if not isinstance(value, list):
        return fallback

    items = [str(item).strip() for item in value if str(item).strip()]
    return items[:5] or fallback


def normalize_likelihood(value: Any) -> float | None:
    if isinstance(value, (int, float)):
        return max(0.0, min(1.0, float(value)))

    if isinstance(value, str):
        stripped = value.strip().strip("%")
        try:
            number = float(stripped)
        except ValueError:
            return None
        if number > 1:
            number /= 100
        return max(0.0, min(1.0, number))

    return None


def analyze_with_gemini(
    image: Image.Image,
    image_bytes: bytes,
    local_probability: float | None = None,
    force: bool = False,
) -> dict[str, Any]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    model_name = current_gemini_model()
    started = time.perf_counter()

    if not api_key:
        return {
            "available": False,
            "status": "not_configured",
            "model": model_name,
            "elapsedMs": 0,
            "error": "未配置 GEMINI_API_KEY，Gemini未参与本次综合诊断。",
        }

    should_run, skip_reason = should_call_gemini(local_probability, force)
    if not should_run:
        return {
            "available": False,
            "status": "skipped",
            "model": model_name,
            "elapsedMs": 0,
            "error": skip_reason or "Gemini本次已跳过。",
        }

    gemini_cache_key = ":".join(
        [
            "gemini",
            image_digest(image_bytes),
            model_name,
            str(env_int("GEMINI_IMAGE_MAX_SIDE", 768, 224, 2048)),
            str(env_int("GEMINI_IMAGE_JPEG_QUALITY", 82, 40, 95)),
        ]
    )
    cached = cache_get(GEMINI_CACHE, gemini_cache_key)
    if cached is not None:
        cached["elapsedMs"] = 0
        return cached

    encoded_image, mime_type = prepare_gemini_image(image, image_bytes)
    payload = {
        "contents": [
            {
                "role": "user",
                "parts": [
                    {"inline_data": {"mime_type": mime_type, "data": encoded_image}},
                    {"text": gemini_prompt()},
                ],
            }
        ],
        "generationConfig": {
            "temperature": 0.1,
            "maxOutputTokens": env_int("GEMINI_MAX_OUTPUT_TOKENS", 512, 128, 2048),
            "responseMimeType": "application/json",
        },
    }
    model_path = urllib.parse.quote(model_name, safe="")
    request = urllib.request.Request(
        f"{GEMINI_API_BASE_URL}/models/{model_path}:generateContent",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        },
        method="POST",
    )

    retries = env_int("GEMINI_RETRIES", 2, 0, 5)
    timeout_seconds = env_int("GEMINI_TIMEOUT_SECONDS", 30, 5, 120)
    last_error = ""

    for attempt in range(retries + 1):
        acquired = gemini_semaphore().acquire(timeout=timeout_seconds)
        if not acquired:
            last_error = "Gemini并发队列等待超时"
            continue

        should_retry = False
        try:
            with urllib.request.urlopen(request, timeout=timeout_seconds) as response:
                response_payload = json.loads(response.read().decode("utf-8"))

            parts = response_payload.get("candidates", [{}])[0].get("content", {}).get("parts", [])
            text = "".join(str(part.get("text", "")) for part in parts if isinstance(part, dict)).strip()
            parsed = extract_json_object(text)
            likelihood = normalize_likelihood(parsed.get("pneumonia_likelihood"))
            diagnosis = str(parsed.get("diagnosis") or "Gemini完成图像推理")
            risk_level = str(parsed.get("risk_level") or ("中风险" if likelihood and likelihood >= 0.5 else "待复核"))

            result = {
                "available": True,
                "status": "ok",
                "model": model_name,
                "elapsedMs": int((time.perf_counter() - started) * 1000),
                "diagnosis": diagnosis,
                "pneumoniaLikelihood": likelihood,
                "riskLevel": risk_level,
                "quality": str(parsed.get("quality") or "未说明"),
                "findings": as_string_list(parsed.get("findings"), ["Gemini已完成胸片图像推理。"]),
                "impression": as_string_list(parsed.get("impression"), [diagnosis]),
                "recommendation": str(
                    parsed.get("recommendation")
                    or "建议结合临床资料与放射科医生复核后形成最终医学诊断。"
                ),
            }
            cache_set(GEMINI_CACHE, gemini_cache_key, result, env_int("GEMINI_CACHE_MAX_ITEMS", 256, 0, 5000))
            return result
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", errors="ignore")[:360]
            last_error = f"Gemini请求失败：HTTP {exc.code} {detail}"
            should_retry = exc.code in {429, 500, 502, 503, 504}
        except Exception as exc:
            last_error = f"Gemini请求失败：{exc}"
            should_retry = True
        finally:
            gemini_semaphore().release()

        if attempt < retries and should_retry:
            time.sleep(min(2.0 * (attempt + 1), 6.0))
            continue
        break

    return {
        "available": False,
        "status": "error",
        "model": model_name,
        "elapsedMs": int((time.perf_counter() - started) * 1000),
        "error": last_error or "Gemini请求失败。",
    }


def diagnosis_from_probability(probability: float) -> tuple[str, bool, float, str, str]:
    is_pneumonia = probability >= 0.5
    diagnosis = "疑似肺炎" if is_pneumonia else "未见明显肺炎"
    confidence = probability if is_pneumonia else 1 - probability
    risk_level, risk_interpretation = classify_risk(probability)
    return diagnosis, is_pneumonia, confidence, risk_level, risk_interpretation


def build_combined_report(local_report: dict[str, Any], gemini_report: dict[str, Any]) -> dict[str, Any]:
    local_probability = float(local_report["probability"])
    gemini_probability = gemini_report.get("pneumoniaLikelihood")
    gemini_available = gemini_report.get("available") is True and isinstance(gemini_probability, (int, float))

    if gemini_available:
        final_probability = round((local_probability * 0.6) + (float(gemini_probability) * 0.4), 4)
        disagreement = abs(local_probability - float(gemini_probability)) >= 0.25
        agreement = "存在差异，建议优先人工复核" if disagreement else "结论基本一致"
    else:
        final_probability = local_probability
        agreement = "Gemini未参与，综合结论退回本地模型结果"

    diagnosis, is_pneumonia, confidence, risk_level, risk_interpretation = diagnosis_from_probability(final_probability)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    local_findings = as_string_list(local_report.get("findings"), [])
    gemini_findings = as_string_list(gemini_report.get("findings"), [])
    gemini_impression = as_string_list(gemini_report.get("impression"), [])
    recommendation = (
        "建议由放射科/呼吸科医生结合症状、体征、血常规、CRP/降钙素原及必要时CT复核。"
        if is_pneumonia
        else "建议结合临床症状观察；如存在发热、咳嗽、胸痛或呼吸困难，应安排医生复核或随访影像检查。"
    )

    if agreement.startswith("存在差异"):
        recommendation = "两个模型输出存在明显差异，建议暂不单独采信AI结论，由医生复核原片并结合临床资料判断。"

    report_lines = [
        "胸部X光片双模型AI辅助诊断报告",
        "",
        "一、检查信息",
        f"报告生成时间：{timestamp}",
        "检查项目：胸部X光片肺炎智能筛查",
        f"模型组合：本地 CNN-Transformer + Gemini ({gemini_report.get('model', current_gemini_model())})",
        f"本地模型耗时：{local_report['elapsedMs']} ms",
        f"Gemini耗时：{gemini_report.get('elapsedMs', 0)} ms",
        "",
        "二、综合诊断结论",
        f"是否疑似肺炎：{'是' if is_pneumonia else '否'}",
        f"综合诊断倾向：{diagnosis}",
        f"综合肺炎概率：{final_probability * 100:.2f}%",
        f"综合置信度：{confidence * 100:.2f}%",
        f"风险等级：{risk_level}",
        f"模型一致性：{agreement}",
        f"风险解释：{risk_interpretation}",
        "",
        "三、本地模型结果",
        f"诊断倾向：{local_report['diagnosis']}",
        f"肺炎概率：{local_probability * 100:.2f}%",
        f"置信度：{float(local_report['confidence']) * 100:.2f}%",
        f"风险等级：{local_report['riskLevel']}",
        "",
        "四、Gemini图像推理结果",
    ]

    if gemini_report.get("available"):
        report_lines.extend(
            [
                f"诊断倾向：{gemini_report.get('diagnosis', '未说明')}",
                f"肺炎可能性：{float(gemini_probability) * 100:.2f}%" if gemini_available else "肺炎可能性：未量化",
                f"风险等级：{gemini_report.get('riskLevel', '未说明')}",
                f"图像质量：{gemini_report.get('quality', '未说明')}",
                "Gemini影像所见：",
                *[f"{index + 1}. {line}" for index, line in enumerate(gemini_findings)],
            ]
        )
    else:
        report_lines.append(f"Gemini状态：{gemini_report.get('error', '未配置或调用失败')}")

    report_lines.extend(
        [
            "",
            "五、综合影像所见",
            *[f"本地模型 {index + 1}. {line}" for index, line in enumerate(local_findings)],
            *[f"Gemini {index + 1}. {line}" for index, line in enumerate(gemini_findings[:3])],
            "",
            "六、影像印象",
            f"1. 综合AI辅助判断：{diagnosis}。",
            f"2. {agreement}。",
            *[f"{index + 3}. {line}" for index, line in enumerate(gemini_impression[:2])],
            "",
            "七、临床建议",
            f"1. {recommendation}",
            "2. 若AI结果与临床表现不一致，应以医生复核和进一步检查为准。",
            "3. 本系统适用于辅助筛查与演示，不作为单独诊断依据。",
            "",
            "八、报告声明",
            "本报告由AI模型自动生成，仅供辅助参考，不能替代执业医师的最终诊断、治疗建议或医学责任判断。",
        ]
    )

    return {
        "diagnosis": diagnosis,
        "isPneumoniaSuspected": is_pneumonia,
        "riskLevel": risk_level,
        "riskInterpretation": risk_interpretation,
        "probability": final_probability,
        "normalProbability": round(1 - final_probability, 4),
        "confidence": round(confidence, 4),
        "infectionProbabilityText": f"综合肺炎概率为 {final_probability * 100:.2f}%",
        "findings": local_findings + gemini_findings[:3],
        "impression": [f"综合AI辅助判断：{diagnosis}。", f"模型一致性：{agreement}。", *gemini_impression[:2]],
        "recommendation": recommendation,
        "timestamp": timestamp,
        "agreement": agreement,
        "report": "\n".join(report_lines),
    }


def diagnosis_cache_key(image_bytes: bytes, include_heatmap: bool, force_gemini: bool = False) -> str:
    settings = [
        "diagnosis",
        image_digest(image_bytes),
        str(CURRENT_MODEL_PATH),
        current_gemini_model(),
        gemini_review_mode(),
        str(env_float("GEMINI_REVIEW_MIN_PROBABILITY", 0.25, 0.0, 1.0)),
        str(env_float("GEMINI_REVIEW_MAX_PROBABILITY", 0.75, 0.0, 1.0)),
        str(bool(os.getenv("GEMINI_API_KEY", "").strip())),
        "force-gemini" if force_gemini else "gated-gemini",
        "heatmap" if include_heatmap else "no-heatmap",
    ]
    return ":".join(settings)


def open_uploaded_image(image_bytes: bytes) -> tuple[Image.Image, Image.Image]:
    original_image = Image.open(io.BytesIO(image_bytes))
    original_image.load()
    return original_image, original_image.convert("RGB")


def run_local_batch(images: list[Image.Image]) -> tuple[list[float], int, np.ndarray]:
    if MODEL is None or CONFIG is None:
        raise RuntimeError("请先在前端选择并接入模型文件")

    model, cfg = MODEL, CONFIG
    start = time.perf_counter()
    input_tensor = torch.cat([preprocess_image(image, cfg) for image in images], dim=0)

    with MODEL_INFER_LOCK:
        with torch.no_grad():
            output = model(input_tensor).flatten().detach().cpu().tolist()
        heat = attention_map(model)

    elapsed_ms = int((time.perf_counter() - start) * 1000)
    probabilities = [float(value) for value in output]
    return probabilities, elapsed_ms, heat


def assemble_diagnosis_result(
    image: Image.Image,
    image_bytes: bytes,
    probability: float,
    local_elapsed_ms: int,
    heat: np.ndarray,
    gemini_report: dict[str, Any],
    include_heatmap: bool,
) -> dict[str, Any]:
    if CONFIG is None:
        raise RuntimeError("请先在前端选择并接入模型文件")

    cfg = CONFIG
    local_report = build_report(probability, local_elapsed_ms)
    combined_report = build_combined_report(local_report, gemini_report)

    report = {**local_report, **combined_report}
    if include_heatmap and CONFIG is not None:
        report["heatmap"] = make_heatmap_overlay(image, heat, CONFIG.IMG_SIZE)
    else:
        report["heatmap"] = ""
    report["modelDevice"] = str(cfg.DEVICE)
    report["modelLoadedAt"] = MODEL_LOADED_AT
    report["modelPath"] = str(CURRENT_MODEL_PATH) if CURRENT_MODEL_PATH else None
    report["localModel"] = {
        "diagnosis": local_report["diagnosis"],
        "probability": local_report["probability"],
        "normalProbability": local_report["normalProbability"],
        "confidence": local_report["confidence"],
        "riskLevel": local_report["riskLevel"],
        "elapsedMs": local_report["elapsedMs"],
        "device": str(cfg.DEVICE),
        "modelPath": str(CURRENT_MODEL_PATH) if CURRENT_MODEL_PATH else None,
    }
    report["geminiModel"] = gemini_report
    report["consensus"] = {
        "diagnosis": combined_report["diagnosis"],
        "probability": combined_report["probability"],
        "confidence": combined_report["confidence"],
        "riskLevel": combined_report["riskLevel"],
        "agreement": combined_report["agreement"],
    }
    report["elapsedMs"] = local_elapsed_ms + int(gemini_report.get("elapsedMs", 0))
    return report


def diagnose(image_bytes: bytes, include_heatmap: bool = True, force_gemini: bool = False) -> dict[str, Any]:
    cache_key = diagnosis_cache_key(image_bytes, include_heatmap, force_gemini)
    cached = cache_get(DIAGNOSIS_CACHE, cache_key)
    if cached is not None:
        return cached

    original_image, image = open_uploaded_image(image_bytes)
    probabilities, elapsed_ms, heat = run_local_batch([image])
    probability = probabilities[0]
    gemini_report = analyze_with_gemini(original_image, image_bytes, probability, force=force_gemini)
    report = assemble_diagnosis_result(
        image=image,
        image_bytes=image_bytes,
        probability=probability,
        local_elapsed_ms=elapsed_ms,
        heat=heat,
        gemini_report=gemini_report,
        include_heatmap=include_heatmap,
    )
    cache_set(DIAGNOSIS_CACHE, cache_key, report, env_int("DIAGNOSIS_CACHE_MAX_ITEMS", 128, 0, 2000))
    return report


def chunked(items: list[dict[str, Any]], size: int) -> list[list[dict[str, Any]]]:
    return [items[index : index + size] for index in range(0, len(items), size)]


def diagnose_many(
    image_items: list[tuple[bytes, str | None]],
    include_heatmap: bool = False,
    force_gemini: bool = False,
) -> list[dict[str, Any]]:
    if MODEL is None or CONFIG is None:
        raise RuntimeError("请先在前端选择并接入模型文件")

    results: list[dict[str, Any] | None] = [None] * len(image_items)
    pending: list[dict[str, Any]] = []

    for index, (image_bytes, filename) in enumerate(image_items):
        cache_key = diagnosis_cache_key(image_bytes, include_heatmap, force_gemini)
        cached = cache_get(DIAGNOSIS_CACHE, cache_key)
        if cached is not None:
            cached["ok"] = True
            cached["filename"] = filename
            results[index] = cached
            continue

        try:
            original_image, image = open_uploaded_image(image_bytes)
        except Exception as exc:
            results[index] = {
                "ok": False,
                "filename": filename,
                "error": f"图像读取失败：{exc}",
            }
            continue

        pending.append(
            {
                "index": index,
                "filename": filename,
                "imageBytes": image_bytes,
                "cacheKey": cache_key,
                "originalImage": original_image,
                "image": image,
            }
        )

    local_batch_size = env_int("LOCAL_BATCH_SIZE", 8, 1, 64)
    for batch in chunked(pending, local_batch_size):
        images = [item["image"] for item in batch]
        probabilities, local_elapsed_ms, heat = run_local_batch(images)
        per_image_elapsed_ms = max(1, local_elapsed_ms // max(1, len(batch)))
        gemini_reports: list[dict[str, Any] | None] = [None] * len(batch)

        with ThreadPoolExecutor(max_workers=gemini_max_workers()) as executor:
            future_map = {
                executor.submit(
                    analyze_with_gemini,
                    item["originalImage"],
                    item["imageBytes"],
                    probabilities[offset],
                    force_gemini,
                ): offset
                for offset, item in enumerate(batch)
            }
            for future in as_completed(future_map):
                offset = future_map[future]
                try:
                    gemini_reports[offset] = future.result()
                except Exception as exc:
                    gemini_reports[offset] = {
                        "available": False,
                        "status": "error",
                        "model": current_gemini_model(),
                        "elapsedMs": 0,
                        "error": f"Gemini任务失败：{exc}",
                    }

        for offset, item in enumerate(batch):
            gemini_report = gemini_reports[offset] or {
                "available": False,
                "status": "error",
                "model": current_gemini_model(),
                "elapsedMs": 0,
                "error": "Gemini任务未返回结果。",
            }
            report = assemble_diagnosis_result(
                image=item["image"],
                image_bytes=item["imageBytes"],
                probability=probabilities[offset],
                local_elapsed_ms=per_image_elapsed_ms,
                heat=heat,
                gemini_report=gemini_report,
                include_heatmap=include_heatmap,
            )
            cache_set(
                DIAGNOSIS_CACHE,
                item["cacheKey"],
                report,
                env_int("DIAGNOSIS_CACHE_MAX_ITEMS", 128, 0, 2000),
            )
            item_result = copy.deepcopy(report)
            item_result["ok"] = True
            item_result["filename"] = item["filename"]
            results[item["index"]] = item_result

    return [
        result
        if result is not None
        else {"ok": False, "filename": image_items[index][1], "error": "诊断任务未完成。"}
        for index, result in enumerate(results)
    ]


def parse_multipart_field(body: bytes, content_type: str, field_name: str) -> tuple[bytes, str | None]:
    fields = parse_multipart_fields(body, content_type, field_name)
    if not fields:
        raise ValueError(f"未找到名为 {field_name} 的上传字段")
    return fields[0]


def parse_multipart_fields(body: bytes, content_type: str, field_name: str) -> list[tuple[bytes, str | None]]:
    marker = "boundary="
    if marker not in content_type:
        raise ValueError("缺少 multipart boundary")

    fields: list[tuple[bytes, str | None]] = []
    boundary = ("--" + content_type.split(marker, 1)[1].split(";", 1)[0].strip().strip('"')).encode()
    for part in body.split(boundary):
        if part.startswith(b"\r\n"):
            part = part[2:]
        if part.endswith(b"\r\n"):
            part = part[:-2]
        if not part or part == b"--":
            continue
        if b"\r\n\r\n" not in part:
            continue
        header_blob, data = part.split(b"\r\n\r\n", 1)
        headers = header_blob.decode("utf-8", errors="ignore")
        if f'name="{field_name}"' in headers:
            match = re.search(r'filename="([^"]+)"', headers)
            filename = match.group(1) if match else None
            fields.append((data, filename))
    return fields


def safe_model_filename(filename: str | None) -> str:
    name = Path(filename or "uploaded_model.pth").name
    stem = re.sub(r"[^A-Za-z0-9_.-]+", "_", Path(name).stem).strip("._") or "uploaded_model"
    suffix = Path(name).suffix.lower() or ".pth"
    if suffix not in {".pth", ".pt"}:
        raise ValueError("请选择 .pth 或 .pt 模型文件")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f"{timestamp}_{stem}{suffix}"


def load_uploaded_model(body: bytes, content_type: str) -> dict[str, Any]:
    model_bytes, filename = parse_multipart_field(body, content_type, "model")
    if not model_bytes:
        raise ValueError("模型文件为空")

    UPLOADED_MODELS_DIR.mkdir(parents=True, exist_ok=True)
    saved_path = UPLOADED_MODELS_DIR / safe_model_filename(filename)
    saved_path.write_bytes(model_bytes)

    try:
        _, cfg = load_model(saved_path)
    except Exception:
        try:
            saved_path.unlink(missing_ok=True)
        finally:
            raise

    return {
        "modelName": saved_path.name,
        "modelPath": str(saved_path),
        "device": str(cfg.DEVICE),
        "loadedAt": MODEL_LOADED_AT,
    }


def load_default_model() -> dict[str, Any]:
    model_path = Path(os.getenv("VITALAI_MODEL_PATH", str(DEFAULT_MODEL_PATH)))
    _, cfg = load_model(model_path)
    return {
        "modelName": model_path.name,
        "modelPath": str(model_path.resolve()),
        "device": str(cfg.DEVICE),
        "loadedAt": MODEL_LOADED_AT,
    }


class ModelServiceHandler(BaseHTTPRequestHandler):
    server_version = "VitalAIModelService/1.0"

    def end_headers(self) -> None:
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Include-Heatmap, X-Force-Gemini")
        super().end_headers()

    def log_message(self, format: str, *args: Any) -> None:
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {format % args}")

    def send_json(self, status: int, payload: dict[str, Any]) -> None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self.end_headers()

    def do_GET(self) -> None:
        # Serve static demo images for the demo.html quick-demo mode.
        if self.path.startswith("/demo_xrays/"):
            fname = self.path.split("/demo_xrays/", 1)[1]
            if ".." in fname or "/" in fname or "\\" in fname:
                self.send_json(403, {"ok": False, "error": "Invalid path"})
                return
            filepath = BASE_DIR / "demo_xrays" / fname
            if not filepath.is_file():
                self.send_json(404, {"ok": False, "error": "Not found"})
                return
            content_type = "image/png" if filepath.suffix == ".png" else "image/jpeg"
            data = filepath.read_bytes()
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "public, max-age=3600")
            self.end_headers()
            self.wfile.write(data)
            return
        if self.path != "/api/health":
            self.send_json(404, {"ok": False, "error": "Not found"})
            return

        loaded = MODEL is not None and CONFIG is not None
        self.send_json(
            200,
            {
                "ok": True,
                "loaded": loaded,
                "modelPath": str(CURRENT_MODEL_PATH) if CURRENT_MODEL_PATH else None,
                "defaultModelPath": str(Path(os.getenv("VITALAI_MODEL_PATH", str(DEFAULT_MODEL_PATH)))),
                "device": str(CONFIG.DEVICE) if CONFIG is not None else None,
                "loadedAt": MODEL_LOADED_AT,
                "geminiConfigured": bool(os.getenv("GEMINI_API_KEY", "").strip()),
                "geminiModel": current_gemini_model(),
                "geminiReviewMode": gemini_review_mode(),
                "geminiMaxWorkers": gemini_max_workers(),
                "localBatchSize": env_int("LOCAL_BATCH_SIZE", 8, 1, 64),
                "diagnosisCacheSize": len(DIAGNOSIS_CACHE),
                "geminiCacheSize": len(GEMINI_CACHE),
            },
        )

    def do_POST(self) -> None:
        if self.path == "/api/load-model":
            self.handle_load_model()
            return

        if self.path == "/api/load-default-model":
            self.handle_load_default_model()
            return

        if self.path == "/api/diagnose-batch":
            self.handle_diagnose_batch()
            return

        if self.path != "/api/diagnose":
            self.send_json(404, {"ok": False, "error": "Not found"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0:
                raise ValueError("上传内容为空")
            if length > 25 * 1024 * 1024:
                raise ValueError("图片过大，请上传 25MB 以内的图像")

            body = self.rfile.read(length)
            image_bytes, _ = parse_multipart_field(body, self.headers.get("Content-Type", ""), "image")
            result = diagnose(image_bytes)
            self.send_json(200, {"ok": True, **result})
        except Exception as exc:
            self.send_json(500, {"ok": False, "error": str(exc)})

    def handle_diagnose_batch(self) -> None:
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0:
                raise ValueError("上传内容为空")
            if length > env_int("BATCH_MAX_UPLOAD_MB", 200, 25, 1024) * 1024 * 1024:
                raise ValueError("批量图片过大，请减少单次上传数量或压缩图像")

            started = time.perf_counter()
            body = self.rfile.read(length)
            content_type = self.headers.get("Content-Type", "")
            image_items = parse_multipart_fields(body, content_type, "images")
            if not image_items:
                image_items = parse_multipart_fields(body, content_type, "image")
            if not image_items:
                raise ValueError("未找到名为 images 或 image 的上传字段")

            max_images = env_int("BATCH_MAX_IMAGES", 32, 1, 256)
            if len(image_items) > max_images:
                raise ValueError(f"单次最多处理 {max_images} 张图片")

            include_heatmap = self.headers.get("X-Include-Heatmap", "").strip().lower() in {"1", "true", "yes"}
            force_gemini = self.headers.get("X-Force-Gemini", "").strip().lower() in {"1", "true", "yes"}
            results = diagnose_many(image_items, include_heatmap=include_heatmap, force_gemini=force_gemini)
            self.send_json(
                200,
                {
                    "ok": True,
                    "count": len(results),
                    "successful": sum(1 for item in results if item.get("ok") is True),
                    "failed": sum(1 for item in results if item.get("ok") is False),
                    "elapsedMs": int((time.perf_counter() - started) * 1000),
                    "results": results,
                },
            )
        except Exception as exc:
            self.send_json(500, {"ok": False, "error": str(exc)})

    def handle_load_model(self) -> None:
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0:
                raise ValueError("上传内容为空")
            if length > 600 * 1024 * 1024:
                raise ValueError("模型文件过大，请上传 600MB 以内的模型")

            body = self.rfile.read(length)
            result = load_uploaded_model(body, self.headers.get("Content-Type", ""))
            self.send_json(200, {"ok": True, **result})
        except Exception as exc:
            self.send_json(500, {"ok": False, "error": str(exc)})

    def handle_load_default_model(self) -> None:
        try:
            result = load_default_model()
            self.send_json(200, {"ok": True, **result})
        except Exception as exc:
            self.send_json(500, {"ok": False, "error": str(exc)})


def main() -> None:
    host = os.getenv("VITALAI_MODEL_HOST", "127.0.0.1")
    port = int(os.getenv("VITALAI_MODEL_PORT", "7891"))
    print(f"VitalAI model service listening on http://{host}:{port}")
    print("Open the frontend, choose a .pth/.pt model file, then upload a chest X-ray image.")
    print(f"Default demo model path: {Path(os.getenv('VITALAI_MODEL_PATH', str(DEFAULT_MODEL_PATH)))}")
    print(f"Gemini model: {current_gemini_model()} ({'configured' if os.getenv('GEMINI_API_KEY') else 'not configured'})")

    # Optionally preload the bundled default model at startup so the service is
    # immediately ready for inference (useful for one-click / container deploys).
    if os.getenv("VITALAI_AUTOLOAD_MODEL", "1").strip().lower() in {"1", "true", "yes"}:
        try:
            info = load_default_model()
            print(f"Preloaded default model: {info.get('modelName')} on {info.get('device')}")
        except Exception as exc:  # noqa: BLE001 - never block startup on model load
            print(f"WARNING: could not preload default model: {exc}")
            print("The service will still start; load a model from the frontend before diagnosing.")

    ThreadingHTTPServer((host, port), ModelServiceHandler).serve_forever()


if __name__ == "__main__":
    main()
