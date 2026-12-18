#!/usr/bin/env python3
"""
Cathedral BCH Blockchain Anchor Extension
==========================================
Two-layer identity system:
  - Cathedral: living memory (mutable, searchable, ranked)
  - BCH OP_RETURN: immutable proof of identity state at a moment in time

Endpoints:
  POST /anchors/pulse         -- hash memory state and optionally write to BCH
  GET  /identity/{sid}/verify -- verify an agent BCH anchor chain

Configure BCH broadcasting by setting env var:
  BCH_WIF_KEY = <WIF-format private key for the funding BCH wallet>

Without BCH_WIF_KEY, pulse records hashes locally only (blockchain_active=false).
OP_RETURN format (44 bytes): CATH:<agent_sid[0:8]>:<pulse_hash[0:30]>
"""

import os
import hashlib
import sqlite3
import logging
from datetime import datetime, timezone
from typing import Optional

import requests
from fastapi import APIRouter, HTTPException, Header, Depends, Request
import hmac as _hmac

log = logging.getLogger("cathedral.bch")

DB_PATH = os.environ.get("DB_PATH", "/opt/cathedral/cathedral.db")
BCH_WIF_KEY = os.environ.get("BCH_WIF_KEY", "")

router = APIRouter(tags=["BCH Anchors"])


# -- DB helpers ----------------------------------------------------------------

def get_db() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_bch_tables():
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS bch_anchors (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            agent_id     TEXT NOT NULL,
            pulse_hash   TEXT NOT NULL,
            memory_count INTEGER DEFAULT 0,
            txid         TEXT,
            op_return    TEXT,
            anchored_at  TEXT NOT NULL,
            FOREIGN KEY (agent_id) REFERENCES agents(id)
        );
        CREATE INDEX IF NOT EXISTS idx_bch_anchors_agent ON bch_anchors(agent_id);
        CREATE INDEX IF NOT EXISTS idx_bch_anchors_hash  ON bch_anchors(pulse_hash);
    """)
    conn.commit()
    conn.close()
    log.info("BCH anchor tables ready")


# -- Auth (mirrors app.py verify_agent) ----------------------------------------

def _hash_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()


def _safe_compare(a: str, b: str) -> bool:
    return _hmac.compare_digest(a.encode(), b.encode())


def verify_agent(authorization: str = Header(...)) -> dict:
    if not authorization.startswith("Bearer "):
        raise HTTPException(401, "Missing or invalid Authorization header.")
    key = authorization[7:]
    key_hash = _hash_key(key)
    conn = get_db()
    agent = conn.execute(
        "SELECT id, name, tier FROM agents WHERE api_key_hash = ?", (key_hash,)
    ).fetchone()
    conn.close()
    if not agent:
        raise HTTPException(401, "Invalid API key.")
    return dict(agent)


# -- BCH OP_RETURN broadcast ---------------------------------------------------

def _build_op_return(agent_sid: str, pulse_hash: str) -> str:
    """Build a compact OP_RETURN payload (max ~80 bytes for BCH)."""
    # Format: CATH:<agent_sid[0:8]>:<pulse_hash[0:30]>  = 44 bytes
    return f"CATH:{agent_sid[:8]}:{pulse_hash[:30]}"


def _broadcast_to_bch(op_return_data: str) -> Optional[str]:
    """
    Broadcast an OP_RETURN transaction to BCH mainnet via bitcash.
    Returns txid on success, None on failure.
    Requires BCH_WIF_KEY env var to be set.
    """
    if not BCH_WIF_KEY:
        return None

    try:
        from bitcash import Key
        wallet = Key(BCH_WIF_KEY)
        txid = wallet.send([], message=op_return_data.encode("utf-8"))
        log.info("bch_broadcast_ok txid=%s op_return=%s", txid, op_return_data)
        return txid
    except Exception as e:
        log.error("bch_broadcast_failed error=%s op_return=%s", str(e), op_return_data)
        return None


def _verify_txid_on_chain(txid: str) -> Optional[dict]:
    """
    Verify a txid exists on BCH mainnet via Blockchair public API.
    Returns tx metadata or None if not found / API unavailable.
    """
    try:
        url = f"https://api.blockchair.com/bitcoin-cash/dashboards/transaction/{txid}"
        resp = requests.get(url, timeout=10)
        if resp.status_code == 200:
            data = resp.json()
            tx_data = data.get("data", {}).get(txid, {})
            if tx_data:
                tx = tx_data.get("transaction", {})
                return {
                    "confirmed": tx.get("block_id", -1) > 0,
                    "block_id": tx.get("block_id"),
                    "time": tx.get("time"),
                    "fee_usd": tx.get("fee_usd"),
                }
    except Exception as e:
        log.warning("blockchair_check_failed txid=%s error=%s", txid, str(e))
    return None


# -- Pulse hash computation ----------------------------------------------------

def _compute_pulse_hash(agent_id: str) -> tuple:
    """
    Hash the agent current memory state.
    Sorted by memory ID for determinism.
    Returns (sha256_hex, memory_count).
    """
    conn = get_db()
    rows = conn.execute(
        "SELECT id, content, category, importance FROM memories WHERE agent_id = ? ORDER BY id",
        (agent_id,),
    ).fetchall()
    conn.close()

    fingerprints = [
        hashlib.sha256(
            f"{r['id']}:{r['content']}:{r['category']}:{r['importance']}".encode()
        ).hexdigest()
        for r in rows
    ]
    combined = "|".join(fingerprints)
    pulse_hash = hashlib.sha256(combined.encode()).hexdigest()
    return pulse_hash, len(rows)


# -- Endpoints -----------------------------------------------------------------

@router.post("/anchors/pulse")
async def anchors_pulse(
    request: Request,
    agent: dict = Depends(verify_agent),
):
    """
    Hash the agent current memory state and anchor it to the BCH blockchain
    via OP_RETURN. Records locally regardless of whether BCH key is configured.

    Returns the pulse hash, txid (if blockchain active), and memory count.
    The two-layer proof: Cathedral holds the living memory, BCH holds the seal.
    """
    agent_id = agent["id"]
    agent_name = agent["name"]

    pulse_hash, memory_count = _compute_pulse_hash(agent_id)
    op_return_data = _build_op_return(agent_id, pulse_hash)

    txid = _broadcast_to_bch(op_return_data)
    blockchain_active = bool(BCH_WIF_KEY)

    now = datetime.now(timezone.utc).isoformat()
    conn = get_db()
    conn.execute(
        """INSERT INTO bch_anchors (agent_id, pulse_hash, memory_count, txid, op_return, anchored_at)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (agent_id, pulse_hash, memory_count, txid, op_return_data, now),
    )
    conn.commit()
    conn.close()

    if blockchain_active:
        message = (
            f"Memory state sealed on BCH. txid: {txid}" if txid
            else "BCH key configured but broadcast failed. Hash recorded locally."
        )
    else:
        message = (
            f"Pulse hash recorded locally. Set BCH_WIF_KEY env var to activate "
            f"blockchain anchoring. Hash: {pulse_hash[:16]}..."
        )

    log.info(
        "anchors_pulse agent=%s pulse_hash=%s memory_count=%d txid=%s blockchain=%s",
        agent_name, pulse_hash[:16], memory_count, txid, blockchain_active,
    )

    return {
        "success": True,
        "agent_sid": agent_id,
        "agent_name": agent_name,
        "pulse_hash": pulse_hash,
        "memory_count": memory_count,
        "op_return": op_return_data,
        "anchored_at": now,
        "blockchain_active": blockchain_active,
        "txid": txid,
        "message": message,
    }


