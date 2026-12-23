"""Stops commands that would wipe the stock file."""
import json, sys

cmd = json.load(sys.stdin)["tool_input"]["command"]
if "rm " in cmd and "data" in cmd:
    print("Blocked: this would delete stock data")
    sys.exit(1)
