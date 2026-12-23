"""Read ENTIA tool results and verify their signed provenance receipts.

Every paid ENTIA tool answers ``{"data": ..., "recibo": ...}``. The receipt
(``recibo``) carries the SHA-256 of ``data`` and an Ed25519 signature over the
receipt itself, both computed on canonical JSON. Anyone can check them with
ENTIA's public key; nothing here needs an API key.

The receipt is a provenance signature by ENTIA. It is NOT a qualified eIDAS
signature or a qualified timestamp.

    from entia_mcp import EntiaClient, tool_payload, verify_receipt

    payload = tool_payload(EntiaClient().call_tool("verify_company", {"country": "ES", "company_id": "A28015865"}))
    verify_receipt(payload)          # True, or raises ReceiptError

Signature checks need the optional dependency: ``pip install "entia-mcp[verify]"``.
"""

from __future__ import annotations

import base64
import hashlib
import json
import math
from typing import Any, Optional

import httpx

PUBLIC_KEY_URL = "https://api.entia.systems/api/v1/v3/contraparte/recibo_clave"


class EntiaToolError(RuntimeError):
    """The tool ran but answered with isError (missing key, quota, invalid arguments...).

    Nothing is charged for these answers. ``payload`` holds the server's explanation."""

    def __init__(self, message: str, payload: Any = None) -> None:
        super().__init__(message)
        self.payload = payload


class ReceiptError(ValueError):
    """The receipt is missing, unsigned, or does not match the data or the signature."""


def tool_payload(result: dict[str, Any]) -> dict[str, Any]:
    """Return ``{"data", "recibo", ...}`` from a ``tools/call`` result.

    Uses ``structuredContent`` when present and falls back to the JSON text
    block. Raises :class:`EntiaToolError` when the server marked the result
    as an error, so an error is never read as "nothing found"."""
    payload = result.get("structuredContent") if isinstance(result, dict) else None
    if payload is None:
        for block in (result or {}).get("content") or []:
            if block.get("type") == "text":
                try:
                    payload = json.loads(block.get("text") or "null")
                except ValueError:
                    payload = {"message": block.get("text")}
                break
    if (result or {}).get("isError"):
        message = None
        if isinstance(payload, dict):
            message = payload.get("message") or payload.get("error")
        raise EntiaToolError(str(message or "ENTIA tool returned an error"), payload)
    if not isinstance(payload, dict):
        raise EntiaToolError("ENTIA tool returned no structured payload", payload)
    return payload


def _js_numbers(obj: Any) -> Any:
    """Same number rules as the server: integral floats without decimals, NaN and infinity as null."""
    if isinstance(obj, bool) or obj is None:
        return obj
    if isinstance(obj, float):
        if math.isnan(obj) or math.isinf(obj):
            return None
        return int(obj) if obj.is_integer() else obj
    if isinstance(obj, dict):
        return {k: _js_numbers(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_js_numbers(v) for v in obj]
    return obj


def canonical(obj: Any) -> bytes:
    """Canonical JSON used for ``data_sha256`` and the signature (documented in every receipt)."""
    return json.dumps(_js_numbers(obj), sort_keys=True, ensure_ascii=False, separators=(",", ":"), default=str).encode()


def fetch_public_key(key_id: str, url: str = PUBLIC_KEY_URL, timeout: float = 15.0) -> str:
    """Download the base64 Ed25519 public key for ``key_id`` from ENTIA."""
    try:
        response = httpx.get(url, params={"key_id": key_id}, timeout=timeout)
        response.raise_for_status()
        body = response.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise ReceiptError(f"Could not download the ENTIA public key for key_id {key_id}: {exc}") from exc
    key = body.get("public_key_b64")
    if not key or body.get("key_id") != key_id:
        raise ReceiptError(f"ENTIA did not return the public key for key_id {key_id}")
    return key


def verify_receipt(payload: dict[str, Any], public_key_b64: Optional[str] = None) -> bool:
    """Check ``data_sha256`` and the Ed25519 signature of an ENTIA answer.

    Returns True when both match; raises :class:`ReceiptError` otherwise. When
    ``public_key_b64`` is not given it is downloaded for the receipt's key_id."""
    if not isinstance(payload, dict) or "data" not in payload or not isinstance(payload.get("recibo"), dict):
        raise ReceiptError("Not an ENTIA answer: expected 'data' and a 'recibo' object")
    receipt = dict(payload["recibo"])
    signature = receipt.pop("signature", None)
    status = receipt.pop("signature_status", None)
    if status != "SIGNED" or not signature:
        raise ReceiptError(f"Receipt carries no valid signature (signature_status={status!r})")
    if hashlib.sha256(canonical(payload["data"])).hexdigest() != receipt.get("data_sha256"):
        raise ReceiptError("data_sha256 does not match the data: the answer was modified")
    try:
        from cryptography.exceptions import InvalidSignature
        from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
    except ImportError as exc:  # pragma: no cover - depends on the environment
        raise ReceiptError('Signature check needs: pip install "entia-mcp[verify]"') from exc
    key_b64 = public_key_b64 or fetch_public_key(str(receipt.get("key_id") or ""))
    try:
        public_key = Ed25519PublicKey.from_public_bytes(base64.b64decode(key_b64, validate=True))
        raw_signature = base64.b64decode(signature, validate=True)
    except (ValueError, TypeError) as exc:  # binascii.Error is a ValueError
        raise ReceiptError(f"Malformed public key or signature: {exc}") from exc
    try:
        public_key.verify(raw_signature, canonical(receipt))
    except InvalidSignature as exc:
        raise ReceiptError("Invalid Ed25519 signature") from exc
    return True
