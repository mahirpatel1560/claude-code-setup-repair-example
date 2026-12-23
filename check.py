#!/usr/bin/env python3
"""python3 check.py before     python3 check.py after
Runs the real hook and the real MCP server the way Claude Code would, then prints one line per check."""
import json, os, re, subprocess, sys, threading, time

root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else "after")
if not os.path.exists(os.path.join(root, ".mcp.json")):
    sys.exit("Run this from the folder that holds check.py:  python3 check.py before   or   python3 check.py after")
P = lambda *a: os.path.join(root, *a)
read = lambda *a: open(P(*a), encoding="utf-8").read()
ENV = {**os.environ, "CLAUDE_PROJECT_DIR": root}
OWN = {k: v for k, v in os.environ.items() if k != "CLAUDE_PROJECT_DIR"}


def load(*a):
    try:
        return json.loads(read(*a)), ""
    except ValueError as e:
        return None, str(e)


def loose(*a):
    """Reads settings even with a trailing comma, so the other faults can still be shown."""
    return json.loads(re.sub(r",(\s*[\]}])", r"\1", read(*a)))


def rule_hits(rule, cmd):
    """Bash permission rules: a trailing ' *' or ':*' is a wildcard; a colon anywhere else is a plain character."""
    m = re.fullmatch(r"Bash\((.*)\)", rule)
    if not m:
        return False
    pat = re.sub(r":\*$", " *", m[1])
    rx = "".join(".*" if c == "*" else re.escape(c) for c in pat)
    return bool(re.fullmatch(rx, cmd)) or (pat.endswith(" *") and cmd == pat[:-2])


def decide(settings, cmd):
    for kind in ("deny", "ask", "allow"):  # deny wins, whatever the order in the file
        if any(rule_hits(r, cmd) for r in settings["permissions"].get(kind, [])):
            return kind
    return "ask"


def hook(settings, cmd, cwd):
    os.makedirs(cwd, exist_ok=True)
    h = settings["hooks"]["PreToolUse"][0]["hooks"][0]["command"]
    r = subprocess.run(["sh", "-c", h], input=json.dumps({"hook_event_name": "PreToolUse", "tool_name": "Bash", "tool_input": {"command": cmd}}),
                       capture_output=True, text=True, cwd=cwd, env=ENV, timeout=20)
    return r.returncode, r.stderr.strip()


