---
title: "From Hello to Crash: The Chain and the Containment"
slug: postfix-part-09-from-hello-to-crash
topic: data-messaging
part: 9
status: draft
---

# Part 9 — From Hello to Crash: The Chain and the Containment

![The chain](images/part9-chain.jpg)

*Five steps, no credentials, no TLS, no feature: connect, speak a code,
crash a process, repeat. This part walks the exploitation chain from the
corpus, then does the honest blast-radius math — because the difference
between "annoyance" and "outage" is one sentence in the advisory that
was never written.*

## The chain, from the corpus

1. Attacker connects to the SMTP port (25/tcp). **No credentials, no
   TLS required.**
2. Sends a command or reply containing an enhanced status code with no
   trailing text — for example a DSN parameter on `MAIL FROM`/`RCPT TO`,
   or a malformed multi-line reply.
3. The parsing process over-reads and crashes.
4. Postfix's master process notices the child died and spawns a
   replacement.
5. Attacker repeats.

Step 2 is the interesting one for defenders: the trigger is not an
exotic protocol mutation. It is a **DSN parameter** — protocol machinery
that exists to make delivery-status reporting more precise — carrying a
bare code. And it can ride ordinary commands that every mail server
parses on every connection. The malformed shape is *syntactically
narrow*: a specific small pattern an IPS with SMTP protocol awareness
can match. That narrowness is why the corpus rates the network-level
detection **C=2** — and calls that rating "generous rather than
optimistic", because the shape is genuinely identifiable.

## The containment math

Step 4 is the whole story of this CVE's severity. Because Postfix forks
a process per connection, a crash kills one child, not the daemon:

> The consequence is not "mail stops" — it is "each malformed
> connection costs one fork plus a log line".

Per-connection, the blast radius is negligible. Under sustained attack it
becomes a **resource exhaustion** problem rather than an outage:

- **Process churn** — a spike in forked children with no corresponding
  mail volume; the master spends its time respawning.
- **Log volume** — every crash is a log event; flooding the log is
  itself a nuisance vector (and log rotation pressure is a classic
  availability lever).
- **Spool pressure** — if the crash lands where delivery happens,
  deferred queues grow and retry schedules stretch.

## Where the radius widens

The corpus's framing of the shared-service question, one more time:

> Where the blast radius widens: if the affected code path is in a
> **shared service** rather than a per-connection child — `cleanup`,
> `qmgr`, `trivial-rewrite`, or `postscreen` — a crash takes out a
> service that all connections depend on. Postfix will restart it, but
> repeated crashes degrade the whole queue.

If the vulnerable parser is inside qmgr (which schedules every
delivery) or cleanup (which canonicalises every message), an attacker
who simply holds the trigger down turns a mail server into a
retry-and-backlog machine: throughput collapses, the active queue
stalls, and every mailbox behind it experiences delay — with the long
tail from Part 5, because queued mail retries for days. The advisory
does not name the component, so the honest stance is: **assume the
shared service until the fix is in.**

## Detection

The corpus's detection stack for this CVE:

- **Crash logs.** Postfix logs child deaths; repeated `SIGSEGV` from
  the same service in a short window is the signature. This is the
  single most reliable indicator — the crash is the detection.
- **Process churn.** A spike in forked children with no corresponding
  mail volume — the master's respawn loop is visible in process
  accounting.
- **Log volume anomaly.** Over-read crashes produce a distinctive log
  pattern; rate-limit and alert on it.
- **Network level.** An IPS with SMTP protocol awareness can match
  malformed enhanced status codes — the shape is narrow enough to be
  signatured.

The quiet part: from the mail flow's perspective, the trigger is
"just another connection" — Part 2's phrase. Nothing about the attack
announces itself until the crash logs show the pattern.

**Next: Part 10 — the way out: upgrade, and everything else is
theatre.**