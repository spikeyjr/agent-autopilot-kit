# hook-timeout-guard

*Unofficial. Not affiliated with or endorsed by Anthropic.*

A Claude Code skill for scripts that run several child commands or hooks in a loop (cron jobs, ops ticks, CI helpers).
In Python, `subprocess.run(..., timeout=N)` raises `TimeoutExpired` after killing the child; if nothing catches it, the
whole loop stops, later hooks never run and status files go stale. The skill finds those call sites (and shell loops that
abort under `set -e`), applies a minimal per-call fix, and checks it with a deliberately slow test hook.

Install inside Claude Code:

```text
/plugin marketplace add spikeyjr/agent-autopilot-kit
/plugin install hook-timeout-guard@headless-ops
```

Use: ask Claude to "run hook-timeout-guard on ops/". Unlike cron-preflight, this skill edits code, so review the diff
before you commit it. Running it counts against your usage. It is a model-driven checklist, not a guarantee.

MIT license. More background: [repository README](https://github.com/spikeyjr/agent-autopilot-kit).
