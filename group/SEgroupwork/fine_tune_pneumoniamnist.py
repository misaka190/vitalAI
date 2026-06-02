from __future__ import annotations

import argparse
import hashlib
import random
import time
import urllib.request
from pathlib import Path

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

import model_service


DATA_URL = "https://zenodo.org/records/10519652/files/pneumoniamnist.npz?download=1"
DATA_MD5 = "28209eda62fecd6e6a2d98b1501bb15f"


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Fine-tune the CNN-Transformer pneumonia model on PneumoniaMNIST.")
    parser.add_argument("--base-model", type=Path, default=model_service.DEFAULT_MODEL_PATH)
    parser.add_argument("--data-path", type=Path, default=Path("data/pneumoniamnist.npz"))
    parser.add_argument("--output", type=Path, default=Path("trained_models/pneumonia_finetuned_medmnist.pth"))
    parser.add_argument("--epochs", type=int, default=25)
    parser.add_argument("--batch-size", type=int, default=64)
    parser.add_argument("--lr", type=float, default=3e-4)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--max-train", type=int, default=0, help="Use 0 for all training samples.")
    parser.add_argument("--max-val", type=int, default=0, help="Use 0 for all validation samples.")
    parser.add_argument("--max-test", type=int, default=0, help="Use 0 for all test samples.")
    return parser.parse_args()


def md5(path: Path) -> str:
    digest = hashlib.md5()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def ensure_dataset(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and md5(path) == DATA_MD5:
        return

    print(f"Downloading PneumoniaMNIST to {path} ...")
    urllib.request.urlretrieve(DATA_URL, path)
    actual_md5 = md5(path)
    if actual_md5 != DATA_MD5:
        raise RuntimeError(f"Dataset MD5 mismatch: expected {DATA_MD5}, got {actual_md5}")


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)


def to_tensor(images: np.ndarray, labels: np.ndarray, limit: int) -> tuple[torch.Tensor, torch.Tensor]:
    if limit and limit < len(images):
        indices = np.arange(len(images))
        np.random.shuffle(indices)
        indices = indices[:limit]
        images = images[indices]
        labels = labels[indices]

    x = torch.from_numpy(images).float() / 255.0
    if x.ndim == 3:
        x = x.unsqueeze(1)
    elif x.ndim == 4 and x.shape[-1] in (1, 3):
        x = x.permute(0, 3, 1, 2)
    if x.shape[1] == 1:
        x = x.repeat(1, 3, 1, 1)

    y = torch.from_numpy(labels.reshape(-1)).float().unsqueeze(1)
    return x, y


def normalize_batch(x: torch.Tensor, cfg: model_service.Config) -> torch.Tensor:
    x = F.interpolate(x, size=cfg.IMG_SIZE, mode="bilinear", align_corners=False)
    mean = torch.tensor(cfg.MEAN, dtype=x.dtype, device=x.device).view(1, 3, 1, 1)
    std = torch.tensor(cfg.STD, dtype=x.dtype, device=x.device).view(1, 3, 1, 1)
    return (x - mean) / std


def extract_combined_features(model: model_service.CNNTransformerModel, x: torch.Tensor) -> torch.Tensor:
    cnn_feat = model.cnn_features(x)
    batch_size = cnn_feat.shape[0]
    cnn_seq = cnn_feat.flatten(2).transpose(1, 2)
    projected_seq = model.feature_projection(cnn_seq)
    class_tokens = model.class_token.expand(batch_size, -1, -1)
    transformer_input = torch.cat([class_tokens, projected_seq], dim=1).transpose(0, 1)
    transformer_feat = model.transformer_encoder(transformer_input).transpose(0, 1)
    class_token_output = transformer_feat[:, 0, :]
    spatial_feat = transformer_feat[:, 1:, :].transpose(1, 2).view(batch_size, model.cfg.D_MODEL, 7, 7)
    global_spatial_feat = model.global_avg_pool(spatial_feat).flatten(1)
    return torch.cat([class_token_output, global_spatial_feat], dim=1)


def cache_features(
    model: model_service.CNNTransformerModel,
    cfg: model_service.Config,
    images: torch.Tensor,
    labels: torch.Tensor,
    batch_size: int,
    split_name: str,
) -> tuple[torch.Tensor, torch.Tensor]:
    features = []
    model.eval()
    total = len(images)
    start = time.perf_counter()
    with torch.no_grad():
        for offset in range(0, total, batch_size):
            batch = images[offset : offset + batch_size].to(cfg.DEVICE)
            batch = normalize_batch(batch, cfg)
            feat = extract_combined_features(model, batch).cpu()
            features.append(feat)
            done = min(offset + batch_size, total)
            print(f"{split_name}: cached {done}/{total} feature vectors", end="\r")
    print(f"{split_name}: cached {total}/{total} feature vectors in {time.perf_counter() - start:.1f}s")
    return torch.cat(features, dim=0), labels.cpu()


