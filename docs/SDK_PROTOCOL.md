# HighNode portable chat request contract

Version: 1

This contract is defined canonically in `protocol/schema/chat-request.schema.json` and checked by the Python, Go, TypeScript, Java, C#, Ruby, and Swift language packages.

## JSON shape

```json
{
  "model": "highnode-n1",
  "messages": [
    { "role": "user", "content": "مرحبا" }
  ],
  "temperature": 0.7,
  "max_tokens": 256
}
```

## Validation rules

- `model`: required non-empty string.
- `messages`: array containing 1–256 entries.
- `messages[].role`: one of `system`, `user`, or `assistant`.
- `messages[].content`: required non-empty string.
- `temperature`: finite number from 0 through 2; omitted means 0.
- `max_tokens`: integer from 0 through 8192; omitted means 0.

## Stable validation errors

- `model_required`
- `messages_count_invalid`
- `messages[i].role_invalid`
- `messages[i].content_required`
- `temperature_out_of_range`
- `max_tokens_out_of_range`

## Security boundary

Validation does not authorize actions. Message text and model output remain untrusted data. A valid request does not grant filesystem, shell, network, account, or tool permissions. The server must repeat validation and enforce authentication, quotas, explicit capabilities, and audit policy.
