# Cloud deployment and training preparation

## What this deploys

This is a containerized **inference API** for a HighNode checkpoint that already exists on disk. It does not create a cloud account, rent a GPU, train weights, or download model files. The checkpoint is mounted read-only from private persistent storage. The API refuses to run inference until the local checkpoint loads.

The current 10B configuration is an architecture blueprint only. The current trainer is single-process and does not implement FSDP/DeepSpeed, tensor parallelism, optimizer sharding, or multi-node recovery. **Do not launch 10B training with the current trainer.** The GPU deployment below is for inference and smaller validated experiments only.

## Required host

- A Linux x86_64 GPU VM with an NVIDIA GPU supported by the installed PyTorch build.
- Docker Engine and Docker Compose v2.
- NVIDIA driver and NVIDIA Container Toolkit.
- Persistent private disk containing a compatible HighNode checkpoint and tokenizer.
- A DNS name and HTTPS reverse proxy/load balancer for public access.

The 10B blueprint has about 10.09B parameters. Weight memory alone is roughly 20.2 GB in BF16/FP16 or 40.4 GB in FP32, before runtime overhead and KV cache. Actual requirements depend on context length, batch size, kernels and quantization. The current runtime does not provide a validated 10B quantized serving path.

## Configure and start

1. Build or obtain a checkpoint through the documented HighNode training pipeline. Keep its tokenizer, config.json, safetensors, and training manifest together.
2. Put the checkpoint on a private persistent volume on the GPU host. Never commit weights or credentials to Git.
3. Set environment variables in the host's secret manager or shell. Generate a long random API key; do not put it in the repository, Docker image, Android APK, or a shared public config.

Example host environment:

```bash
export HighNode_AI_API_KEYS='first-long-random-secret,second-long-random-secret' # optional multi-key mode
# Or use the legacy single-key variable:
# export HighNode_AI_API_KEY='replace-with-a-long-random-secret'
export HighNode_AI_CHECKPOINT_HOST_PATH='/srv/highnode/checkpoints/active'
export HighNode_AI_DEVICE='cuda'
export HighNode_AI_CORS_ORIGINS='https://your-approved-client.example'
```

4. Start the service:

```bash
docker compose up --build -d
docker compose logs -f highnode-api
```

5. Check local readiness on the host:

```bash
curl -fsS http://127.0.0.1:8000/health
curl -fsS http://127.0.0.1:8000/readyz
```

6. Put a TLS reverse proxy in front of port 8000. Keep port 8000 private, restrict ingress, enable request/time limits and rate limiting, and forward the Authorization header. Do not expose the raw container port directly to the internet.

## API check

```bash
curl -fsS http://127.0.0.1:8000/v1/chat/completions \
  -H "Authorization: Bearer $HighNode_AI_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"messages":[{"role":"user","content":"عرّف نفسك باختصار"}],"max_tokens":80}'
```

The response is generated only by the mounted local HighNode checkpoint. There is no third-party model fallback. A successful health check is not a quality benchmark; evaluate the checkpoint on held-out Arabic, Egyptian Arabic, English, coding, reasoning, factuality and safety suites before inviting users.

## Training path and current blockers

The supported training entry point is training/train.py. It loads local model/tokenizer paths only and records data hashes and run metadata. Before any real run:

- Prepare licensed, human-reviewed train/validation/test JSONL files; keep test data isolated.
- Train the HighNode tokenizer on the training split and match its vocabulary size to the model config.
- Run python -m training.readiness with the chosen config and data.
- Run a tiny smoke experiment first, then profile an intermediate model on the target GPU.
- Preserve checkpoints, tokenizer files, dataset manifests, hardware/software inventory, logs and evaluation reports on persistent storage.

The trainer now exposes CUDA BF16/FP16 and gradient-checkpointing switches for single-process experiments. Example flags are --bf16 --gradient-checkpointing on a supported GPU, or --fp16 --gradient-checkpointing on compatible hardware. Mixed precision is rejected on CPU, and BF16 is rejected if the GPU does not support it. The trainer still does not implement FSDP/DeepSpeed, tensor parallelism, optimizer-state sharding, preemption-safe distributed resume, or a multi-node launcher. Those remain mandatory engineering gates before attempting the 10B target. A single GPU VM does not make the 10B plan trainable by itself.

## Operational safety

- Use one worker per GPU for this initial runtime; the runtime serializes generation with a process-local lock.
- Keep model files mounted read-only and run the container as its unprivileged user.
- Store API credentials in a secret manager. Rotate credentials after any suspected exposure.
- Restrict CORS to exact client origins; CORS is not authentication.
- Add a gateway-level rate limit, request-size cap, TLS, access logs with secrets redacted, monitoring and backups before public beta.
- Web search is optional and sends the search query to its configured external search provider. Leave it disabled unless that data flow is acceptable.
- Generated text is untrusted; this API does not execute generated code or grant the model host/OS privileges.

