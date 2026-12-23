"""A small MCP server with one tool: low_stock. It talks JSON, one message per line, on stdout. Everything else goes to stderr."""
import csv, json, os, sys

STOCK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "stock.csv")
TOOL = {"name": "low_stock", "description": "Parts at or under their reorder level, with supplier.",
        "inputSchema": {"type": "object", "properties": {}}}


def low_stock():
    with open(STOCK, newline="") as f:
        return [r for r in csv.DictReader(f) if int(r["on_hand"]) <= int(r["reorder_at"])]


def answer(msg):
    m = msg.get("method")
    if m == "initialize":
        return {"protocolVersion": msg["params"]["protocolVersion"], "capabilities": {"tools": {}},
                "serverInfo": {"name": "stock", "version": "1.0"}}
    if m == "ping":
        return {}
    if m == "tools/list":
        return {"tools": [TOOL]}
    if m == "tools/call" and msg["params"]["name"] == "low_stock":
        return {"content": [{"type": "text", "text": json.dumps(low_stock())}]}
    raise LookupError(m)


print("stock server ready", file=sys.stderr)
for line in sys.stdin:
    if not line.strip():
        continue
    msg = json.loads(line)
    if "id" not in msg:  # a notification gets no reply
        continue
    out = {"jsonrpc": "2.0", "id": msg["id"]}
    try:
        out["result"] = answer(msg)
    except LookupError as e:
        out["error"] = {"code": -32601, "message": f"unknown: {e}"}
    print(json.dumps(out), flush=True)
