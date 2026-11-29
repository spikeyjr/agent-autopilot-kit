#!/usr/bin/env python3
"""Example hook (no AI): one summary of yesterday's scheduled runs, written once to logs/daily/YYYY-MM-DD.md.
Enable:  mkdir -p ops/hooks && cp examples/daily_summary.py ops/hooks/
It runs with every ops tick and does nothing once yesterday's file exists."""
import collections, datetime, os, re, subprocess, sys
D = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))  # expects to live in ops/hooks/
day = (datetime.date.today() - datetime.timedelta(days=1)).isoformat()
out = os.path.join(D, "logs", "daily", day + ".md")
if os.path.exists(out): sys.exit(0)

lines = []
for name in ("agent.log.1", "agent.log"):  # .1 = rotated by the ops tick
    try:
        with open(os.path.join(D, "logs", name), errors="replace") as f:
            lines += [l.rstrip("\n") for l in f if l.startswith(day + "T")]
    except FileNotFoundError: pass
events = [l.partition(" ")[2] for l in lines]
count = lambda word: sum(e.startswith(word) for e in events)
turns = sum(int(n) for e in events if e.startswith("DONE") for n in re.findall(r"\bturns=(\d+)", e))
# group skips that differ only in times or counters
skips = collections.Counter(re.sub(r"\d[\d:T+./-]*", "N", e[5:]) for e in events if e.startswith("SKIP "))
money = subprocess.run(["python3", os.path.join(D, "ops", "ledger.py"), "summary"], capture_output=True, text=True)

report = [f"# Scheduled runs on {day}", "",
          f"- sessions started: {count('START ')}",
          f"- finished OK: {count('DONE ')} (turns used: {turns})",
          f"- usage-limit pauses: {count('LIMIT ')}",
          f"- errors: {count('ERROR ')}",
          f"- skipped: {sum(skips.values())}"]
report += [f"  - {n}x {reason}" for reason, n in skips.most_common()]
report.append(f"- ledger totals at report time: {money.stdout.strip() if money.returncode == 0 else 'unreadable'}")
if not lines: report += ["", "No launcher log lines for that day. If runs were scheduled, run ops/status.sh."]
problems = [l for l in lines if l.partition(" ")[2].startswith(("LIMIT ", "ERROR "))]
if problems: report += ["", "Last limit or error line:", "", "    " + problems[-1]]

os.makedirs(os.path.dirname(out), exist_ok=True)
with open(out + ".tmp", "w") as f: f.write("\n".join(report) + "\n")
os.replace(out + ".tmp", out)
print(f"wrote logs/daily/{day}.md")
