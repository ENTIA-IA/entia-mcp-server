import io
import json

import httpx
import pytest

from entia_mcp.client import EntiaAPIError, EntiaClient, parse_body
from entia_mcp.server import relay, serve


def make_client(handler, key="entia_live_test"):
    return EntiaClient(api_key=key, url="https://mcp.example/mcp", transport=httpx.MockTransport(handler))


def run(lines, client):
    out = io.StringIO()
    serve(io.StringIO("\n".join(json.dumps(x) for x in lines) + "\n"), out, client)
    return [json.loads(l) for l in out.getvalue().splitlines()]


def test_forwards_key_and_session_and_parses_sse():
    seen = []

    def handler(req):
        seen.append(req)
        body = json.loads(req.content)
        if body["method"] == "initialize":
            return httpx.Response(200, json={"jsonrpc": "2.0", "id": body["id"], "result": {}},
                                  headers={"mcp-session-id": "s1"})
        sse = "event: message\ndata: " + json.dumps({"jsonrpc": "2.0", "id": body["id"], "result": {"tools": [{"name": "verificar_empresa"}]}}) + "\n\n"
        return httpx.Response(200, text=sse, headers={"content-type": "text/event-stream"})

    client = make_client(handler)
    out = run([{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}},
               {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}], client)
    assert out[1]["result"]["tools"][0]["name"] == "verificar_empresa"
    assert seen[0].headers["x-entia-key"] == "entia_live_test"
    assert "mcp-session-id" not in seen[0].headers
    assert seen[1].headers["mcp-session-id"] == "s1"


def test_notification_202_writes_nothing():
    client = make_client(lambda req: httpx.Response(202))
    assert run([{"jsonrpc": "2.0", "method": "notifications/initialized"}], client) == []


def test_missing_key_401_becomes_jsonrpc_error_not_silence():
    client = make_client(lambda req: httpx.Response(401, text="unauthorized"), key="")
    out = run([{"jsonrpc": "2.0", "id": 7, "method": "tools/call", "params": {"name": "verificar_empresa"}}], client)
    assert out[0]["id"] == 7 and out[0]["error"]["code"] == -32001
    assert "ENTIA_API_KEY" in out[0]["error"]["message"]


def test_server_jsonrpc_error_is_passed_through_unchanged():
    err = {"jsonrpc": "2.0", "id": 3, "error": {"code": -32002, "message": "limite_gasto_mensual"}}
    client = make_client(lambda req: httpx.Response(402, json=err))
    assert run([{"jsonrpc": "2.0", "id": 3, "method": "tools/call"}], client) == [err]


def test_network_failure_answers_the_request():
    def handler(req):
        raise httpx.ConnectError("down")
    out = run([{"jsonrpc": "2.0", "id": 4, "method": "tools/list"}], make_client(handler))
    assert out[0]["id"] == 4 and "unreachable" in out[0]["error"]["message"]


def test_empty_200_for_request_is_an_error():
    out = run([{"jsonrpc": "2.0", "id": 5, "method": "tools/list"}], make_client(lambda r: httpx.Response(200, text="")))
    assert out[0]["error"]["code"] == -32603


def test_bad_json_line():
    out = io.StringIO()
    serve(io.StringIO("{not json\n"), out, make_client(lambda r: httpx.Response(200)))
    assert json.loads(out.getvalue())["error"]["code"] == -32700


def test_client_raises_on_http_error_and_rpc_error():
    with pytest.raises(EntiaAPIError) as e:
        make_client(lambda r: httpx.Response(401, text="no key"), key="").list_tools()
    assert e.value.status == 401

    def handler(req):
        body = json.loads(req.content)
        return httpx.Response(200, json={"jsonrpc": "2.0", "id": body["id"], "error": {"code": -1, "message": "nope"}})
    with pytest.raises(EntiaAPIError, match="nope"):
        make_client(handler).call_tool("verificar_empresa", {"nif": "X"})


def test_parse_body_multiline_sse():
    assert parse_body('data: {"a":\ndata: 1}\n\n', "text/event-stream") == [{"a": 1}]
