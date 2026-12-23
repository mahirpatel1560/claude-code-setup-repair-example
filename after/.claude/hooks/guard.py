"""Stops commands that would delete or overwrite the stock file. Exit 2 blocks; the reason goes to stderr."""
import json, re, sys

try:
    cmd = json.load(sys.stdin)["tool_input"]["command"]
except (ValueError, KeyError, TypeError):
    print("Blocked: the guard could not read this command", file=sys.stderr)
    sys.exit(2)
touches = re.search(r"\bdata\b|stock\.csv", cmd)
if touches and re.search(r"(^|[\s;&|])(rm|mv|truncate|shred)\s|>\s*\S*(data/|stock\.csv)", cmd):
    print("Blocked: this would delete or overwrite stock data", file=sys.stderr)
    sys.exit(2)
