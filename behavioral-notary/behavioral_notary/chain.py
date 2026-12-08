"""
Receipt chain — the core of the behavioral notary.

Each receipt:
  - hashes its own content (excluding signature)
  - includes the previous receipt's hash → linked chain
  - is signed with the notary's private key

Tampering with any receipt (or deleting one) breaks every subsequent hash.
"""
import uuid
from datetime import datetime, timezone
from typing import Optional

from .crypto import NotaryKey, receipt_hash, sha256, canonical_json


GENESIS_HASH = "0" * 64  # sentinel for the first receipt


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def build_receipt(
    *,
    operation: str,                # "store" | "delete" | "update" | "compact" | "snapshot"
    content_hash: str,             # sha256 of the memory content (not content itself)
    agent_id: str,
    context_fingerprint: dict,     # {"model": ..., "session_hash": ..., "instruction_hash": ...}
    previous_receipt_hash: str,
    sequence: int,
    key: NotaryKey,
    metadata: Optional[dict] = None,
) -> dict:
    receipt = {
        "id": str(uuid.uuid4()),
        "sequence": sequence,
        "timestamp": _now(),
        "agent_id": agent_id,
        "operation": operation,
        "content_hash": content_hash,
        "context_fingerprint": context_fingerprint,
        "previous_receipt_hash": previous_receipt_hash,
        "metadata": metadata or {},
    }
    rh = receipt_hash(receipt)
    receipt["receipt_hash"] = rh
    receipt["signature"] = key.sign(rh)
    return receipt


def content_hash_of(content: str | dict | list) -> str:
    if isinstance(content, (dict, list)):
        content = canonical_json(content)
    return sha256(content)


def context_fingerprint(
    model: Optional[str] = None,
    system_prompt: Optional[str] = None,
    session_id: Optional[str] = None,
    extra: Optional[dict] = None,
) -> dict:
    fp: dict = {}
    if model:
        fp["model"] = model
    if system_prompt:
        fp["instruction_hash"] = sha256(system_prompt)
    if session_id:
        fp["session_hash"] = sha256(session_id)
    if extra:
        fp.update(extra)
    return fp
