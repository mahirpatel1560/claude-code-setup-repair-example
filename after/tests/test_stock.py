import json, os, subprocess, sys, unittest

SERVER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools", "stock_server.py")


class Stock(unittest.TestCase):
    def test_low_stock_and_unknown_tool(self):
        ask = [{"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": "low_stock"}},
               {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "nope"}}]
        r = subprocess.run([sys.executable, SERVER], input="\n".join(map(json.dumps, ask)) + "\n", capture_output=True, text=True)
        a, b = map(json.loads, r.stdout.splitlines())
        self.assertEqual([x["sku"] for x in json.loads(a["result"]["content"][0]["text"])], ["TUBE-700", "PAD-R1", "TAPE-BLK"])
        self.assertIn("error", b)


if __name__ == "__main__":
    unittest.main()
