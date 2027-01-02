# HighNode API Quickstart

Use this guide to connect an application to a HighNode API deployment.

> **Availability:** this repository provides the API server and clients, not a shared hosted inference service. You need an operator-provided HTTPS base URL and an API key. The model ID `highnode-n1` is the API's stable identifier; it does not imply frontier-scale weights. Actual capability depends on the checkpoint loaded by the operator.

## 1. Get access

Ask the API operator for:
- The HTTPS base URL, for example `https://api.example.com`.
- A private API key.
- Confirmation of which model checkpoint and features are enabled.

For a server you operate yourself, generate a key locally:

```bash
python scripts/generate_api_key.py
```

Copy the output into your server's secret manager. For one key, set `HighNode_AI_API_KEY`. For multiple separately issued keys, set `HighNode_AI_API_KEYS` as comma- or newline-separated secrets. Never commit keys, put them in a mobile app/browser bundle, or send them in a URL. Remove a compromised key from the configured list and restart/redeploy the API to revoke it.

## 2. Make your first request

Set secrets in the environment:

```bash
export HIGHNODE_BASE_URL="https://YOUR-HIGHNODE-ENDPOINT"
export HIGHNODE_API_KEY="YOUR_PRIVATE_KEY"
```

cURL:

```bash
curl -fsS "$HIGHNODE_BASE_URL/v1/chat/completions" \
  -H "Authorization: Bearer $HIGHNODE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "highnode-n1",
    "messages": [{"role": "user", "content": "اكتب تحية قصيرة بالعربية"}],
    "max_tokens": 100
  }'
```

## 3. Python

The Python transport uses only the standard library. From the repository root, run it with the SDK directory on the import path:

```bash
PYTHONPATH=sdk/python python your_app.py
```

Then:

```python
import os
from highnode_protocol import HighNodeClient

client = HighNodeClient(
    os.environ["HIGHNODE_BASE_URL"],
    api_key=os.environ["HIGHNODE_API_KEY"],
)
result = client.create_chat_completion({
    "model": "highnode-n1",
    "messages": [{"role": "user", "content": "مرحبا HighNode"}],
    "max_tokens": 100,
})
print(result["choices"][0]["message"]["content"])
```

For the SDK package itself, use `PYTHONPATH=sdk/python` when running directly from a repository checkout.

## 4. JavaScript / TypeScript

The TypeScript SDK lives in `sdk/typescript`. Keep the key in a trusted server process:

```ts
import { HighNodeClient } from "./src/client.js";

const client = new HighNodeClient({
  baseUrl: process.env.HIGHNODE_BASE_URL!,
  apiKey: process.env.HIGHNODE_API_KEY!,
});

const result = await client.createChatCompletion({
  model: "highnode-n1",
  messages: [{ role: "user", content: "Explain recursion simply." }],
  max_tokens: 100,
});
console.log(result);
```

## 5. Discover the API

- `GET /health` — deployment health (no inference guarantee).
- `GET /readyz` — whether the configured provider is ready.
- `GET /v1/models` — authenticated model identifiers.
- `POST /v1/chat/completions` — authenticated chat completion.
- `GET /docs` — interactive Swagger UI.
- `GET /openapi.json` — machine-readable OpenAPI schema.

All `/v1/*` routes require `Authorization: Bearer <key>`. Chat requests support `model`, `messages`, `mode`, `max_tokens` (1–2048), `temperature` (0–2), and `top_p` (0–1). Online inference requires explicit `allow_remote_data: true`; remote knowledge transfer separately requires `allow_remote_knowledge: true`.

## 6. Production security

Before giving access to multiple users, put the API behind HTTPS and an authenticated gateway with rate limits, request-size/time limits, monitoring, secret rotation, and redacted logs. The current single-key environment configuration is suitable for a controlled deployment, **not** a multi-tenant key-management or billing platform. Do not expose port 8000 directly to the public internet.
