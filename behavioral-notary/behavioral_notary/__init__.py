"""
behavioral-notary — cryptographic audit trail for AI agent memory operations.

Quick start:
    from behavioral_notary import Notary

    notary = Notary(agent_id="my-agent", storage="receipts.jsonl")
    notary.store("I learned something today", model="claude-sonnet-4-6")
    notary.store("I updated my goal")
    notary.delete("abc123...")

    # verify from the receipt file alone (no agent, no server)
    from behavioral_notary import verify_chain
    result = verify_chain("receipts.jsonl", public_key_pem=open("notary.key.pem.pub").read())
    print(result)  # OK — 3 receipts, chain intact
"""
from .notary import Notary
from .verify import verify_chain, verify_receipt, VerificationResult
from .chain import content_hash_of, context_fingerprint, GENESIS_HASH
from .crypto import NotaryKey

__version__ = "0.1.0"
__all__ = [
    "Notary",
    "verify_chain",
    "verify_receipt",
    "VerificationResult",
    "content_hash_of",
    "context_fingerprint",
    "NotaryKey",
]
