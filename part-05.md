---
title: "The Engine Room: The Queue and the Bounce"
slug: postfix-part-05-the-engine-room
topic: data-messaging
part: 5
status: draft
---

# Part 5 — The Engine Room: The Queue and the Bounce

![The engine room](images/part5-qmgr.jpg)

*Before the flaw: the machinery it lives in. Everything that enters a
Postfix system passes through the queue manager — accepted mail,
deferred mail, bounces, delivery-status notifications. And it is in
exactly those messages that enhanced status codes appear. This part maps
the engine room and marks where the parser's location would change
everything.*

## The queue manager

The heart of Postfix is not the SMTP listener — it is the **queue
manager (qmgr)**. Its job is deciding what happens to every message the
system holds:

- **incoming** — messages being processed and injected.
- **active** — a bounded slice of incoming/deferred actually being
  worked right now.
- **deferred** — messages whose delivery failed and are waiting for a
  retry.

The qmgr schedules deliveries, applies backoff, and hands messages to
the right transport. It is a **shared service**: every connection's
accepted mail flows through it. If qmgr crashes, everything that depends
on the queue — which is everything — stalls until master respawns it.

The queue is a filesystem layout, not a memory structure. That is the
state-persistence design from Part 4: a crashed qmgr does not lose mail;
it pauses the flow. The mail is safe, the *throughput* is not.

## Where enhanced status codes live

Enhanced status codes — the syntax at the centre of this CVE — appear in
three places in the engine room's world:

1. **SMTP replies** — the server answering `5.1.1 User unknown` to an
   RCPT TO.
2. **DSN parameters** — `MAIL FROM:<a@b> RET=FULL ENVID=xxx`, and the
   equivalent recipient parameters, where the client asks the server to
   return delivery-status notifications with particular content.
3. **Delivery-status notifications (DSNs) and bounces** — the messages
   the engine room itself generates: `message/delivery-status` bodies
   carry per-recipient status lines, and the bounce daemon
   (**bounce(8)**) writes the human-readable failure report.

In every one of those places, the code being parsed is the same shape: a
dotted three-part number, optionally followed by text. And in every one
of those places, the text is **optional** by the standard that defines
the format.

## The parser's location: the one unknown that matters

The advisory says "process crash" and stops there. The corpus isolates
the material consequence of that silence:

- If the over-read is in a **per-connection smtpd child**, each trigger
  costs one disposable child — churn, logs, annoyance.
- If it is in a **shared service** — `cleanup` (which canonicalises the
  DSN-relevant headers), `qmgr` (which schedules delivery of everything),
  `trivial-rewrite` (which rewrites every address), or `postscreen`
  (which pre-filters every connection) — a crash degrades the **whole
  queue**: throughput drops, the active slice stalls, deferred retries
  pile up, and every mailbox behind the server feels the delay.

The corpus's framing: that distinction is the difference between an
annoyance and an outage — and since the advisory does not name the
component, the correct operational stance is to assume the shared
service until proven otherwise, and patch.

## The long tail

Why does queue degradation matter so much? Because mail retries on a
schedule measured in hours and days. A server that loses delivery
capacity does not fail fast; it **backs up**. Spool pressure grows,
retry intervals stretch, and messages that would have been delivered in
seconds are delivered in days — or dropped after the retry horizon.
The corpus's downstream note: mail delay or loss if the queue backs up,
and recovery with a long tail because queued mail retries for days.

For an availability-minded operator that is the real blast radius of
this CVE — not the crash, but the compounding backlog the crash can
create when it lands in the wrong process.

**Next: Part 6 — the small failures first: RFC 3463 and the optional
text that hides the flaw.**