## Status

Containerized inference scaffold: implemented in source.
Cloud GPU host, checkpoint storage, TLS, secrets and billing: operator-provided; not provisioned by this repository.
10B distributed training: not implemented.
Production public service: not approved until security, load, privacy and model-quality gates pass.


## Distributed single-node training (experimental)

The trainer now accepts a multi-process `torchrun` launch and Hugging Face Trainer FSDP options. This is an experimental single-node path for a small or intermediate model on a compatible multi-GPU host; it is **not** a claim that the 10B blueprint is ready to train.

1. Install the training extra and a CUDA-compatible PyTorch build on the GPU host.
2. Put the starting model, tokenizer, validated JSONL data, and output directory on local or shared persistent storage visible to every rank.
3. Set `HighNode_MODEL_PATH`, `HighNode_TOKENIZER_PATH`, `HighNode_TRAIN_FILE`, and `HighNode_OUTPUT_DIR`.
4. Adjust `NPROC_PER_NODE` to the number of visible GPUs.
5. Run `bash scripts/launch_distributed_training.sh`. The launcher enables BF16 by default (or FP16 with `HighNode_PRECISION=fp16`), gradient checkpointing, and FSDP full sharding. For a fresh run it starts without resume; set `HighNode_RESUME=1` after a checkpoint exists to resume from the latest Trainer checkpoint. Override GPU count with `NPROC_PER_NODE`.

The training script now records world size, FSDP configuration, and resume source in its run manifest. Trainer checkpoints retain optimizer/scheduler state for resumable runs. Only rank zero writes the final tokenizer and manifest.

**Important limits:** the current code still loads the starting model before Trainer applies FSDP wrapping. That can duplicate model-loading memory on every rank and is not a safe 10B initialization path. Multi-node training, meta-device initialization, distributed checkpoint loading, fault-tolerant node recovery, and a validated 10B memory plan are not implemented. Do not use the launcher for the 10B blueprint. Validate first with a small model, then profile memory and throughput on the target hardware.


## Optional external API bridge (temporary serving during training)

The API supports two explicit modes. The default is `HighNode_AI_PROVIDER=local`, which serves only a mounted HighNode checkpoint. To route chat requests to an operator-supplied OpenAI-compatible service while HighNode training continues, set `HighNode_AI_PROVIDER=external`. This does not import the provider's weights into HighNode or make its responses HighNode-generated.

Configure these values in the host's secret manager or deployment environment:

```bash
HighNode_AI_PROVIDER=external
HighNode_AI_EXTERNAL_BASE_URL=https://provider.example/v1
HighNode_AI_EXTERNAL_API_KEY=<secret>
HighNode_AI_EXTERNAL_MODEL=<provider-model-id>
HighNode_AI_API_KEY=<separate-secret-for-your-HighNode-client>
```

The base URL should be the provider's OpenAI-compatible API base (the adapter appends `/chat/completions`), or the full `/chat/completions` endpoint. Public endpoints must use HTTPS. The HighNode client authenticates to this service with `HighNode_AI_API_KEY`; the adapter authenticates upstream with `HighNode_AI_EXTERNAL_API_KEY`. Never place either key in the repository, browser JavaScript, Android APK, README, or client-side configuration.

In external mode, `/v1/chat/completions` uses the configured external provider. `/v1/generate` remains local-only and returns a conflict response in external mode. There is no silent local/remote fallback: changing providers requires an explicit environment setting. `/health` reports the selected mode and whether its configuration is present, without revealing credentials. Keep rate limits, request-size limits, TLS, logging redaction, privacy notices and provider billing controls in place before exposing the service publicly.

If your provider is not OpenAI-compatible, do not send its credentials yet; add a dedicated adapter after confirming its documented request/response format.


### OpenAI inference mode

The API also has a dedicated OpenAI mode. Set these values only in the API host's server-side environment/secret manager:

```bash
HighNode_AI_PROVIDER=openai
OPENAI_API_KEY=<server-side-secret>
OPENAI_MODEL=<model-enabled-for-this-account>
HighNode_AI_API_KEY=<separate-client-to-HighNode-secret>
```

This mode uses the official OpenAI API endpoint. The OpenAI key is never sent to the browser or included in the repository. Keep OpenAI inference strictly separate from HighNode model training: do not use API outputs as training data or to develop competing model weights. If the application serves minors, obtain required parent/guardian consent and implement age-appropriate safety, privacy, monitoring and escalation safeguards before enabling access. The repository does not contain a live key and no upstream request is made by CI.
