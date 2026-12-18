"""Receipt verification against a real production answer (verificar_empresa A28015865, 2026-12-17)
and the failure cases a client must never read as success."""

import copy
import json
from pathlib import Path

import pytest

from entia_mcp import EntiaToolError, ReceiptError, tool_payload, verify_receipt
from entia_mcp.receipt import canonical

FIXTURE = json.loads((Path(__file__).parent / "fixtures" / "verificar_empresa_A28015865.json").read_text())
# https://api.entia.systems/api/v1/v3/contraparte/recibo_clave?key_id=4a148b15bf4aeb2b (estado: vigente)
PUBLIC_KEY = "oq9s/dLa9dHTolOeJOgC1ZlEsoiG3DgmyjV2ehxiBww="


def test_real_production_receipt_verifies():
    assert verify_receipt(copy.deepcopy(FIXTURE), PUBLIC_KEY) is True


def test_tampered_data_is_rejected():
    p = copy.deepcopy(FIXTURE)
    p["data"]["coincidencias"][0]["razon_social"] = "OTRA SA"
    with pytest.raises(ReceiptError, match="data_sha256"):
        verify_receipt(p, PUBLIC_KEY)


def test_tampered_receipt_is_rejected():
    p = copy.deepcopy(FIXTURE)
    p["recibo"]["issued_at"] = "2020-01-01T00:00:00Z"
    with pytest.raises(ReceiptError, match="signature"):
        verify_receipt(p, PUBLIC_KEY)


def test_unsigned_receipt_is_rejected():
    p = copy.deepcopy(FIXTURE)
    p["recibo"]["signature"] = None
    p["recibo"]["signature_status"] = "UNSIGNED_NO_KEY"
    with pytest.raises(ReceiptError, match="no valid signature"):
        verify_receipt(p, PUBLIC_KEY)


def test_wrong_key_is_rejected():
    with pytest.raises(ReceiptError):
        verify_receipt(copy.deepcopy(FIXTURE), "A" * 43 + "=")


def test_not_an_entia_answer():
    with pytest.raises(ReceiptError):
        verify_receipt({"data": {}}, PUBLIC_KEY)


def test_canonical_matches_server_rules():
    assert canonical({"b": 1.0, "a": "ñ", "c": float("nan")}) == '{"a":"ñ","b":1,"c":null}'.encode()


def test_tool_payload_prefers_structured_content():
    assert tool_payload({"structuredContent": FIXTURE, "content": []})["recibo"]["key_id"] == "4a148b15bf4aeb2b"


def test_tool_payload_falls_back_to_text_block():
    result = {"content": [{"type": "text", "text": json.dumps(FIXTURE)}]}
    assert tool_payload(result)["data"]["encontrada"] is True


def test_tool_error_is_raised_never_read_as_empty():
    result = {"isError": True, "content": [{"type": "text", "text": json.dumps({"error": "unauthorized", "message": "API key required"})}]}
    with pytest.raises(EntiaToolError, match="API key required"):
        tool_payload(result)


def test_result_without_payload_is_an_error():
    with pytest.raises(EntiaToolError):
        tool_payload({"content": []})


def test_public_key_download_failure_is_a_receipt_error(monkeypatch):
    import httpx

    def boom(*a, **k):
        raise httpx.ConnectError("offline")

    monkeypatch.setattr(httpx, "get", boom)
    with pytest.raises(ReceiptError, match="public key"):
        verify_receipt(copy.deepcopy(FIXTURE))


def test_public_key_for_another_key_id_is_rejected(monkeypatch):
    import httpx

    monkeypatch.setattr(httpx, "get", lambda *a, **k: httpx.Response(200, json={"key_id": "other", "public_key_b64": PUBLIC_KEY},
                                                                          request=httpx.Request("GET", "https://x")))
    with pytest.raises(ReceiptError):
        verify_receipt(copy.deepcopy(FIXTURE))


@pytest.mark.parametrize("recibo", [None, "x", []])
def test_malformed_recibo_is_a_receipt_error(recibo):
    with pytest.raises(ReceiptError):
        verify_receipt({"data": {}, "recibo": recibo}, PUBLIC_KEY)


def test_malformed_signature_is_a_receipt_error():
    p = copy.deepcopy(FIXTURE)
    p["recibo"]["signature"] = "not base64!!"
    with pytest.raises(ReceiptError, match="Malformed"):
        verify_receipt(p, PUBLIC_KEY)


@pytest.mark.parametrize("key", ["AAAA", "not base64!!"])
def test_malformed_public_key_is_a_receipt_error(key):
    with pytest.raises(ReceiptError):
        verify_receipt(copy.deepcopy(FIXTURE), key)
