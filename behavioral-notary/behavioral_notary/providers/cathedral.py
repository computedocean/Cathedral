"""
Cathedral API wrapper with built-in notarisation.

Drop-in replacement for direct Cathedral API calls that records every
write to the behavioral notary chain.

Usage:
    from behavioral_notary.providers.cathedral import CathedralNotary

    cn = CathedralNotary(
        api_key="cathedral_...",
        agent_id="CathedralBeta",
        storage="receipts.jsonl",
    )

    # same as POST /remember
    receipt = cn.remember("I learned something important today", model="claude-sonnet-4-6")

    # snapshot with notarisation
    receipt = cn.snapshot()
"""
import requests
from typing import Optional

from ..notary import Notary

CATHEDRAL_BASE = "https://cathedral-ai.com"


class CathedralNotary:
    def __init__(
        self,
        api_key: str,
        agent_id: str,
        storage: str = "receipts.jsonl",
        key_path: str = "notary.key.pem",
        base_url: str = CATHEDRAL_BASE,
    ):
        self._api_key = api_key
        self._base = base_url.rstrip("/")
        self.notary = Notary(agent_id=agent_id, storage=storage, key_path=key_path)
        self._headers = {"Authorization": f"Bearer {api_key}"}

    def _post(self, path: str, body: dict) -> dict:
        r = requests.post(self._base + path, json=body, headers=self._headers, timeout=20)
        r.raise_for_status()
        return r.json()

    def remember(
        self,
        content: str,
        *,
        model: Optional[str] = None,
        reasoning: Optional[str] = None,
        session_id: Optional[str] = None,
    ) -> dict:
        """POST /remember and notarise the write."""
        body = {"content": content}
        if model:
            body["source_model"] = model
        if reasoning:
            body["reasoning"] = reasoning

        result = self._post("/remember", body)

        receipt = self.notary.store(
            content,
            model=model,
            session_id=session_id,
            metadata={"cathedral_id": result.get("memory", {}).get("id")},
        )
        return {"cathedral": result, "receipt": receipt}

    def snapshot(self, session_id: Optional[str] = None) -> dict:
        """POST /snapshot and notarise."""
        result = self._post("/snapshot", {})
        # snapshot content = the full snapshot payload
        receipt = self.notary.snapshot(
            result,
            session_id=session_id,
            metadata={"snapshot_id": result.get("snapshot", {}).get("id")},
        )
        return {"cathedral": result, "receipt": receipt}

    def forget(self, memory_id: str, session_id: Optional[str] = None) -> dict:
        """DELETE /memories/{id} and notarise."""
        r = requests.delete(
            f"{self._base}/memories/{memory_id}",
            headers=self._headers,
            timeout=20,
        )
        r.raise_for_status()
        receipt = self.notary.delete(memory_id, session_id=session_id)
        return {"cathedral": r.json(), "receipt": receipt}

    @property
    def public_key_pem(self) -> str:
        return self.notary.public_key_pem

    @property
    def chain_length(self) -> int:
        return self.notary.chain_length
