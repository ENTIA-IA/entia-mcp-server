"""Verify a saved ENTIA answer offline: data hash + Ed25519 signature. No API key needed.

    pip install "entia-mcp[verify] @ git+https://github.com/ENTIA-IA/entia-mcp-server"
    python examples/python/verify_receipt.py answer.json

answer.json is the tool result payload ({"data": ..., "recibo": ...}). The public key is downloaded
from https://api.entia.systems/api/v1/v3/contraparte/recibo_clave for the receipt's key_id.
The receipt is a provenance signature by ENTIA, not a qualified eIDAS signature.
"""

import json
import sys

from entia_mcp import ReceiptError, verify_receipt

payload = json.load(open(sys.argv[1], encoding="utf-8"))
try:
    verify_receipt(payload)
except ReceiptError as exc:
    print(f"INVALID: {exc}")
    sys.exit(1)
r = payload["recibo"]
print(f"VALID: receipt {r['receipt_id']} for {r['tool']} issued {r['issued_at']} (key {r['key_id']})")
