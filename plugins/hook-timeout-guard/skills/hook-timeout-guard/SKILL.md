---
name: hook-timeout-guard
description: Audit a script that runs child commands or hooks in a loop (cron jobs, ops ticks, CI helpers) for uncaught subprocess timeouts and hangs, and patch them so one slow child cannot stop the rest. Use when a scheduled script runs several hooks, or after a job silently stopped mid-run.
---
# hook-timeout-guard

`subprocess.run(..., timeout=N)` kills the child on timeout and then RAISES `TimeoutExpired`. Uncaught, it ends the parent:
later hooks never run and status files go stale.

## Method
1. Find loops that launch children: `grep -rnE "subprocess\.(run|call|check_output)|Popen|os\.system" <paths>` and shell loops (`for f in hooks/*`).
2. For each call, check: (a) has a timeout? (b) is `TimeoutExpired` (and `OSError`) caught per child, inside the loop? (c) is the failure logged with the child's name? (d) does the status/heartbeat file get written even if a child failed (try/finally)?
3. Shell loops: require `timeout 300 cmd || echo "FAIL $f rc=$?" >> log` so one failure does not abort under `set -e`.
4. Patch minimally; wrap only the call:

       try:
           r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
           rc = r.returncode
       except subprocess.TimeoutExpired:
           rc = 124; log(hook, "timeout")
       except OSError as e:
           rc = 127; log(hook, f"cannot run: {e}")

5. Verify: make a test hook that sleeps longer than the timeout (use a short timeout) and confirm later hooks still run and the status file updates.

## Output
List each call site as `file:line -- problem -- fix applied`, then the verification result. Do not change unrelated code.
