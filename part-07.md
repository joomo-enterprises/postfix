---
title: "The First and Most Fundamental Flaw: CVE-2026-43964"
slug: postfix-part-07-the-first-and-most-fundamental-flaw
topic: data-messaging
part: 7
status: draft
---

# Part 7 — The First and Most Fundamental Flaw: CVE-2026-43964

![The over-read](images/part7-overread.jpg)

*Everything so far was the room. This is the hole in the wall: a
buffer over-read and process crash in Postfix, triggered by an enhanced
status code that lacks text after the third number — reachable by any
host on the internet, with no credentials and no TLS.*

## The corpus file, quoted

From the corpus's deep-dive file `07-postfix-cve-2026-43964.md`:

> Postfix before 3.8.16, 3.9 before 3.9.10, and 3.10 before 3.10.9
> sometimes allows a buffer over-read and process crash via an enhanced
> status code that lacks text after the third number.

And the characterisation that frames everything else:

> A remote attacker can trigger it, producing a denial of service.

Note what the advisory does *not* say — the corpus is explicit: no
memory corruption beyond the over-read, no code execution, no data
disclosure. **This is a crash bug.** Its significance is availability,
and its significance is bounded by Postfix's process architecture, which
is unusually good at containing crashes.

## The mechanism, step by step

The over-read walk from Part 6, in the advisory's terms:

1. The parser consumes the first number, the dot, the second, the dot,
   the third.
2. It expects text and looks for the separator position.
3. **With no text present**, the code does not find a terminator and
   continues scanning past the end of the buffer.
4. The over-read walks into adjacent memory until it hits a NUL or an
   unmapped page.
5. On the unmapped page: `SIGSEGV` — the process dies.
6. On a nearby NUL: it returns a garbage string — which may itself cause
   a downstream failure.

The missing check is one comparison against the end-of-string pointer.

## Why it is a crash and not an exploit

The corpus's reasoning is worth quoting whole, because it is the
difference between a tickbox DoS and an emergency:

> Why it is a crash rather than an exploit: an over-**read** does not
> give the attacker a write primitive. Exploitation would require the
> read to leak into a response — which, in the affected path, it
> apparently does not. That is why this stays a DoS.

An over-read reads memory; it does not modify it. The classic upgrade
path — leak the read into a reply, harvest secrets, turn the over-read
into information disclosure — is not available on this path, per what
the advisory and the analysis show. Absent a write primitive and absent
a leak, the bug is what it looks like: a remote crash.

The corpus also records the one honest **unknown**: whether the over-read
can ever disclose adjacent memory in a reply — which would upgrade this
from DoS to information disclosure. Unknown, not ruled out; the advisory
simply does not say.

## The containment, in the same breath

The crash does not stop mail. The corpus's step 4 of the exploitation
chain is the load-bearing fact of this CVE:

> Postfix's master process notices the child died and spawns a
> replacement.

A per-connection crash is a fork-and-a-log-line event; a shared-service
crash is a queue-throttling event. Either way, the mail system restarts
itself and the queue is on disk, not in the crashed process's memory.
The design did its job — which is precisely why this is **impact 5.55,
rank 19 of 26**, not a front-page emergency.

## What the corpus knows and does not know

- **Documented:** trigger condition (enhanced status code lacking text
  after the third number), effect (buffer over-read, process crash),
  affected version ranges, fixed versions, remote reachability.
- **Not documented:** which Postfix service contains the defect —
  per-connection child vs shared service. The one material unknown,
  because it decides whether impact is "annoyance" or "queue
  degradation".
- **Inferred:** the parser boundary-condition mechanism and the
  process-model containment.
- **Unknown:** whether the over-read can ever disclose adjacent memory.

The honest technical statement of the flaw: a parser walked past the end
of its input buffer because the optional component — the text after the
third number — was assumed to be present, and the missing bounds check
turned a malformed-but-valid message into a crash.

**Next: Part 8 — all prior released versions: the version story, and
the three lines that end it.**