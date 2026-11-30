# Experiment and adapter card

Setu does not introduce a foundation model. It evaluates pinned existing encoders and a short task-specific E5 LoRA adapter.

## Frozen encoders

- E5-small: `intfloat/multilingual-e5-small`, revision `614241f622f53c4eeff9890bdc4f31cfecc418b3`; native dimension 384.
- EmbeddingNandi-150M: `FrontiersMind/EmbeddingNandi-150M`, revision `7bbb72aff9193062c55556adeee631f0c3057c93`; native dimension 768; supported prefixes 512/256/128.

Queries and documents use each model's own documented prompts. Attention-masked mean pooling includes prompt tokens. Vectors are L2-normalized; Nandi vectors are normalized again after truncation. Inputs use a maximum of 256 tokens for frozen comparisons. This release does not evaluate long-context performance.

Nandi's three custom Python source files were inspected before loading the pinned official checkpoint. No external command or network-execution behavior was found in those files. This is a scoped inspection, not a formal security audit.

## Adaptation

Base E5, seed 42; LoRA rank 8, alpha 16, dropout .05; verified target module names `query` and `value`. AdamW learning rate 2e-4; microbatch 2; gradient accumulation 4; two explicit hard negatives per query; maximum length 128. Accumulation does not create additional in-batch negatives.

Hard negatives come only from training-family passages and exclude known relevant IDs. Script variants are sampled in a balanced cycle. Frozen E5 similarity selects hard negatives. Training does not use external MIRACL or controlled development/test labels.

Observed run: 40 optimizer updates in 28.6 seconds on an RTX 3050 Laptop 6 GB, approximately 626 MiB peak allocated CUDA tensors. Allocation excludes display memory and other processes. Loss decreased over this short run; it is not a generalization metric.

Adapter SHA-256: `26c8cdf2fd3747c709072a822edf30473222bc867b89e8fdadf600dd014c36c6`. Weights/checkpoints stay outside Git; reproduce with `uv run setu train --steps 40`.

## Outcome

Development macro Recall@5: frozen E5 98.33%, adapted E5 99.44%. The controlled test is at ceiling for both, so no held-out benefit is established. Nandi-128 was selected on development under the recorded deterministic rule and is served live; the adapter remains an experiment, not a silently substituted production model.

Only one seed and one small synthetic training collection were run. Training/serving lengths differ, but the short controlled passages fit the relevant limits; a matched-length rerun should accompany any future stronger performance claim. Resumption saves model, optimizer and RNG state for operational continuation; exact bitwise mixed-precision continuation is not promised.

## Storage versus compute

Truncating 768 to 128 vector dimensions removes 83.3% of raw vector bytes. It does not remove encoder layers, reduce token processing or establish equivalent quality. Neither Nandi truncation nor E5 adaptation should be described as a new architecture.
