// Check a supplier before onboarding or paying it: identity + sanctions. Node 18+, no dependencies.
//
//   ENTIA_API_KEY=entia_live_... node examples/node/supplier_check.mjs A28015865
//
// Cost on the Por uso plan (prices exclude taxes): verificar_empresa EUR 0.05 when the company is found,
// riesgo_sanciones EUR 0.25 when the screening is fully evaluated. Failed calls and answers without data
// are not charged. Get a key at https://entia.systems/mcp-setup
//
// Fail-closed: anything other than a found company with a complete screening and no match is REVIEW.

const URL_MCP = process.env.ENTIA_MCP_URL || "https://mcp.entia.systems/mcp";
const KEY = process.env.ENTIA_API_KEY;
let rpcId = 0;

async function callTool(name, args) {
  const res = await fetch(URL_MCP, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      Accept: "application/json, text/event-stream",
      ...(KEY ? { "X-ENTIA-Key": KEY } : {}),
    },
    body: JSON.stringify({ jsonrpc: "2.0", id: ++rpcId, method: "tools/call", params: { name, arguments: args } }),
  });
  const text = await res.text();
  // The server answers JSON; accept SSE framing too.
  const json = JSON.parse(text.trim().startsWith("{") ? text : text.split("\n").find((l) => l.startsWith("data:")).slice(5));
  if (json.error) throw new Error(`${name}: ${json.error.message} (HTTP ${res.status})`);
  const r = json.result || {};
  const payload = r.structuredContent || JSON.parse(r.content?.find((c) => c.type === "text")?.text || "null");
  if (r.isError || !payload?.data) throw new Error(`${name}: ${payload?.message || payload?.error || "tool error"} (HTTP ${res.status})`);
  return payload;
}

const nif = process.argv[2];
if (!nif) {
  console.error("usage: node supplier_check.mjs <NIF>");
  process.exit(64);
}

try {
  const identity = await callTool("verificar_empresa", { nif });
  const screening = await callTool("riesgo_sanciones", { nif });
  const s = screening.data;
  const decision =
    s.resultado === "COINCIDENCIA" ? "BLOCK"
    : !identity.data.encontrada ? "REVIEW"
    : s.resultado !== "SIN_COINCIDENCIAS" || s.cobertura_parcial ? "REVIEW"
    : "OK";
  console.log(JSON.stringify({
    decision,
    company: identity.data.coincidencias,
    sanctions: { resultado: s.resultado, coincidencias: s.coincidencias, lists_updated: s.fechas_listas },
    receipts: [identity.recibo.receipt_id, screening.recibo.receipt_id],
  }, null, 2));
  process.exit(decision === "OK" ? 0 : 1);
} catch (err) {
  console.error(`ENTIA call failed, nothing approved: ${err.message}`);
  process.exit(2);
}
