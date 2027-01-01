# SUPY AI Developer Workspace — initial core

The first Developer Studio backend primitive is a bounded, read-only local repository workspace in `supy_ai/developer/workspace.py`.

## Capabilities

- Enumerate eligible source and documentation files under a selected repository root.
- Index their extracted text into SUSU666 using workspace-scoped source IDs.
- Search code passages without mixing results from other indexed workspaces.
- Read an individual eligible file by a relative path under the selected root.
- Enforce file-count, per-file byte, and total indexed-byte limits.

## Safety boundaries

- The workspace never executes source code, shell commands, build scripts, or tests.
- Files are never modified.
- Common dependency/build folders such as `.git`, `node_modules`, `.venv`, `dist`, `build`, and `target` are skipped.
- Common secret-bearing files such as `.env*`, private-key files, credential files, and keystores are excluded.
- Symlinks and paths that resolve outside the selected repository root are rejected.
- This is local Python-library functionality; the Developer Studio UI, Git-provider connectors, patch application, and isolated test runner are not yet implemented.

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
