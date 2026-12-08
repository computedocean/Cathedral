"""
Notary — the main interface.

Usage:
    notary = Notary(agent_id="my-agent", storage="receipts.jsonl")
    receipt = notary.record("store", content="memory text", model="claude-sonnet-4-6")
    notary.record("delete", content_hash="abc123...")
"""
import threading
from typing import Optional

from .chain import build_receipt, content_hash_of, context_fingerprint, GENESIS_HASH
from .crypto import NotaryKey
from .storage import open_storage


class Notary:
    """
    Thread-safe receipt chain writer.

    Parameters
    ----------
    agent_id   : identifier for this agent (e.g. name, UUID, or API key prefix)
    storage    : path to .jsonl or .db file; created if absent
    key_path   : path to PEM private key; generated if absent
    """

    def __init__(
        self,
        agent_id: str,
        storage: str = "receipts.jsonl",
        key_path: str = "notary.key.pem",
    ):
        self.agent_id = agent_id
        self._store = open_storage(storage)
        self._key = NotaryKey.load_or_create(key_path)
        self._lock = threading.Lock()

        last = self._store.last()
        self._prev_hash: str = last["receipt_hash"] if last else GENESIS_HASH
        self._sequence: int = (last["sequence"] + 1) if last else 0

    # ── public API ────────────────────────────────────────────────────────────

    def record(
        self,
        operation: str,
        *,
        content: Optional[str | dict | list] = None,
        content_hash: Optional[str] = None,
        model: Optional[str] = None,
        system_prompt: Optional[str] = None,
        session_id: Optional[str] = None,
        metadata: Optional[dict] = None,
    ) -> dict:
        """
        Write a receipt for one memory operation.

        Provide either `content` (hashed here) or a pre-computed `content_hash`.
        Returns the full receipt dict.
        """
        if content_hash is None:
            if content is None:
                raise ValueError("Provide content or content_hash")
            content_hash = content_hash_of(content)

        fp = context_fingerprint(model=model, system_prompt=system_prompt, session_id=session_id)

        with self._lock:
            receipt = build_receipt(
                operation=operation,
                content_hash=content_hash,
                agent_id=self.agent_id,
                context_fingerprint=fp,
                previous_receipt_hash=self._prev_hash,
                sequence=self._sequence,
                key=self._key,
                metadata=metadata,
            )
            self._store.append(receipt)
            self._prev_hash = receipt["receipt_hash"]
            self._sequence += 1

        return receipt

    # ── convenience wrappers ──────────────────────────────────────────────────

    def store(self, content, **kw) -> dict:
        return self.record("store", content=content, **kw)

    def delete(self, content_hash: str, **kw) -> dict:
        return self.record("delete", content_hash=content_hash, **kw)

    def update(self, content, **kw) -> dict:
        return self.record("update", content=content, **kw)

    def snapshot(self, content, **kw) -> dict:
        return self.record("snapshot", content=content, **kw)

    # ── inspection ────────────────────────────────────────────────────────────

    @property
    def public_key_pem(self) -> str:
        return self._key.public_pem()

    @property
    def chain_length(self) -> int:
        return self._sequence

    def receipts(self):
        return self._store.iter_all()
