# SUSU666 local knowledge API

The authenticated inference API exposes the first SUSU666 text-indexing operations. The SQLite database is stored on the machine running the API, at `HighNode_AI_KNOWLEDGE_DB` (default: `./data/supy-knowledge.sqlite3`). This is local to that API host; it is not automatically synchronized to a phone or another device.

Set `HighNode_AI_API_KEY` before starting the API. Send it as a Bearer token.

## Index extracted text

```bash
curl -X POST http://127.0.0.1:8000/v1/knowledge/index \
  -H "Authorization: Bearer $HighNode_AI_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Biology notes",
    "source_name": "biology-notes.txt",
    "source_id": "biology-notes-v1",
    "language": "en",
    "text": "Chlorophyll absorbs light energy during photosynthesis..."
  }'
```

The response includes a stable source ID, content checksum, chunk count, and SUSU666 address prefix. The endpoint accepts extracted text; file parsing is currently provided by the local Python `read_document` / `KnowledgeStore.index_file` APIs.

## Search

```bash
curl "http://127.0.0.1:8000/v1/knowledge/search?q=chlorophyll%20photosynthesis&limit=8" \
  -H "Authorization: Bearer $HighNode_AI_API_KEY"
```

Results include the matching passage and its versioned SUSU666 address. Search is lexical FTS5/BM25, not semantic reasoning. Chat requests can opt into local retrieval with `include_knowledge: true`.

## List and remove sources

```bash
curl http://127.0.0.1:8000/v1/knowledge/sources \
  -H "Authorization: Bearer $HighNode_AI_API_KEY"

curl -X DELETE http://127.0.0.1:8000/v1/knowledge/sources/biology-notes-v1 \
  -H "Authorization: Bearer $HighNode_AI_API_KEY"
```

## Optional online routing

The chat API can use a configured OpenAI-compatible endpoint. Configure these environment variables on the API host:

- `HighNode_AI_PROVIDER=local` (default), `online`, or `auto`.
- `HighNode_AI_ONLINE_BASE_URL=https://provider.example/v1`.
- `HighNode_AI_ONLINE_API_KEY` — keep this secret on the API host.
- `HighNode_AI_ONLINE_MODEL` — model identifier expected by the provider.

For a chat request, remote use is denied unless the request explicitly includes `"allow_remote_data": true`. This flag is required in both `online` mode and any `auto` fallback that would send the conversation remotely. In `auto` mode, the local model is tried first. Local mode never falls back online.

The provider adapter requires HTTPS for non-loopback endpoints. The provider credential is never returned to clients. Only the chat messages supplied to that request are sent; the SUSU666 database is not automatically uploaded.

## Privacy and deployment

- Indexing and search run in the API process against its local SQLite database.
- Indexed text is not added to chat prompts by default. A chat request must set `include_knowledge: true` to retrieve local passages. Those passages stay out of remote prompts unless the request separately sets both `allow_remote_data: true` and `allow_remote_knowledge: true`.
- If the API is hosted remotely, its host is not the user's device. Use a local deployment for device-local storage.
- Protect the API with HTTPS and an authenticated gateway before exposing it beyond localhost.
- Keep the database in a private application data directory and include it in backups only when the user has chosen to do so.
