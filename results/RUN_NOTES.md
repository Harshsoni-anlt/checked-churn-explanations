# Run of 13 Dec 2026 (run_all.sh 22:30, started 18:27:12 on AC, lid open)

The run waited for another job's timing measurement to end (18:26:48), so that no timing run shared the CPU. It
started on AC with a 22:30 deadline. The window in §11 (17:30 latest start, 21:30 deadline) had been moved after a
pause for battery power.

Other CPU work while calls were being made. All of it was allowed, because no part of this run is a timing measurement.
Outputs do not depend on CPU load: each call has a fixed seed and fixed options. Only `wall_s` is affected, so
leave out calls in these windows when quoting per-call times.

- 18:50–18:54: another job's smoke test (`nice -n 19`, one model process, up to about 2 GB).
- About 18:55–19:11: another job's control rerun (one run of about 10 minutes, three of about a minute).
- 19:54:54–20:03:04: another project's fresh-clone check (single process, no Ollama).
