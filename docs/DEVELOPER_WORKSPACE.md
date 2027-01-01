# HighNode Developer Workspace — initial core

The first Developer Studio backend primitive is a bounded, read-only local repository workspace in `supy_ai/developer/workspace.py`.

## Capabilities

- Enumerate eligible source and documentation files under a selected repository root.
- Index their extracted text into SUSU666 using workspace-scoped source IDs.
- Search code passages without mixing results from other indexed workspaces.
- Read an individual eligible file by a relative path under the selected root.
- Enforce file-count, per-file byte, and total indexed-byte limits.
- Skip unchanged files on repeated indexing and report them separately instead of creating needless new source revisions.

## Safety boundaries

- The workspace never executes source code, shell commands, build scripts, or tests.
- Files are never modified.
- Common dependency/build folders such as `.git`, `node_modules`, `.venv`, `dist`, `build`, and `target` are skipped.
- Common secret-bearing files such as `.env*`, private-key files, credential files, and keystores are excluded.
- Symlinks and paths that resolve outside the selected repository root are rejected.
- Authenticated API endpoints now expose workspace status, file listing, indexing, scoped search, and safe file reading. The server must be configured with `HighNode_AI_WORKSPACE_ROOT`; clients cannot choose arbitrary roots.
- The Developer Studio UI, Git-provider connectors, patch application, and isolated test runner are not yet implemented.

## Web interface

Open [`developer.html`](../developer.html) from the deployed site. Enter the API base URL and bearer key manually; the key is kept in page memory and is not written to local storage. The browser can connect only if the API server explicitly allows the site origin through CORS.

## API setup

Set these on the machine running the API:

```bash
HighNode_AI_API_KEY=use-a-long-random-secret
HighNode_AI_WORKSPACE_ROOT=/absolute/path/to/your/project
HighNode_AI_KNOWLEDGE_DB=/absolute/path/to/supy-knowledge.sqlite3
SUPY_AI_CORS_ORIGINS=https://supy-ai.vercel.app
```

Authenticated endpoints:

- `GET /v1/developer/workspace`
- `GET /v1/developer/files`
- `POST /v1/developer/index`
- `POST /v1/developer/search` with `{"query":"...","limit":8}`
- `POST /v1/developer/read` with `{"path":"src/main.py"}`

Every endpoint requires `Authorization: Bearer <HighNode_AI_API_KEY>`. The API reads only beneath the server-configured workspace root. Add the exact HTTPS origin of the hosted `developer.html` page to `SUPY_AI_CORS_ORIGINS`; never use a wildcard when credentials or private APIs are involved.

## Example

```python
from supy_ai.developer import DeveloperWorkspace
from supy_ai.knowledge import KnowledgeStore

store = KnowledgeStore("./supy-knowledge.sqlite3")
workspace = DeveloperWorkspace("./my-project", store)
summary = workspace.index_repository()
matches = workspace.search_code("authentication token validation", limit=5)

print(summary)
for match in matches:
    print(match.title, match.address, match.text)
```

The workspace returns evidence and source locations. Any later code editing or test execution feature must be implemented as a separate, sandboxed, permission-scoped capability with explicit user approval.
