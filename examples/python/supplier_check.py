"""Check a supplier before onboarding or paying it: identity + sanctions, with signed receipts.

    pip install "entia-mcp[verify] @ git+https://github.com/ENTIA-IA/entia-mcp-server"
    ENTIA_API_KEY=entia_live_... python examples/python/supplier_check.py A28015865
    ENTIA_API_KEY=entia_live_... python examples/python/supplier_check.py --pais NO --id 923609016

Cost on the Por uso plan (prices exclude taxes): verificar_empresa EUR 0.05 when the company is found,
riesgo_sanciones EUR 0.25 when the screening is fully evaluated. Failed calls and answers without data
are not charged. Get a key at https://entia.systems/mcp-setup

The decision is fail-closed: anything other than a found company with a complete screening and no match
goes to human review. A sanctions match always requires human review; no match does not replace due
diligence.
"""

from __future__ import annotations

import argparse
import json
import sys

from entia_mcp import EntiaAPIError, EntiaClient, EntiaToolError, ReceiptError, tool_payload, verify_receipt


def decide(identity: dict, screening: dict) -> str:
    if screening.get("resultado") == "COINCIDENCIA":
        return "BLOCK"            # exact match on a sanctions list: stop and escalate
    if not identity.get("encontrada"):
        return "REVIEW"           # not found in the official register
    if screening.get("resultado") != "SIN_COINCIDENCIAS" or screening.get("cobertura_parcial"):
        return "REVIEW"           # possible match, not evaluated, or partial coverage
    return "OK"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("nif", nargs="?", help="Spanish legal-entity NIF/CIF, e.g. A28015865")
    parser.add_argument("--pais", help="ES, FR, GB, NO, FI, IE or LEI")
    parser.add_argument("--id", help="Official id in that country, or the LEI")
    parser.add_argument("--nombre", help="Legal name (used for screening too)")
    args = parser.parse_args()
    query = {k: v for k, v in {"nif": args.nif, "pais": args.pais, "id": args.id, "nombre": args.nombre}.items() if v}
    if not query:
        parser.error("give a NIF, or --pais and --id, or --nombre")

    client = EntiaClient()
    try:
        identity = tool_payload(client.call_tool("verificar_empresa", query))
        screening = tool_payload(client.call_tool("riesgo_sanciones", query))
    except (EntiaAPIError, EntiaToolError) as exc:
        print(f"ENTIA call failed, nothing approved: {exc}", file=sys.stderr)
        return 2

    receipts = []
    for name, payload in (("verificar_empresa", identity), ("riesgo_sanciones", screening)):
        try:
            verify_receipt(payload)
            status = "verified"
        except ReceiptError as exc:
            status = f"NOT verified: {exc}"
        receipts.append({"tool": name, "receipt_id": payload["recibo"].get("receipt_id"), "signature": status})

    report = {
        "decision": decide(identity["data"], screening["data"]),
        "company": identity["data"].get("coincidencias") or identity["data"].get("identidad"),
        "sanctions": {"resultado": screening["data"].get("resultado"),
                      "coincidencias": screening["data"].get("coincidencias"),
                      "lists_updated": screening["data"].get("fechas_listas")},
        "receipts": receipts,
    }
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["decision"] == "OK" else 1


if __name__ == "__main__":
    sys.exit(main())
