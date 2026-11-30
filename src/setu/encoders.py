"""Pinned retrieval encoders with explicit prompts and attention-masked pooling."""

import hashlib
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
MODEL_CONFIG = json.loads((ROOT / "configs/models.json").read_text(encoding="utf-8"))


def model_config(name: str) -> dict:
    if name == "adapted":
        path = ROOT / "artifacts/models/e5-adapter/adapter_model.safetensors"
        return {
            **MODEL_CONFIG["e5"],
            "max_length": 128,
            "adapter_hash": hashlib.sha256(path.read_bytes()).hexdigest(),
        }
    if name not in MODEL_CONFIG:
        raise ValueError("Unknown encoder")
    return MODEL_CONFIG[name]


def retrieval_texts(texts: list[str], model: str, kind: str) -> list[str]:
    if kind not in {"query", "document"}:
        raise ValueError("kind must be query or document")
    if model in {"e5", "adapted"}:
        prefix = "query: " if kind == "query" else "passage: "
    elif model == "nandi":
        prefix = "task: search result | query: " if kind == "query" else "title: none | text: "
    else:
        raise ValueError("Unknown encoder")
    return [prefix + text for text in texts]


def masked_mean(hidden: np.ndarray, mask: np.ndarray) -> np.ndarray:
    counts = mask.sum(axis=1, keepdims=True)
    if np.any(counts == 0):
        raise ValueError("Cannot pool an empty token sequence")
    return (hidden * mask[..., None]).sum(axis=1) / counts


class Encoder:
    def __init__(self, name: str, device: str | None = None):
        import os

        import torch
        from transformers import AutoModel, AutoTokenizer

        torch.set_num_threads(min(6, os.cpu_count() or 1))
        self.name = name
        self.config = model_config(name)
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        common = {
            "revision": self.config["revision"],
            "trust_remote_code": self.config["custom_code"],
        }
        self.tokenizer = AutoTokenizer.from_pretrained(self.config["id"], **common)
        self.model = (
            AutoModel.from_pretrained(
                self.config["id"], dtype=torch.float32, attn_implementation="sdpa", **common
            )
            .to(self.device)
            .eval()
        )
        if name == "adapted":
            from peft import PeftModel

            self.model = PeftModel.from_pretrained(
                self.model, ROOT / "artifacts/models/e5-adapter"
            ).eval()

    def encode(self, texts: list[str], kind: str, batch_size: int = 8) -> np.ndarray:
        import torch
        import torch.nn.functional as F

        if not texts:
            return np.empty((0, self.config["dimension"]), dtype=np.float32)
        result = []
        for start in range(0, len(texts), batch_size):
            prepared = retrieval_texts(texts[start : start + batch_size], self.name, kind)
            inputs = self.tokenizer(
                prepared,
                padding=True,
                truncation=True,
                max_length=self.config["max_length"],
                return_tensors="pt",
            ).to(self.device)
            with torch.inference_mode():
                hidden = self.model(**inputs).last_hidden_state
                mask = inputs["attention_mask"].unsqueeze(-1).to(hidden.dtype)
                pooled = (hidden * mask).sum(1) / mask.sum(1).clamp(min=1)
                result.append(F.normalize(pooled.float(), dim=-1).cpu().numpy())
        return np.concatenate(result).astype(np.float32)

    def close(self) -> None:
        import gc

        import torch

        self.model.to("cpu")
        del self.model
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
