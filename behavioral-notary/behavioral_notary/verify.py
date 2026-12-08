"""
Chain verification.

A third party can verify a receipt chain using ONLY:
  - the JSONL or SQLite receipt file
  - the notary's public key PEM

They need no access to the agent, operator, or memory provider.

Verification checks:
  1. receipt_hash matches recomputed hash of each receipt
  2. previous_receipt_hash links correctly (no gaps, no reordering)
  3. signature is valid for receipt_hash under the public key
  4. sequence numbers are contiguous
"""
from dataclasses import dataclass, field
from typing import Iterator, Optional

from .crypto import receipt_hash, NotaryKey
from .chain import GENESIS_HASH
from .storage import open_storage


@dataclass
class VerificationResult:
    valid: bool
    total: int
    errors: list[str] = field(default_factory=list)
    first_bad_sequence: Optional[int] = None

    def __str__(self) -> str:
        if self.valid:
            return f"OK — {self.total} receipts, chain intact"
        return f"INVALID — {len(self.errors)} error(s) in {self.total} receipts:\n" + "\n".join(
            f"  [{i+1}] {e}" for i, e in enumerate(self.errors)
        )


def verify_chain(storage_path: str, public_key_pem: Optional[str] = None) -> VerificationResult:
    """
    Verify a receipt chain from a storage file.

    If public_key_pem is None, signature verification is skipped (hash chain
    integrity is still checked — useful for quick local audits).
    """
    store = open_storage(storage_path)
    errors: list[str] = []
    prev_hash = GENESIS_HASH
    expected_seq = 0
    total = 0

    for receipt in store.iter_all():
        total += 1
        seq = receipt.get("sequence")
        rh = receipt.get("receipt_hash", "")
        sig = receipt.get("signature", "")

        # sequence contiguity
        if seq != expected_seq:
            errors.append(f"seq {seq}: expected {expected_seq} (gap or reorder)")
            if not errors or len(errors) == 1:
                pass  # keep going to surface all errors

        # hash integrity
        computed = receipt_hash(receipt)
        if computed != rh:
            errors.append(f"seq {seq}: receipt_hash mismatch (tampered)")

        # chain linkage
        prev = receipt.get("previous_receipt_hash", "")
        if prev != prev_hash:
            errors.append(f"seq {seq}: previous_receipt_hash broken (deleted or reordered entry)")

        # signature
        if public_key_pem and rh and sig:
            if not NotaryKey.verify_with_public_pem(public_key_pem, rh, sig):
                errors.append(f"seq {seq}: signature invalid")

        prev_hash = rh
        expected_seq = (seq or 0) + 1

    return VerificationResult(
        valid=len(errors) == 0,
        total=total,
        errors=errors,
        first_bad_sequence=int(errors[0].split()[1].rstrip(":")) if errors else None,
    )


def verify_receipt(receipt: dict, public_key_pem: Optional[str] = None) -> bool:
    """Verify a single receipt in isolation (hash + optional signature)."""
    computed = receipt_hash(receipt)
    if computed != receipt.get("receipt_hash"):
        return False
    if public_key_pem:
        return NotaryKey.verify_with_public_pem(
            public_key_pem, receipt["receipt_hash"], receipt.get("signature", "")
        )
    return True
