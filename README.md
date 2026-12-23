# A broken Claude Code setup, and the repaired one

Lantern Street Bikes is a made-up shop. `before/` is a setup with the faults that stop these projects in practice. `after/` is the same project, repaired. One script tests both.

```
git clone https://github.com/mahirpatel1560/claude-code-setup-repair-example
cd claude-code-setup-repair-example
python3 check.py before    # 11 of 12 checks fail
python3 check.py after     # all 12 pass
```

You need Python 3.8 or newer on a Mac or Linux. On Windows, use WSL. After the download there is nothing to install, no key and no network.

Three words used below. A **hook** is a small script Claude Code runs before it acts, here to stop a bad command. An **MCP server** is a small program that gives Claude a tool, here a look at the stock. **Permissions** are the lists of commands Claude may or may not run. `check.py` runs this project's own hook and server and reads its settings.

## What was wrong

| You would notice | Cause | Repair |
| --- | --- | --- |
| None of the project settings apply | A trailing comma in `settings.json` | Valid JSON |
| The guard prints "Blocked" and doesn't stop the delete | The hook ended with code 1, which Claude Code treats as a failed hook and carries on. Code 2 blocks | Exit 2, with the reason on stderr |
| Once Claude moves into a subfolder, every command is refused | The hook path was relative, so Python could not find the file and ended with code 2 | Path starts at `$CLAUDE_PROJECT_DIR` |
| Claude is not allowed to run the tests | `deny` had `python3 *`. Deny wins over allow, even over a narrower allow | Deny only what must not run |
| `git push` was meant to be blocked and is not | `git:* push`: a colon in the middle is an ordinary character | `git push *` |
| The stock server never connects: "timed out" | It answers with `print()` and never flushes, so the replies sit in a buffer while Claude waits | `flush=True` on every reply |
| The server fails when it isn't started in the project folder | Relative paths to the script and the data | The start command uses `$CLAUDE_PROJECT_DIR`, which Claude Code gives the server. The script finds the data from its own location |
| A supplier key sits in the repo | Written into `.mcp.json` | Read from the environment. A real key would also need replacing, because git keeps the old one |
| "What should we reorder?" gives a guess | The skill file was in the wrong place, so it never loaded. It also didn't say when to use it | `.claude/skills/restock/SKILL.md` with a "Use when" line |
| Claude picks a different test tool each day | `CLAUDE.md` said both | One answer per question |
| Parts exactly at their reorder level are left off | The server compared with `<` | `<=` |

## Limits

- Start Claude Code in the project folder itself. `$CLAUDE_PROJECT_DIR` is the folder the session started in, so starting it in a subfolder leaves out the guard and the server.
- The guard catches ordinary mistakes. It is not a security wall: `rm -rf *` or `cp /dev/null data/stock.csv` gets past it. Use a sandbox for that.
- `check.py` copies the parts of the permission rules this project uses, not all of them. The key and instruction checks look for these faults, not every possible one.
- The real program (Claude Code 2.1.357, December 2026) calls the "before" settings file invalid and gives no settings error on "after". The other checks follow the published rules and were not seen in a live chat.

Built by Mahir Patel, UIUC electrical engineering student, with AI help. The shop, the key and the stock are invented.
