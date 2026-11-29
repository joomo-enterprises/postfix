---
title: "The Free Mail Server That Runs the Internet's Mail"
slug: postfix-part-04-the-free-mail-server
topic: data-messaging
part: 4
status: draft
---

# Part 4 — The Free Mail Server That Runs the Internet's Mail

![The free mail server](images/part4-history.jpg)

*Postfix was written by one man, Wietse Venema, at IBM's Watson Research
center, in 1998 — as a deliberate answer to Sendmail's problems. Its
design goal was not "secure." It was "designed for containment": a mail
server that assumes it will be attacked, and makes sure a successful
attack stays small. Twenty-eight years later, that decision is the
reason a 2026 crash bug is moderate.*

## One man, one response

Postfix's origin story is part of its security posture. Wietse Venema —
already known for TCP Wrappers, the host-access control tool that still
ships in every Linux distribution — wrote Postfix at IBM Watson Research
Center, releasing it in 1998. His starting point was a critique of
Sendmail, then the dominant MTA: a single large process, running as
root, parsing everything.

The design response was architectural: **split every job into its own
process, grant each the least privilege it needs, and never run as root
after startup.** No single component should be able to take down the
whole system, and no single compromise should yield the keys.

## The containment philosophy

The corpus's framing of the philosophy is precise: the design assumed
the MTA would be attacked — because every MTA is attacked, constantly —
and built the crash and compromise containment into the process model
itself:

- **Every subsystem a separate process** — a bug is a local event.
- **Least privilege per component** — a compromised component is not a
  compromised server.
- **No setuid-root after boot** — the mail system runs as its own user,
  not as the machine's owner.
- **The queue as a filesystem** — state survives crashes; the mail is
  never lost because a process died.

That last property matters for this CVE in a way most readers would not
expect: **the queue is on disk, not in the crashing process's memory.**
When an smtpd child crashes mid-conversation, the message it was holding
was never accepted; the messages already in the queue are untouched.
Crash containment plus state persistence is the combination that turns
"remote crash" into "annoyance."

## The share it earned

Postfix did not win 55% of the mail market by accident of licensing
(though free and open-source helped). It won because the design
delivered on both axes that operators care about: **performance by
design** (the queue manager and the process pool handle load that
Sendmail-era designs choked on) and **a security story that survived
contact with the internet** (decades of scans and bug reports, with the
architecture absorbing most of the damage).

The corpus's numbers again: 2.09 million mail domains, 55% MTA share —
and with Exim, over 92% of all mail servers. The internet's mail
transport runs, to a first approximation, on two families of software,
both designed in the 1990s, both built around minimising the damage a
malformed input can do.

## The pattern lesson

The lesson this series wants you to carry forward: **architecture
outlives the CVE it was built to prevent.** Postfix's 1998 process model
was not designed against CVE-2026-43964 — enhanced status codes barely
existed in 1998. It was designed against the *class* of failure: input
from strangers, parsed by trusted code, crashing something the mail
system depends on. When the 2026 parser bug arrived, the 1998 decision
was waiting for it.

That is why the exploitation chain in Part 9 ends in "the master spawns
a replacement" — a feature, not an accident, and the difference between
a severity level.

**Next: Part 5 — the engine room: the queue, the bounce, and where the
parser sits.**