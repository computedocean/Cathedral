"""
Core chain integrity tests — no network, no BCH, no FastAPI.
"""
import os, sys, tempfile, json
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from behavioral_notary import Notary, verify_chain, content_hash_of
from behavioral_notary.crypto import NotaryKey


def test_basic_chain(tmp_path):
    receipts = str(tmp_path / "r.jsonl")
    key_path = str(tmp_path / "k.pem")

    n = Notary(agent_id="test-agent", storage=receipts, key_path=key_path)
    r1 = n.store("memory A", model="claude-sonnet-4-6")
    r2 = n.store("memory B")
    r3 = n.delete(content_hash_of("memory A"))

    assert r1["sequence"] == 0
    assert r2["sequence"] == 1
    assert r3["sequence"] == 2
    assert r3["previous_receipt_hash"] == r2["receipt_hash"]
    assert n.chain_length == 3


def test_verify_valid(tmp_path):
    receipts = str(tmp_path / "r.jsonl")
    key_path = str(tmp_path / "k.pem")

    n = Notary(agent_id="test-agent", storage=receipts, key_path=key_path)
    n.store("alpha")
    n.store("beta")
    n.snapshot({"id": "snap-1", "memories": ["alpha", "beta"]})

    result = verify_chain(receipts, public_key_pem=n.public_key_pem)
    assert result.valid, str(result)
    assert result.total == 3


def test_verify_tampered(tmp_path):
    receipts = str(tmp_path / "r.jsonl")
    key_path = str(tmp_path / "k.pem")

    n = Notary(agent_id="test-agent", storage=receipts, key_path=key_path)
    n.store("alpha")
    n.store("beta")

    # tamper: rewrite second line with altered content_hash
    lines = open(receipts).readlines()
    second = json.loads(lines[1])
    second["content_hash"] = "0" * 64
    lines[1] = json.dumps(second) + "\n"
    open(receipts, "w").writelines(lines)

    result = verify_chain(receipts, public_key_pem=n.public_key_pem)
    assert not result.valid
    assert any("tampered" in e or "mismatch" in e for e in result.errors)


def test_verify_deleted_entry(tmp_path):
    receipts = str(tmp_path / "r.jsonl")
    key_path = str(tmp_path / "k.pem")

    n = Notary(agent_id="test-agent", storage=receipts, key_path=key_path)
    n.store("alpha")
    n.store("beta")
    n.store("gamma")

    # delete middle entry
    lines = open(receipts).readlines()
    open(receipts, "w").writelines([lines[0], lines[2]])

    result = verify_chain(receipts, public_key_pem=n.public_key_pem)
    assert not result.valid


def test_sqlite_backend(tmp_path):
    receipts = str(tmp_path / "r.db")
    key_path = str(tmp_path / "k.pem")

    n = Notary(agent_id="sqlite-agent", storage=receipts, key_path=key_path)
    n.store("hello sqlite")
    n.store("second memory")

    result = verify_chain(receipts, public_key_pem=n.public_key_pem)
    assert result.valid
    assert result.total == 2


def test_key_persistence(tmp_path):
    receipts = str(tmp_path / "r.jsonl")
    key_path = str(tmp_path / "k.pem")

    n1 = Notary(agent_id="persist-test", storage=receipts, key_path=key_path)
    n1.store("first")
    pub1 = n1.public_key_pem

    # second Notary loads same key
    n2 = Notary(agent_id="persist-test", storage=receipts, key_path=key_path)
    n2.store("second")
    pub2 = n2.public_key_pem

    assert pub1 == pub2
    result = verify_chain(receipts, public_key_pem=pub1)
    assert result.valid
    assert result.total == 2


if __name__ == "__main__":
    import tempfile, pathlib
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            with tempfile.TemporaryDirectory() as d:
                try:
                    fn(pathlib.Path(d))
                    print(f"  PASS  {name}")
                except Exception as e:
                    print(f"  FAIL  {name}: {e}")
