---
name: cron-preflight
description: Audit a crontab entry and the script it runs for unattended Claude Code pitfalls (API key billing, overlapping runs, missing turn caps, PATH, permissions). Use before scheduling `claude -p` or when a scheduled run misbehaves.
---
# cron-preflight

Goal: find the problems that make a scheduled Claude Code run bill unexpectedly, overlap, hang, or silently do nothing.
Read-only. Do not edit the crontab or scripts; report findings and a suggested fix for each.

## Inputs
1. The crontab line(s): run `crontab -l` if the user did not paste them.
2. Every script those lines call (follow one level of `source`/`.` includes).

## Checks (report each as PASS / FAIL / N/A with file:line)
1. **API key leakage**: is `ANTHROPIC_API_KEY` (or `ANTHROPIC_AUTH_TOKEN`) set or inherited in the run environment
   (script, sourced files, `/etc/environment`, crontab `VAR=` lines)? If set, `claude` may bill the API instead of
   the subscription. Fix: `unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN` at the top of the script, unless API
   billing is intended.
2. **Overlap**: is the run wrapped in `flock -n` (or an equivalent lock)? Without it, a slow run plus the next tick = two agents.
3. **Turn / time cap**: is `--max-turns` passed, and is the whole command under `timeout`? Both, ideally.
4. **PATH**: cron's PATH is minimal. Does the script call `claude` by absolute path or set PATH explicitly?
5. **Working directory**: does the script `cd` to the project before running? Cron starts in `$HOME`.
6. **Permissions**: headless runs cannot answer prompts. Is a settings file / `--allowedTools` given so needed tools
   work, and is the scope narrow (no blanket `Bash(*)`, no `--dangerously-skip-permissions` unless sandboxed)?
7. **Output capture**: are stdout and stderr redirected to a log with a timestamp? Is the log rotated or capped?
8. **Limit handling**: if the output contains a usage-limit message, does the script stop retrying until reset,
   rather than firing again on the next tick?
9. **Schedule sanity**: translate the cron expression to plain English and state runs/day. Flag > 8/day for a
   subscription plan as likely to hit limits.
10. **Reboot**: is there an `@reboot` entry or systemd unit if the user expects it to survive restarts?

## Output
A table: `# | Check | Result | Where | Fix`. Then a one-line verdict: "safe to schedule" or "fix N items first".
Never print secret values you encounter; write `<set>` instead.