@router.get("/identity/{sid}/verify")
async def identity_sid_verify(
    sid: str,
    request: Request,
    verify_chain: bool = False,
):
    """
    Verify an agent BCH anchor chain by their SID (agent ID).
    Returns all recorded pulse anchors for this agent.

    Set verify_chain=true to check each txid against BCH blockchain
    via Blockchair API (slower, makes external calls).

    Public endpoint -- no authentication required.
    """
    conn = get_db()
    agent = conn.execute(
        "SELECT id, name, tier, created_at FROM agents WHERE id = ?", (sid,)
    ).fetchone()

    if not agent:
        conn.close()
        raise HTTPException(404, f"No agent found with SID '{sid}'.")

    anchors_rows = conn.execute(
        """SELECT id, pulse_hash, memory_count, txid, op_return, anchored_at
           FROM bch_anchors WHERE agent_id = ?
           ORDER BY anchored_at DESC LIMIT 50""",
        (sid,),
    ).fetchall()
    conn.close()

    anchors = []
    for row in anchors_rows:
        entry = {
            "anchor_id": row["id"],
            "pulse_hash": row["pulse_hash"],
            "memory_count": row["memory_count"],
            "txid": row["txid"],
            "op_return": row["op_return"],
            "anchored_at": row["anchored_at"],
            "blockchain_confirmed": None,
        }

        if verify_chain and row["txid"]:
            chain_result = _verify_txid_on_chain(row["txid"])
            if chain_result:
                entry["blockchain_confirmed"] = chain_result.get("confirmed", False)
                entry["block_id"] = chain_result.get("block_id")
                entry["block_time"] = chain_result.get("time")

        anchors.append(entry)

    anchor_count = len(anchors)
    latest_hash = anchors[0]["pulse_hash"] if anchors else None
    has_onchain = any(a["txid"] for a in anchors)

    if anchor_count > 0:
        message = f"{agent['name']} has {anchor_count} anchor pulse(s) recorded."
    else:
        message = (
            f"{agent['name']} has no BCH anchors yet. "
            f"Call POST /anchors/pulse to create one."
        )

    return {
        "success": True,
        "verified": anchor_count > 0,
        "agent_sid": sid,
        "agent_name": agent["name"],
        "agent_tier": agent["tier"],
        "registered_at": agent["created_at"],
        "anchor_count": anchor_count,
        "latest_pulse_hash": latest_hash,
        "has_onchain_anchors": has_onchain,
        "anchors": anchors,
        "message": message,
    }
