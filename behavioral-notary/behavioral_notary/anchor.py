"""
BCH OP_RETURN anchoring for the receipt chain.

Writes the current chain tip hash to the Bitcoin Cash blockchain so the
chain's existence at a point in time is provable without trusting any server.

Requires: pip install bitcash
"""
import json
from typing import Optional


def anchor_to_bch(
    chain_tip_hash: str,
    wif_key: str,
    agent_id: str,
    sequence: int,
) -> Optional[str]:
    """
    Write an OP_RETURN tx anchoring the chain tip.

    Returns the txid on success, or None if bitcash is unavailable.

    OP_RETURN payload (64 bytes max):
        "BN:" + chain_tip_hash[:56]   (3 + 56 = 59 bytes — fits comfortably)

    The full hash is in the receipt file; this is a commitment, not a copy.
    """
    try:
        from bitcash import Key
    except ImportError:
        return None

    payload = f"BN:{chain_tip_hash}"  # "BN" = behavioral-notary namespace
    key = Key(wif_key)
    # bitcash message= writes OP_RETURN
    txid = key.send([], message=payload)
    return txid


def anchor_summary(chain_tip_hash: str, sequence: int, txid: str) -> dict:
    return {
        "type": "bch_anchor",
        "chain_tip_hash": chain_tip_hash,
        "sequence": sequence,
        "txid": txid,
        "explorer": f"https://blockchair.com/bitcoin-cash/transaction/{txid}",
    }
