"""Read-only repository indexing for the SUPY AI Developer Studio core.

No source code is executed and no files are modified. Indexing is bounded by
file-count and byte limits, skips common generated/dependency directories, and
excludes common secret-bearing filenames.
"""
from __future__ import annotations

from hashlib import sha256
import os
from pathlib import Path

from supy_ai.knowledge import KnowledgeStore
from supy_ai.knowledge.readers import read_document


_SKIP_DIRS = {
    ".git", ".hg", ".svn", ".venv", "venv", "node_modules", "vendor",
    "dist", "build", "target", ".next", ".cache", "__pycache__",
    ".pytest_cache", ".mypy_cache", ".tox",
}
_ALLOWED_SUFFIXES = {
    ".py", ".pyi", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs",
    ".java", ".kt", ".kts", ".cpp", ".cc", ".c", ".h", ".hpp",
    ".rs", ".go", ".cs", ".php", ".rb", ".swift", ".sql", ".css",
    ".scss", ".html", ".htm", ".md", ".markdown", ".rst", ".json",
    ".toml", ".yaml", ".yml", ".xml", ".sh", ".bash", ".txt",
}
_SECRET_NAMES = {
    ".env", ".env.local", ".env.production", "id_rsa", "id_ed25519",
    "credentials.json", "secrets.json", "service-account.json",
}
_SECRET_SUFFIXES = {".pem", ".key", ".p12", ".pfx", ".keystore"}


class DeveloperWorkspace:
    """A bounded, read-only view of one local source repository."""

    def __init__(
        self,
        root: str | Path,
        knowledge_store: KnowledgeStore,
        *,
        max_files: int = 500,
        max_file_bytes: int = 1_000_000,
        max_total_bytes: int = 20_000_000,
    ) -> None:
        self.root = Path(root).resolve()
        if not self.root.is_dir():
            raise ValueError("workspace_root_must_be_directory")
        if max_files < 1 or max_file_bytes < 1 or max_total_bytes < max_file_bytes:
            raise ValueError("invalid_workspace_limits")
        self.store = knowledge_store
        self.max_files = max_files
        self.max_file_bytes = max_file_bytes
        self.max_total_bytes = max_total_bytes
        self.workspace_id = sha256(str(self.root).encode("utf-8")).hexdigest()[:16]

    @staticmethod
    def _is_sensitive(path: Path) -> bool:
        name = path.name.lower()
        return (
            name in _SECRET_NAMES
            or name.startswith(".env.")
            or name.endswith((".secret", ".credentials"))
            or path.suffix.lower() in _SECRET_SUFFIXES
        )

    def _safe_file(self, relative_path: str) -> Path:
        relative = Path(relative_path)
        if relative.is_absolute() or ".." in relative.parts:
            raise ValueError("workspace_path_outside_root")
        raw = self.root / relative
        cursor = self.root
        for part in relative.parts:
            cursor = cursor / part
            if cursor.is_symlink():
                raise ValueError("workspace_path_outside_root")
        candidate = raw.resolve()
        if not candidate.is_relative_to(self.root):
            raise ValueError("workspace_path_outside_root")
        if not candidate.is_file():
            raise ValueError("workspace_file_not_found")
        if self._is_sensitive(candidate):
            raise ValueError("sensitive_file_excluded")
        return candidate

    def list_files(self) -> list[dict[str, object]]:
        """List eligible source files without reading their contents."""
        items: list[dict[str, object]] = []
        for current, dirs, filenames in os.walk(self.root, followlinks=False):
            dirs[:] = [
                name for name in dirs
                if name not in _SKIP_DIRS and not (Path(current) / name).is_symlink()
            ]
            for filename in filenames:
                path = Path(current) / filename
                if path.is_symlink() or path.suffix.lower() not in _ALLOWED_SUFFIXES:
                    continue
                if self._is_sensitive(path):
                    continue
                try:
                    size = path.stat().st_size
                except OSError:
                    continue
                if size > self.max_file_bytes:
                    continue
                items.append({
                    "path": path.relative_to(self.root).as_posix(),
                    "size_bytes": size,
                })
                if len(items) >= self.max_files:
                    return items
        return sorted(items, key=lambda item: str(item["path"]))

    def index_repository(self) -> dict[str, object]:
        """Index eligible files; return counts without exposing skipped file contents."""
        indexed = 0
        unchanged = 0
        skipped = 0
        total_bytes = 0
        errors: list[dict[str, str]] = []

        for item in self.list_files():
            relative = str(item["path"])
            size = int(item["size_bytes"])
            if total_bytes + size > self.max_total_bytes:
                skipped += 1
                continue
            try:
                source = self._safe_file(relative)
                extracted = read_document(source)
                if not extracted.strip():
                    skipped += 1
                    continue
                source_id = f"repo:{self.workspace_id}:{relative}"
                result = self.store.index_text(
                    extracted,
                    title=relative,
                    source_name=relative,
                    source_id=source_id,
                    language="code",
                )
                if result.get("unchanged"):
                    unchanged += 1
                else:
                    indexed += 1
                total_bytes += size
            except (OSError, ValueError, RuntimeError) as exc:
                skipped += 1
                errors.append({"path": relative, "reason": type(exc).__name__})

        return {
            "workspace_id": self.workspace_id,
            "indexed_files": indexed,
            "unchanged_files": unchanged,
            "skipped_files": skipped,
            "indexed_bytes": total_bytes,
            "errors": errors,
            "read_only": True,
            "execution_enabled": False,
        }

    def search_code(self, query: str, *, limit: int = 8):
        """Search only this workspace's indexed code passages."""
        prefix = f"repo:{self.workspace_id}:"
        return self.store.search(query, limit=limit, source_prefix=prefix)

    def read_file(self, relative_path: str) -> str:
        """Read one eligible file under the workspace root; never execute it."""
        source = self._safe_file(relative_path)
        if source.suffix.lower() not in _ALLOWED_SUFFIXES:
            raise ValueError("unsupported_workspace_file")
        if source.stat().st_size > self.max_file_bytes:
            raise ValueError("workspace_file_too_large")
        return read_document(source)
