"""Check a supplier before onboarding or paying it: identity + sanctions, with signed receipts.

    pip install "entia-mcp[verify] @ git+https://github.com/ENTIA-IA/entia-mcp-server"
    ENTIA_API_KEY=entia_live_... python examples/python/supplier_check.py A28015865
    ENTIA_API_KEY=entia_live_... python examples/python/supplier_check.py --pais NO --id 923609016

Cost on the Por uso plan (prices exclude taxes): verify_company EUR 0.05 when the company is found,
screen_sanctions EUR 0.25 when the screening is fully evaluated. Failed calls and answers without data
are not charged. Get a key at https://entia.systems/mcp-setup

The decision is fail-closed: anything other than exactly one company found, a complete screening with no
match and two verified receipts goes to human review. A sanctions match always requires human review; no match does not replace due
diligence.
"""

from __future__ import annotations

import argparse
import json
import sys

from entia_mcp import EntiaAPIError, EntiaClient, EntiaToolError, ReceiptError, tool_payload, verify_receipt


def one_company(identity: dict) -> bool:
    """Exactly one company in the register, no homonyms."""
    if identity.get("encontrada") is not True or identity.get("aviso_homonimos"):
        return False
    n = len(identity.get("coincidencias") or [])
    return n == 1 or (n == 0 and bool(identity.get("identidad")))


def decide(identity: dict, screening: dict, receipts_ok: bool) -> str:
    if screening.get("resultado") == "COINCIDENCIA":
        return "BLOCK"            # exact match on a sanctions list: stop and escalate
    if not one_company(identity):
        return "REVIEW"           # not found, or more than one company matches
    if not receipts_ok:
        return "REVIEW"           # an answer could not be verified against ENTIA's signature
    if screening.get("resultado") != "SIN_COINCIDENCIAS" or screening.get("cobertura_parcial"):
        return "REVIEW"           # possible match, not evaluated, or partial coverage
    return "OK"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("nif", nargs="?", help="Spanish legal-entity NIF/CIF, e.g. A28015865")
    parser.add_argument("--pais", help="ES, FR, GB, NO, FI, EE, IE or LEI")
    parser.add_argument("--id", help="Official id in that country, or the LEI")
    parser.add_argument("--nombre", help="Legal name (used for screening too)")
    args = parser.parse_args()
    query = {k: v for k, v in {"nif": args.nif, "pais": args.pais, "id": args.id, "nombre": args.nombre}.items() if v}
    if not query:
        parser.error("give a NIF, or --pais and --id, or --nombre")

    client = EntiaClient()
    try:
        # A legal name alone is looked up in Spain: verify_company asks for the country explicitly.
        by_name_only = not (args.nif or args.pais)
        identity = tool_payload(client.call_tool("verify_company", {"pais": "ES", **query} if by_name_only else query))
        screening = tool_payload(client.call_tool("screen_sanctions", query))
    except (EntiaAPIError, EntiaToolError) as exc:
        print(f"ENTIA call failed, nothing approved: {exc}", file=sys.stderr)
        return 2

    receipts, receipts_ok = [], True
    for name, payload in (("verify_company", identity), ("screen_sanctions", screening)):
        try:
            verify_receipt(payload)
            status = "verified"
        except ReceiptError as exc:
            status = f"NOT verified: {exc}"
            receipts_ok = False
        receipts.append({"tool": name, "receipt_id": (payload.get("recibo") or {}).get("receipt_id"), "signature": status})

    report = {
        "decision": decide(identity["data"], screening["data"], receipts_ok),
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