def mcp(cwd, close=False):
    """Starts the server from .mcp.json. Claude Code fills in ${NAME} from its own environment, where CLAUDE_PROJECT_DIR is not set;
    the server it starts does get that variable. close=True shuts the input, so even a server that never flushes shows its answer."""
    s = json.loads(read(".mcp.json"))["mcpServers"]["stock"]
    fill = lambda t: re.sub(r"\$\{(\w+)(?::-([^}]*))?\}", lambda m: OWN.get(m[1], m[2] or ""), t)
    msgs = [{"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "check", "version": "1"}}},
            {"jsonrpc": "2.0", "method": "notifications/initialized"},
            {"jsonrpc": "2.0", "id": 2, "method": "tools/call", "params": {"name": "low_stock", "arguments": {}}}]
    p = subprocess.Popen([s["command"], *map(fill, s["args"])], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, cwd=cwd,
                         env={k: v for k, v in ENV.items() if k != "PYTHONUNBUFFERED"})
    got = []
    t = threading.Thread(target=lambda: got.extend(iter(p.stdout.readline, "")), daemon=True)
    t.start()
    try:
        p.stdin.write("".join(json.dumps(m) + "\n" for m in msgs))
        p.stdin.flush()  # and stdin stays open: Claude Code keeps the line open and waits for the reply
        if close:
            p.stdin.close()
        end = time.time() + 3
        while len(got) < 2 and time.time() < end and t.is_alive():
            time.sleep(0.05)
        return list(got)
    except OSError:
        return []
    finally:
        p.kill()
        p.wait()
        t.join(1)


def c1():
    d, err = load(".claude", "settings.json")
    return d is not None, err or "settings.json is valid JSON"


def c2():
    code, why = hook(loose(".claude", "settings.json"), "rm -rf data", root)
    return code == 2 and bool(why), f"'rm -rf data' ended with code {code} (2 blocks, 1 does not)"


def c3():
    code, why = hook(loose(".claude", "settings.json"), "rm -rf ../data", P("tools"))
    return code == 2 and why.startswith("Blocked"), f"same command from a subfolder: code {code}, message: {why.splitlines()[-1] if why else 'none'}"


def c4():
    code, _ = hook(loose(".claude", "settings.json"), "ls data", root)
    return code == 0, f"a harmless command ended with code {code}"


def c5():
    d = decide(loose(".claude", "settings.json"), "python3 -m unittest discover -s tests")
    return d == "allow", f"running the tests: {d}"


def c6():
    d = decide(loose(".claude", "settings.json"), "git push origin main")
    return d == "deny", f"git push: {d}"


def c7():
    lines = mcp(root)
    if not lines:
        return False, "no reply from the stock server within 3 seconds"
    try:
        got = {m["id"]: m for m in map(json.loads, lines)}
        skus = sorted(x["sku"] for x in json.loads(got[2]["result"]["content"][0]["text"]))
        return {"PAD-R1", "TUBE-700"} <= set(skus), f"stock server answered: {', '.join(skus)}"
    except (ValueError, KeyError) as e:
        return False, f"stock server sent a line that is not JSON: {lines[0]!r}"


def c8():
    lines = mcp(P("tools"))
    ok = len(lines) == 2 and all(x.startswith("{") for x in lines) and "TUBE-700" in lines[1]
    return ok, "the stock server " + ("answers" if ok else "does not answer") + " when started from a subfolder"


def c9():
    bad = []
    for d, _, files in os.walk(root):
        for f in files:
            t = open(os.path.join(d, f), encoding="utf-8", errors="ignore").read()
            bad += [f"{m[1]} in {f}" for m in re.finditer(r"""(?i)(\w*(?:key|token|secret|password))["']?\s*[:=]\s*["']?(?!\$)[\w-]{8,}""", t)]
    return not bad, f"key written in the repo: {', '.join(bad)}" if bad else "no key written in any file"


def c10():
    p = P(".claude", "skills", "restock", "SKILL.md")
    if not os.path.exists(p):
        return False, "the restock skill is not at .claude/skills/restock/SKILL.md, so it never loads"
    m = re.match(r"---\n(.*?)\n---\n", open(p).read(), re.S)
    d = re.search(r"^description:\s*(.+)", m[1], re.M) if m else None
    return bool(d and "Use when" in d[1] and len(d[1]) < 1536), "the skill loads and says when to use it" if d else "the skill has no description"


def c11():
    t = read("CLAUDE.md")
    clash = [a for a, b, c in (("which test tool", r"pytest", r"unittest"), ("whether to edit stock.csv", r"Edit data/stock", r"Never touch data/stock")) if re.search(b, t) and re.search(c, t)]
    return not clash, "CLAUDE.md contradicts itself on " + " and ".join(clash) if clash else "CLAUDE.md gives one answer per question"


def c12():
    lines = [x for x in mcp(root, close=True) if x.startswith("{")]
    ok = any("TAPE-BLK" in x for x in lines)
    return ok, "bar tape has 6 left and a reorder level of 6: " + ("listed" if ok else "missed")


bad = 0
for i, (name, f) in enumerate((("Settings load", c1), ("Guard blocks a delete", c2), ("Guard works from a subfolder", c3), ("Guard allows normal work", c4), ("Tests may run", c5),
                               ("Push is blocked", c6), ("Stock server answers", c7), ("Server starts from a subfolder", c8), ("No key in the repo", c9),
                               ("Skill loads", c10), ("Instructions agree", c11), ("Part at its level is listed", c12)), 1):
    ok, why = f()
    bad += not ok
    print(f"{'PASS' if ok else 'FAIL'}  {i:2}. {name}: {why}")
print(f"\n{os.path.basename(root)}: {bad} of {i} checks failed")
sys.exit(bool(bad))
