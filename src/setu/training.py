"""Small explicit-negative adaptation experiment, restricted to training families."""

import hashlib
import json
import random
import time

import numpy as np

from setu.data import Dataset, load_dataset, validate_dataset
from setu.encoders import ROOT, Encoder, retrieval_texts
from setu.retrieval import dense_rank


def mine_triples(data: Dataset, doc_vectors: np.ndarray, query_vectors: np.ndarray) -> list[dict]:
    train_families = {q.family_id for q in data.queries if q.split == "train"}
    indices = [i for i, d in enumerate(data.documents) if d.family_id in train_families]
    ids = [data.documents[i].id for i in indices]
    vectors = doc_vectors[indices]
    triples = []
    for i, query in enumerate(data.queries):
        if query.split != "train":
            continue
        ranking = dense_rank(query_vectors[i], vectors, ids, len(ids))
        negatives = [id_ for id_, _ in ranking if id_ not in query.relevant_ids][:2]
        if len(negatives) == 2:
            triples.append(
                {
                    "query_id": query.id,
                    "query": query.text,
                    "variant": query.variant,
                    "positive_ids": query.relevant_ids,
                    "negative_ids": negatives,
                }
            )
    return triples


def contrastive_loss(query, positive, negatives, temperature: float = 0.05):
    import torch
    import torch.nn.functional as F

    if negatives.ndim != 3 or negatives.shape[1] < 1:
        raise ValueError("Explicit negatives are required; accumulation is not negative sharing")
    query, positive = F.normalize(query, dim=-1), F.normalize(positive, dim=-1)
    negatives = F.normalize(negatives, dim=-1)
    positive_score = (query * positive).sum(-1, keepdim=True)
    negative_score = torch.einsum("bd,bnd->bn", query, negatives)
    logits = torch.cat([positive_score, negative_score], dim=1) / temperature
    return F.cross_entropy(
        logits, torch.zeros(query.shape[0], device=query.device, dtype=torch.long)
    )


def run_training(max_steps: int = 40, resume: bool = False) -> dict:
    import torch
    import torch.nn.functional as F
    from peft import LoraConfig, get_peft_model

    from setu.benchmark import cached_embeddings

    random.seed(42)
    np.random.seed(42)
    torch.manual_seed(42)
    data = load_dataset()
    validate_dataset(data)
    doc_vectors, query_vectors, _ = cached_embeddings(data, "e5")
    triples = mine_triples(data, doc_vectors, query_vectors)
    docs = {d.id: d.body for d in data.documents}
    encoder = Encoder("e5")
    encoder.config = {**encoder.config, "max_length": 128}
    # Inspect rather than assume architecture-specific module names.
    targets = sorted(
        {
            name.split(".")[-1]
            for name, _ in encoder.model.named_modules()
            if name.split(".")[-1] in {"query", "value", "q_proj", "v_proj"}
        }
    )
    if not targets:
        raise ValueError("No verified attention projections for adapter")
    model = get_peft_model(
        encoder.model,
        LoraConfig(r=8, lora_alpha=16, target_modules=targets, lora_dropout=0.05, bias="none"),
    )
    model.train()
    optimizer = torch.optim.AdamW([p for p in model.parameters() if p.requires_grad], lr=2e-4)
    checkpoint = ROOT / "artifacts/models/e5-adapter"
    checkpoint.mkdir(parents=True, exist_ok=True)
    state_file = checkpoint / "training-state.pt"
    start_step = 0
    if resume and state_file.exists():
        from peft import set_peft_model_state_dict

        state = torch.load(state_file, map_location=encoder.device, weights_only=True)
        if state["corpus_hash"] != data.corpus_hash:
            raise ValueError("Resume corpus mismatch")
        set_peft_model_state_dict(model, state["adapter"])
        optimizer.load_state_dict(state["optimizer"])
        start_step = state["step"]
        torch.set_rng_state(state["torch_rng"].cpu())
        random.setstate(state["python_rng"])
    started = time.perf_counter()
    log = []
    scaler = torch.amp.GradScaler("cuda", enabled=encoder.device == "cuda")
    # Cycling variants balances scripts even for a short run.
    by_variant = {
        variant: [t for t in triples if t["variant"] == variant]
        for variant in ["english", "hindi", "romanised", "hinglish", "noisy"]
    }
    variants = list(by_variant)

    def pooled(texts, kind):
        inputs = encoder.tokenizer(
            retrieval_texts(texts, "e5", kind),
            padding=True,
            truncation=True,
            max_length=128,
            return_tensors="pt",
        ).to(encoder.device)
        hidden = model(**inputs).last_hidden_state
        mask = inputs["attention_mask"].unsqueeze(-1).to(hidden.dtype)
        return F.normalize(((hidden * mask).sum(1) / mask.sum(1).clamp(min=1)).float(), dim=-1)

    for step in range(start_step, max_steps):
        if time.perf_counter() - started > 90 * 60:
            break
        optimizer.zero_grad(set_to_none=True)
        total_loss = 0.0
        for micro in range(4):
            examples = [
                random.choice(by_variant[variants[(step * 8 + micro * 2 + j) % 5]])
                for j in range(2)
            ]
            with torch.autocast(
                device_type="cuda", dtype=torch.float16, enabled=encoder.device == "cuda"
            ):
                query = pooled([e["query"] for e in examples], "query")
                passages = [
                    docs[id_]
                    for e in examples
                    for id_ in [e["positive_ids"][0], *e["negative_ids"]]
                ]
                values = pooled(passages, "document").reshape(2, 3, -1)
                loss = contrastive_loss(query, values[:, 0], values[:, 1:]) / 4
            scaler.scale(loss).backward()
            total_loss += loss.item()
        scaler.unscale_(optimizer)
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        scaler.step(optimizer)
        scaler.update()
        log.append({"step": step + 1, "loss": total_loss})
        if (step + 1) % 10 == 0:
            print(json.dumps(log[-1]), flush=True)
    model.save_pretrained(checkpoint)
    from peft import get_peft_model_state_dict

    completed_step = log[-1]["step"] if log else start_step
    torch.save(
        {
            "adapter": get_peft_model_state_dict(model),
            "optimizer": optimizer.state_dict(),
            "step": completed_step,
            "corpus_hash": data.corpus_hash,
            "torch_rng": torch.get_rng_state(),
            "python_rng": random.getstate(),
        },
        state_file,
    )
    adapter_hash = hashlib.sha256(
        (checkpoint / "adapter_model.safetensors").read_bytes()
    ).hexdigest()
    report = {
        "status": "completed",
        "base_model": encoder.config,
        "corpus_hash": data.corpus_hash,
        "seed": 42,
        "optimizer_steps": completed_step,
        "microbatch": 2,
        "accumulation": 4,
        "explicit_negatives": 2,
        "target_modules": targets,
        "adapter_sha256": adapter_hash,
        "max_length": 128,
        "elapsed_s": time.perf_counter() - started,
        "training_queries": len(triples),
        "log": log,
        "peak_allocated_mb": torch.cuda.max_memory_allocated() / 2**20
        if torch.cuda.is_available()
        else None,
        "limitation": "One short seed on synthetic training queries; not a general model",
    }
    (ROOT / "artifacts/reports/training.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    encoder.close()
    return report
