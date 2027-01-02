"""SUSU666 local-first knowledge indexing and encrypted storage."""

from .secure_vault import EncryptedKnowledgeVault
from .store import KnowledgeStore

__all__ = ["EncryptedKnowledgeVault", "KnowledgeStore"]