def metrics_from_logits(logits: torch.Tensor, y: torch.Tensor) -> dict[str, float]:
    prob = torch.sigmoid(logits)
    pred = (prob > 0.5).float()
    tp = ((pred == 1) & (y == 1)).sum().item()
    tn = ((pred == 0) & (y == 0)).sum().item()
    fp = ((pred == 1) & (y == 0)).sum().item()
    fn = ((pred == 0) & (y == 1)).sum().item()
    total = max(1, len(y))
    precision = tp / max(1, tp + fp)
    recall = tp / max(1, tp + fn)
    specificity = tn / max(1, tn + fp)
    return {
        "accuracy": (tp + tn) / total,
        "precision": precision,
        "recall": recall,
        "specificity": specificity,
        "f1": 2 * precision * recall / max(1e-8, precision + recall),
    }


def evaluate_head(classifier: nn.Module, features: torch.Tensor, labels: torch.Tensor) -> dict[str, float]:
    classifier.eval()
    with torch.no_grad():
        logits = classifier(features)
    return metrics_from_logits(logits, labels)


def train_classifier(
    classifier: nn.Module,
    train_x: torch.Tensor,
    train_y: torch.Tensor,
    val_x: torch.Tensor,
    val_y: torch.Tensor,
    epochs: int,
    batch_size: int,
    lr: float,
) -> tuple[nn.Module, dict[str, float]]:
    classifier = classifier.cpu()
    train_x = train_x.cpu()
    train_y = train_y.cpu()
    val_x = val_x.cpu()
    val_y = val_y.cpu()

    pos = train_y.sum().item()
    neg = len(train_y) - pos
    pos_weight = torch.tensor([neg / max(1.0, pos)])
    optimizer = torch.optim.AdamW(classifier.parameters(), lr=lr, weight_decay=1e-4)
    criterion = nn.BCEWithLogitsLoss(pos_weight=pos_weight)

    best_state = {key: value.detach().clone() for key, value in classifier.state_dict().items()}
    best_metrics = evaluate_head(classifier, val_x, val_y)
    best_score = best_metrics["f1"]

    for epoch in range(1, epochs + 1):
        classifier.train()
        indices = torch.randperm(len(train_x))
        total_loss = 0.0
        for offset in range(0, len(train_x), batch_size):
            batch_indices = indices[offset : offset + batch_size]
            logits = classifier(train_x[batch_indices])
            loss = criterion(logits, train_y[batch_indices])
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            total_loss += loss.item() * len(batch_indices)

        val_metrics = evaluate_head(classifier, val_x, val_y)
        if val_metrics["f1"] > best_score:
            best_score = val_metrics["f1"]
            best_metrics = val_metrics
            best_state = {key: value.detach().clone() for key, value in classifier.state_dict().items()}

        print(
            f"epoch {epoch:02d} "
            f"loss={total_loss / len(train_x):.4f} "
            f"val_acc={val_metrics['accuracy']:.4f} "
            f"val_recall={val_metrics['recall']:.4f} "
            f"val_f1={val_metrics['f1']:.4f}"
        )

    classifier.load_state_dict(best_state)
    return classifier, best_metrics


def main() -> None:
    args = parse_args()
    set_seed(args.seed)
    ensure_dataset(args.data_path)

    data = np.load(args.data_path)
    train_images, train_labels = to_tensor(data["train_images"], data["train_labels"], args.max_train)
    val_images, val_labels = to_tensor(data["val_images"], data["val_labels"], args.max_val)
    test_images, test_labels = to_tensor(data["test_images"], data["test_labels"], args.max_test)

    print(f"train={len(train_images)} val={len(val_images)} test={len(test_images)}")
    model, cfg = model_service.load_model(args.base_model)

    train_features, train_y = cache_features(model, cfg, train_images, train_labels, args.batch_size, "train")
    val_features, val_y = cache_features(model, cfg, val_images, val_labels, args.batch_size, "val")
    test_features, test_y = cache_features(model, cfg, test_images, test_labels, args.batch_size, "test")

    baseline_val = evaluate_head(model.classifier.cpu(), val_features, val_y)
    baseline_test = evaluate_head(model.classifier.cpu(), test_features, test_y)
    print(f"baseline_val={baseline_val}")
    print(f"baseline_test={baseline_test}")

    tuned_classifier, best_val = train_classifier(
        model.classifier,
        train_features,
        train_y,
        val_features,
        val_y,
        args.epochs,
        args.batch_size,
        args.lr,
    )
    model.classifier.load_state_dict(tuned_classifier.state_dict())
    model = model.to(cfg.DEVICE)
    tuned_test = evaluate_head(model.classifier.cpu(), test_features, test_y)

    args.output.parent.mkdir(parents=True, exist_ok=True)
    torch.save(model.state_dict(), args.output)
    print(f"best_val={best_val}")
    print(f"tuned_test={tuned_test}")
    print(f"saved={args.output.resolve()}")


if __name__ == "__main__":
    main()
