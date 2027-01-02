# SUSU666 Encrypted Knowledge Vault

SUSU666 now exposes two explicit storage modes:

- \`KnowledgeStore\`: SQLite FTS5 retrieval. Its indexed content is plaintext in the local database.
- \`EncryptedKnowledgeVault\`: opt-in password-protected document storage using SESU444 AES-256-GCM + Argon2id. The title, body, language and source ID inside the document payload are encrypted. The caller-supplied row key remains visible in SQLite.

## Example

\`\`\`python
from supy_ai.knowledge import EncryptedKnowledgeVault

vault = EncryptedKnowledgeVault("private-knowledge.sqlite3", "a-strong-user-passphrase")
vault.put(
    "notes-001",
    title="ملاحظات خاصة",
    text="محتوى المستند الذي يجب تشفيره",
    language="ar",
)
document = vault.get("notes-001")
results = vault.search("ملاحظات")
\`\`\`

Search decrypts records in process and ranks matches in memory; it does not persist a plaintext FTS index. It is slower than FTS5 and is not yet wired as a drop-in replacement for the existing retrieval path.

## Safeguards and limitations

- Document payloads are size-bounded; source IDs and titles have length limits.
- Search keeps only the requested top results in memory, but must decrypt records to inspect them.
- The caller must obtain passwords securely and must not hard-code or log them.
- A wrong password fails authentication. Password reset/recovery and key rotation are not implemented.
- SQLite row identifiers and access timing remain visible. Use opaque random IDs if source names are sensitive.
- Python strings cannot be reliably zeroized from process memory.
- Android Keystore, Windows DPAPI, hardware-backed keys, multi-user access control and an independent security audit remain future work.
- Existing \`KnowledgeStore\` databases are unchanged and are not silently migrated.
