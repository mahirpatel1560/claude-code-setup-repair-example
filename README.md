# A broken Claude Code setup, and the repaired one

Lantern Street Bikes is a made-up shop. `before/` is a setup with the faults that stop these projects in practice. `after/` is the same project, repaired. One script proves both.

```
python3 check.py before    # 10 of 11 checks fail
python3 check.py after     # all 11 pass
```

You need Python 3.8 or newer. Nothing to install, no key, no network. The script runs the real guard hook and the real MCP server, the way Claude Code starts them.

## What was wrong

| You would notice | Cause | Repair |
| --- | --- | --- |
| None of the project settings apply | A trailing comma in `settings.json` | Valid JSON |
| The guard prints "Blocked" and the delete runs anyway | The hook ended with code 1. Only code 2 blocks | Exit 2, with the reason on stderr |
| In a subfolder, every command is refused | The hook path was relative, so Python could not find the file and ended with code 2 | Path starts at `$CLAUDE_PROJECT_DIR` |
| Claude is not allowed to run the tests | `deny` had `python3 *`. Deny wins over allow, even over a narrower allow | Deny only what must not run |
| `git push` was meant to be blocked and is not | `git:* push`: a colon in the middle is an ordinary character | `git push *` |
| The stock server never connects: "timed out" | It answers with `print()` and never flushes, so the replies sit in a buffer while Claude waits | `flush=True` on every reply |
| The server fails from a subfolder | Relative paths to the script and the data | Paths from the project and from the script |
| A supplier key sits in the repo | Written into `.mcp.json` | Read from the environment. A real key would also need replacing, because git keeps the old one |
| "What should we reorder?" gives a guess | The skill file was in the wrong place and had no description | `.claude/skills/restock/SKILL.md` with a "Use when" line |
| Claude picks a different test tool each day | `CLAUDE.md` said both | One answer per question, half the length |

The old server also missed parts that were exactly at their reorder level. That is fixed too (`<=`, not `<`).

## Limits

- The guard catches ordinary mistakes. It is not a security wall: a command written in an unusual way can get past it. Use a sandbox for that.
- `check.py` copies the parts of the permission rules this project uses, not all of them.
- The real program (Claude Code 2.1.357, December 2026) was run on both folders. It calls the "before" settings file invalid and cannot connect to its stock server; "after" gives no settings error and connects. The other checks follow the published rules and were not seen in a live chat.

Built by Mahir Patel, UIUC electrical engineering student, with AI help. The shop, the key and the stock are invented.
