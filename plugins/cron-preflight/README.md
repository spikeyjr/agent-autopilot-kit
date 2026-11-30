# cron-preflight

*Unofficial. Not affiliated with or endorsed by Anthropic.*

A Claude Code skill that audits a scheduled `claude -p` job before it surprises you. It reads your crontab line and the
scripts it calls, then reports stray API keys, missing locks and turn caps, PATH and working-directory mistakes, broad
permissions, missing logs, usage-limit handling, schedule frequency and reboot behavior.

Install inside Claude Code (2.1.275 or later):

```text
/plugin install cron-preflight --marketplace spikeyjr/agent-autopilot-kit
```

Use: ask Claude to "run cron-preflight on my crontab". Output is a PASS / FAIL / N/A table with a suggested fix per item.
The skill instructs Claude to change nothing and to mask secret values; it is a model-driven checklist, not a guarantee
or a sandbox. Running it counts against your usage.

MIT license. More background: [repository README](https://github.com/spikeyjr/agent-autopilot-kit).
