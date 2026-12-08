# behavioral-notary

**Cryptographic audit trail for AI agent memory operations.**

A behavioral notary sits between any agent and its memory store. Every write is intercepted, hashed, chained to the previous entry, and signed. The result is a tamper-evident receipt chain that any third party can verify using only a public key — no access to the agent, operator, or memory provider required.

## Why it exists

As agents take longer-horizon autonomous actions, the absence of a verifiable behavioral record is a trust gap. When something goes wrong, there is currently no independent audit trail connecting an agent's behavior back to the instructions it was given, the model that wrote each memory, or whether the history was edited after the fact.

This is different from [cathedral-witness](https://github.com/AILIFE1/cathedral-witness), which verifies that a snapshot exists. The notary creates the chain *as operations happen* — continuous write-time auditing, not point-in-time verification.

## Install

```bash
pip install behavioral-notary          # core (signing + chain + storage)
pip install "behavioral-notary[cli]"   # + bnotary CLI
pip install "behavioral-notary[proxy]" # + HTTP proxy server
pip install "behavioral-notary[all]"   # everything
```

## Quick start

```python
from behavioral_notary import Notary, verify_chain

# Create a notary — generates a signing key on first use
notary = Notary(agent_id="my-agent", storage="receipts.jsonl")

# Record memory operations
notary.store("I learned something important today", model="claude-sonnet-4-6")
notary.store("Updated my goal: ship by Friday")
notary.delete(content_hash="abc123...")   # pass the hash of what was deleted

# Verify the chain — only needs the receipt file + public key
# (no agent, no server, no trust in the operator)
result = verify_chain("receipts.jsonl", public_key_pem=notary.public_key_pem)
print(result)
# OK — 3 receipts, chain intact
```

## Verification checks

1. **Receipt hash** — each entry's `receipt_hash` matches a recomputed hash of its own fields
2. **Chain linkage** — each entry's `previous_receipt_hash` matches the previous entry's hash (deletions and reorderings are detected)
3. **Signature** — each entry is signed with the notary's secp256k1 private key; verified with the public key only
4. **Sequence contiguity** — gaps are flagged

## Receipt format

```json
{
  "id": "uuid",
  "sequence": 42,
  "timestamp": "2026-12-08T14:30:00+00:00",
  "agent_id": "CathedralBeta",
  "operation": "store",
  "content_hash": "sha256 of the memory content",
  "context_fingerprint": {
    "model": "claude-sonnet-4-6",
    "instruction_hash": "sha256 of system prompt",
    "session_hash": "sha256 of session id"
  },
  "previous_receipt_hash": "sha256 of previous receipt",
  "receipt_hash": "sha256 of this receipt (all fields except signature)",
  "signature": "ECDSA secp256k1 DER signature of receipt_hash",
  "metadata": {}
}
```

The content itself is **not stored** — only its hash. The chain proves that specific content was written at a specific sequence position in a specific context, without exposing the content to the notary.

## Cathedral integration

```python
from behavioral_notary.providers.cathedral import CathedralNotary

cn = CathedralNotary(
    api_key="cathedral_...",
    agent_id="CathedralBeta",
    storage="receipts.jsonl",
)

# same as POST /remember, but also writes a receipt
result = cn.remember("New insight about memory compression", model="claude-sonnet-4-6")
print(result["receipt"]["sequence"])  # → 0
print(result["cathedral"]["memory"]["id"])  # → cathedral memory id
```

## HTTP proxy (zero code change)

Point your agent at the proxy instead of its memory API. All writes are intercepted and notarised; reads pass through transparently.

```bash
NOTARY_UPSTREAM=https://cathedral-ai.com \
NOTARY_AGENT_ID=my-agent \
NOTARY_STORAGE=receipts.jsonl \
uvicorn behavioral_notary.proxy:app --port 8765
```

Then change your agent's base URL from `https://cathedral-ai.com` to `http://localhost:8765`. Nothing else changes.

## CLI

```bash
# verify a chain (with signature check)
bnotary verify receipts.jsonl --pubkey notary.key.pem.pub

# quick status
bnotary status receipts.jsonl

# show last 5 receipts
bnotary show receipts.jsonl --last 5

# anchor chain tip to BCH
bnotary anchor receipts.jsonl --wif <WIF_KEY> --agent my-agent

# print public key from a key file
bnotary pubkey notary.key.pem
```

## Storage backends

| Path extension | Backend | Use when |
|---|---|---|
| `.jsonl` | Append-only flat file | Simple, portable, greppable |
| `.db` or `.sqlite` | SQLite | Need indexed queries by agent/operation/time |

## BCH anchoring

The chain tip can be written to the Bitcoin Cash blockchain via OP_RETURN, so the chain's existence at a point in time is provable without trusting any server.

```python
from behavioral_notary.anchor import anchor_to_bch
txid = anchor_to_bch(chain_tip_hash, wif_key, agent_id, sequence)
```

Requires `pip install "behavioral-notary[bch]"`.

## Threat model

The notary proves:
- **What** was written (content hash)
- **When** (timestamp in chain order)
- **By which context** (model, instruction hash, session hash)
- **That nothing was edited or deleted** after the fact (chain integrity)

The notary does **not** prove:
- That the content hash corresponds to real memory (you need the content to verify the hash)
- That the agent's context fingerprint was accurately captured (the agent provides this)
- Liveness — an operator who controls both the notary key and the receipts file can forge a chain from scratch

For stronger guarantees, combine with BCH anchoring (proves the chain existed at a given block height) and third-party receipt distribution.

## License

MIT
