# agent-autopilot-kit

*Unofficial. Not affiliated with or endorsed by Anthropic.*


Run Claude Code on a schedule (cron) with guards against **stray API keys, overlapping runs, and retrying into usage limits**.

A small kit (bash + Python stdlib + SQLite, no pip packages) that turns `claude -p` into a
resumable background worker on Linux. Needs `python3`, `flock`, `timeout`, cron and the `claude` CLI.

Background and rationale: [How to run Claude Code on cron without surprise bills or burned limits](docs/run-claude-code-on-cron.md).
Job not firing? [Claude Code cron troubleshooting](docs/cron-troubleshooting.md).

## Free skill: cron-preflight

Already have your own cron job? This Claude Code skill audits it without editing anything: stray API keys, missing
locks, turn and time caps, PATH, working directory, permissions, logging, usage-limit handling, schedule frequency
and reboot behavior. It reports each check as PASS / FAIL / N/A with a suggested fix. Inside Claude Code:

```text
/plugin marketplace add spikeyjr/agent-autopilot-kit
/plugin install cron-preflight@headless-ops
```

Or copy [the SKILL.md](plugins/cron-preflight/skills/cron-preflight/SKILL.md) to
`~/.claude/skills/cron-preflight/SKILL.md`. Then ask Claude to "run cron-preflight on my crontab". Running it is a
normal Claude session, so it counts against your usage like any other. It is a model-driven checklist, not a guarantee.

## Free skill: hook-timeout-guard

Runs several hooks from one script? One hung child can raise an uncaught `TimeoutExpired` and silently skip every hook
after it. This skill finds those call sites, patches each one minimally, and verifies the fix with a slow test hook.
It edits code, so review the diff. Install with `/plugin install hook-timeout-guard@headless-ops` (same marketplace as
above) or copy [its SKILL.md](plugins/hook-timeout-guard/skills/hook-timeout-guard/SKILL.md).

## Safeguards

| Safeguard | How |
|---|---|
| Stray API keys ignored | Launcher unsets `ANTHROPIC_API_KEY` / `ANTHROPIC_AUTH_TOKEN` so runs use your plan login (check `apiKeyHelper` and cloud-provider settings yourself) |
| No overlapping runs | `flock` locks for AI sessions and for the no-AI ops tick — a second run exits immediately |
| Respects usage limits | Detects usage/rate-limit messages on failed runs → pauses 5h → **never retries** |
| Error backoff | Failed run → 1h pause, full output saved to `logs/last_session.json` |
| Daily budget | `MAX_AI_RUNS_PER_DAY` hard cap |
| Bounded sessions | `--max-turns` + 45-minute `timeout` |
| Stop conditions | End date, optional ledger target, or `touch state/STOP` |
| Survives reboots | cron `@reboot` + all state on disk; no daemon to babysit |
| Works without AI | `ops_tick.py` runs every 15 min with zero inference and runs your `ops/hooks/*.py`; a hung hook is killed after `HOOK_TIMEOUT` (300s) and the rest still run |
| Scoped permissions | `ops/agent_settings.json` denies sudo, git push, crontab edits, credential reads |
| Audit trail | SQLite ledger of actions (and money, if you track it) + plain-text logs |

`ops/selftest.sh` tests the launcher, stop checks, hook timeout, tick overlap and status report against a **stub** `claude` (zero usage). It does
not test reboot behavior or the permission rules. Those rules are guardrails, **not a sandbox**: shell
access is allowed, so run the agent as an unprivileged user with nothing sensitive in reach.

## Install (2 minutes)

```bash
git clone https://github.com/spikeyjr/agent-autopilot-kit ~/autopilot && cd ~/autopilot
$EDITOR ops/config.env        # dates, run cap, model
$EDITOR AGENTS.md TASKS.md    # required: tell the agent what to do (minimal example below)
./install.sh                  # runs selftest, then installs cron entries (idempotent)
```

Default schedule: 03:17, 11:17, 19:17. Override: `SLOTS='0 */8 * * *' ./install.sh`.

## Billing facts (check the sources yourself, they change)

- Signed in with a Pro/Max plan, `claude -p` **draws from your subscription limits**, the same pool as
  interactive use — [support.claude.com/en/articles/15036540](https://support.claude.com/en/articles/15036540-use-the-claude-plan-usage-limits).
- Monthly API credits exist for Max/Ultra/Team only, and apply only with a linked Console API key —
  [support.claude.com/en/articles/17154008](https://support.claude.com/en/articles/17154008-monthly-api-credits-for-max-ultra-and-team-plans).
- If an API key is present in the environment, Claude Code may use it, and that's metered billing. This kit strips it.
- Keep "extra usage" off in your Claude account settings if you never want charges.

On Pro, every scheduled run competes with your own interactive usage. Start with a low
`MAX_AI_RUNS_PER_DAY` and short sessions, and raise it only if you still have headroom.

## Minimal AGENTS.md / TASKS.md

The agent does exactly what these two files say. Smallest useful version:

```markdown
<!-- AGENTS.md -->
Each session: read TASKS.md, do the top unchecked task, check it off, append 2 lines to PROGRESS.md, stop.
Never: spend money, post/email anyone, push to git, edit crontab, use sudo, or retry after a usage limit.
```

```markdown
<!-- TASKS.md -->
- [ ] Summarize yesterday's logs/app.log into reports/$(date +%F).md
```

## Files

```
ops/agent_tick.sh      AI session launcher (cron)
ops/guard.sh           stop/deadline/target checks
ops/ops_tick.py        no-AI tick + hooks runner + status.json
ops/ledger.py          SQLite actions/revenue/expense ledger
ops/selftest.sh        safeguard tests with stub claude
ops/status.sh          one-screen "why isn't it running?" summary
ops/agent_settings.json permissions for scheduled sessions
examples/daily_summary.py optional no-AI hook: yesterday's runs in logs/daily/
```

## Example hook: daily summary (no AI)

```bash
mkdir -p ops/hooks && cp examples/daily_summary.py ops/hooks/
```

At the first ops tick of each day it writes `logs/daily/<yesterday>.md`: sessions started, finished (with turns
used), usage-limit pauses, errors, skips grouped by reason, and the ledger totals. It reads only local files.

## Operating

- Status: `ops/status.sh` (read-only: stop file, pause, runs today, running session, cron entry, recent log)
- Logs: `tail logs/agent.log`
- Not running? [Cron troubleshooting by log message](docs/cron-troubleshooting.md)
- Pause now: `echo $(( $(date +%s) + 86400 )) > state/pause_until`
- Stop: `touch state/STOP` · Uninstall: remove the `claude-autopilot` block from `crontab -e`

## Setup guide + templates (optional, paid)

Everything above works on its own. If you want a head start, the
[Agent Autopilot Kit](https://spikeyjr.gumroad.com/l/agent-autopilot-kit?layout=profile) ($19) adds a setup
and operations guide (billing sources, schedule sizing per plan, troubleshooting) plus ready-to-edit
AGENTS.md / TASKS.md templates. Buying it is how this project is funded.

Also: a $9 pack of [headless ops skills](https://spikeyjr.gumroad.com/l/claude-code-headless-skills) (cron-preflight
plus five more). The free skill above is also available as a
[Gumroad download](https://spikeyjr.gumroad.com/l/claude-code-cron-preflight).

## License

MIT
