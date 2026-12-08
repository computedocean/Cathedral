"""
Cryptographic primitives for the behavioral notary.

Uses secp256k1 (same curve as BCH/BTC) so receipts can be anchored
on-chain without key translation.
"""
import hashlib, json, os
from typing import Optional

try:
    from cryptography.hazmat.primitives.asymmetric import ec
    from cryptography.hazmat.primitives.asymmetric.utils import decode_dss_signature, encode_dss_signature
    from cryptography.hazmat.primitives import hashes, serialization
    from cryptography.hazmat.backends import default_backend
    _CRYPTO_AVAILABLE = True
except ImportError:
    _CRYPTO_AVAILABLE = False


def sha256(data: str | bytes) -> str:
    if isinstance(data, str):
        data = data.encode()
    return hashlib.sha256(data).hexdigest()


def canonical_json(obj: dict) -> str:
    """Deterministic JSON serialisation (sorted keys, no whitespace)."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def receipt_hash(receipt: dict) -> str:
    """Hash a receipt dict, excluding the 'signature' and 'receipt_hash' fields."""
    stripped = {k: v for k, v in receipt.items() if k not in ("signature", "receipt_hash")}
    return sha256(canonical_json(stripped))


class NotaryKey:
    """ECDSA secp256k1 key pair for signing receipts."""

    def __init__(self, private_key=None):
        if not _CRYPTO_AVAILABLE:
            raise ImportError("pip install cryptography")
        if private_key is None:
            self._priv = ec.generate_private_key(ec.SECP256K1(), default_backend())
        else:
            self._priv = private_key

    # ── serialisation ────────────────────────────────────────────────────────

    def private_pem(self) -> str:
        return self._priv.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        ).decode()

    def public_pem(self) -> str:
        return self._priv.public_key().public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        ).decode()

    @classmethod
    def from_pem(cls, pem: str) -> "NotaryKey":
        priv = serialization.load_pem_private_key(pem.encode(), password=None)
        return cls(private_key=priv)

    @classmethod
    def load_or_create(cls, path: str) -> "NotaryKey":
        if os.path.exists(path):
            return cls.from_pem(open(path).read())
        key = cls()
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        open(path, "w").write(key.private_pem())
        return key

    # ── sign / verify ─────────────────────────────────────────────────────────

    def sign(self, hex_hash: str) -> str:
        """Sign a hex hash string. Returns hex-encoded DER signature."""
        sig = self._priv.sign(bytes.fromhex(hex_hash), ec.ECDSA(hashes.SHA256()))
        return sig.hex()

    def verify(self, hex_hash: str, hex_sig: str) -> bool:
        try:
            self._priv.public_key().verify(
                bytes.fromhex(hex_sig),
                bytes.fromhex(hex_hash),
                ec.ECDSA(hashes.SHA256()),
            )
            return True
        except Exception:
            return False

    @staticmethod
    def verify_with_public_pem(public_pem: str, hex_hash: str, hex_sig: str) -> bool:
        """Verify using only a public key PEM — no private key needed."""
        if not _CRYPTO_AVAILABLE:
            raise ImportError("pip install cryptography")
        try:
            pub = serialization.load_pem_public_key(public_pem.encode())
            pub.verify(bytes.fromhex(hex_sig), bytes.fromhex(hex_hash), ec.ECDSA(hashes.SHA256()))
            return True
        except Exception:
            return False
