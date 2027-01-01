# HighNode hybrid routing

The first shared Python routing layer is implemented in `supy_ai/hybrid.py` and is used by `POST /v1/chat/completions`.

## Modes

- `local`: use the native HighNode checkpoint only. No online fallback.
- `mode` can be selected per chat request (`local`, `online`, or `auto`); if omitted, the API uses `HighNode_AI_PROVIDER`.
- `online`: use the configured OpenAI-compatible endpoint, but only when the request includes `allow_remote_data: true`.
- `auto`: try local first. If local is unavailable or fails with a runtime error, use the configured online endpoint only when the request includes `allow_remote_data: true`.

The default is `local`. The per-request consent field defaults to `false`; environment configuration alone never authorizes sending chat messages online.

## Configuration

Set these on the API host, never in a public client bundle:

```bash
HighNode_AI_PROVIDER=auto
HighNode_AI_ONLINE_BASE_URL=https://api.example.com/v1
HighNode_AI_ONLINE_API_KEY=your-provider-secret
HighNode_AI_ONLINE_MODEL=provider-model-name
```

The adapter requires HTTPS for non-loopback hosts. Loopback HTTP is allowed for local development. The configured key is held by the API process and is not returned to clients. Set `include_knowledge: true` to retrieve local SUSU666 passages for the request. By default, those passages are sent only to the local model. Sending them to the online provider requires both `allow_remote_data: true` and the separate `allow_remote_knowledge: true` flag.

## Request example

Without consent, online routing returns HTTP 403 and does not call the remote provider:

```json
{
  "mode": "online",
  "messages": [{"role": "user", "content": "Explain this topic"}],
  "allow_remote_data": false
}
```

When the user explicitly agrees that the message may leave the device, the client can send:

```json
{
  "mode": "auto",
  "messages": [{"role": "user", "content": "Explain this topic"}],
  "allow_remote_data": true,
  "include_knowledge": true,
  "allow_remote_knowledge": false
}
```

## Current limits

- One OpenAI-compatible provider adapter is implemented; no provider-specific marketplace or automatic account discovery exists.
- Auto mode is local-first with consent-gated fallback, not yet task/cost-aware intelligent routing.
- The current clients have not yet been updated with a visible consent UI or mode selector.
- This server-side API router does not make Android/Windows inference offline or device-local.
- Uploaded knowledge indexes are not automatically included in remote prompts.
