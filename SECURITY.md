# Security policy

README Trial is a local trusted-command runner, not a sandbox. Its commands inherit
host permissions, credentials, environment variables and network access. Do not run
untrusted contracts or projects. A temporary copy does not isolate the operating
system. Timeout termination is best-effort; detached processes are not guaranteed
to stop. Disk exhaustion, forced termination or malicious child code can interrupt
report writing. Evidence may contain private files and secrets.

Report a vulnerability privately through the repository's Security advisories
"Report a vulnerability" option if enabled. If it is unavailable, open an issue
requesting a private contact without posting exploit details or sensitive data.
There is no published response-time guarantee. Before a stable release, fixes target
the current main branch; no maintained release series is promised.
