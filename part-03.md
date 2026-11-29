---
title: "A Toolbox, Not a Tool: The Postfix Process Model"
slug: postfix-part-03-a-toolbox-not-a-tool
topic: data-messaging
part: 3
status: draft
---

# Part 3 — A Toolbox, Not a Tool: The Postfix Process Model

![The toolbox](images/part3-master.jpg)

*Postfix is not one daemon. It is a fleet of small daemons, each with
one job, supervised by a master process — and that design decision from
the late 1990s is the reason a crash bug in 2026 is moderate instead of
critical. This part maps the fleet, because the CVE's blast radius
depends entirely on which ship it sinks.*

## The fleet

Postfix's architecture is the opposite of a monolith. The corpus calls
it "the architecture is the mitigation," and the process layout is why:

- **master(8)** — the supervisor. Starts, watches, and respawns
  everything else.
- **smtpd(8)** — accepts connections on 25/tcp. **One child process per
  SMTP connection.**
- **cleanup(8)** — canonicalises a message (headers, addresses, DSN
  fields) and injects it into the queue.
- **qmgr(8)** — the queue manager: decides what is delivered when, and
  retries what failed.
- **trivial-rewrite(8)** — address rewriting and routing lookups.
- **pickup(8)** — collects locally injected mail into the queue.
- **local(8)** — final delivery into mailboxes.
- **postscreen(8)** — a pre-auth barrier for smtpd, doing early SMTP
  filtering before the real conversation.

Every subsystem is a separate process with its own privileges — the
design goal was that no single bug should take down the mail system, and
no compromised component should hand over the keys.

## The fork-per-connection model

The key fact for this CVE: **Postfix forks a child process per
connection**, and a small pool of children for its internal services. An
SMTP session is handled entirely inside a short-lived child: it parses
the four lines from Part 2, receives the message, and dies when the
session ends.

That means a crash in the per-connection path kills **one child**, not
the daemon. The master process notices the child died and spawns a
replacement — the corpus's step 4 of the exploitation chain:

> Postfix's master process notices the child died and spawns a
> replacement.

The consequence is not "mail stops". It is — per malformed connection —
one wasted fork and one log line.

## Why the architecture is the mitigation

The corpus states the design lesson directly:

> A monolithic MTA with the same bug would be a remote outage. This is
> worth noting as a design lesson: **process isolation bought the
> project a severity level.**

Read that twice. The same over-read bug, in a single-process mail
server, would let an attacker kill the whole service remotely — a
genuine DoS with an outage for every mailbox behind it. In Postfix, the
same trigger kills a disposable child. The severity difference between
"moderate" and "critical" was not decided by the bug — it was decided in
1998, by the architecture.

## The one material unknown

The advisory says "process crash" — and does **not** say which process.
The corpus flags this as the single material unknown in the whole
disclosure:

- If the affected code path is in a **per-connection child** (smtpd),
  impact is per-connection annoyance: churn, logs, forged children.
- If it is in a **shared service** — `cleanup`, `qmgr`,
  `trivial-rewrite`, or `postscreen` — a crash takes out a service
  that **all connections depend on**. Postfix restarts it, but repeated
  crashes degrade the whole queue: throughput drops, retries pile up,
  spool pressure grows.

That distinction — annoyance versus outage — is why this CVE's real
blast radius cannot be stated as a single number, and why the sensible
response is to patch regardless of which side of the line it lands on.

## The toolbox lesson

The fleet is the story: one parser bug in a fleet architecture is a
containment test, not an availability verdict. The same class of bug in
the wrong component is still a queue-degradation incident — which Part 5
will frame properly once we are inside the engine room.

**Next: Part 4 — the free mail server that runs the internet's mail:
the history that produced the fleet.**