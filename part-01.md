---
title: "The Door That Accepts Anyone: What Postfix Actually Is"
slug: postfix-part-01-the-door-that-accepts-anyone
topic: data-messaging
part: 1
status: draft
---

# Part 1 — The Door That Accepts Anyone: What Postfix Actually Is

![The door that accepts anyone](images/part1-port25.jpg)

*Every mail server on the planet accepts connections from anyone, before
any credential is presented. That is the design of SMTP. And the mail
server most of the internet runs — 55% of all mail domains — is Postfix.
This series walks towards a flaw in that door: a remote crash in the
parser that reads the very first lines every connection speaks.*

## The one position

Postfix is a mail transfer agent — the software that accepts mail from
the internet, queues it, and delivers it onward. But the honest
description is structural, not bureaucratic: **the network's most exposed
unauthenticated service.**

Every mail server in the world accepts connections from anyone, before
any credential is presented. That is the design of SMTP — the protocol
was built in 1982 on the assumption that the receiver must at least say
hello before deciding whether to talk. So the SMTP port, 25/tcp, is open
to the whole internet on nearly every domain that has mail at all. A web
server can refuse unknown hosts; an SSH server requires keys; a mail
server must *listen first, ask questions later*.

The numbers from the corpus:

- **2.09 million mail domains** run Postfix.
- **55% MTA share** — more than every other mail server combined.
- Combined with Exim, **over 92% of all mail servers**.

That makes Postfix the quiet giant of the internet's infrastructure: the
service that almost every email on earth passes through, on its way in or
out, and the service that must talk to strangers as its default state.

## The door that must stay open

Postfix does three jobs, all from behind that open door:

- It **accepts inbound mail** at the edge — the MX record points here.
- It **relays mail outward** — every message the domain sends starts
  here.
- It **delivers locally** — the mailbox is behind it.

None of those jobs can be done by refusing the conversation. The
protocol requires the server to accept a connection, read an EHLO, read a
MAIL FROM, read RCPT TOs, and then decide. The decision comes *after*
the conversation starts. The parser that reads those lines is therefore
reachable by every host on the internet — and the flaw this series walks
towards lives inside that parser.

## The plain analogy

Think of a bank branch that must greet every visitor at the door before
checking any identification. The greeting is not optional: the bank's
regulator requires it. So a stranger can walk up and say anything —
"good morning", "I'm here for the vault", a string of nonsense — and the
doorman must process the words before deciding whether to let them in.
The doorman cannot simply not listen.

Now imagine one particular phrase makes the doorman's head spin, hard
enough that he collapses — and the bank simply assigns another doorman
from the pool, because the branch always keeps several on hand. Nobody
loses the vault. But if the collapse can be triggered by anyone, in
unlimited repetition, the front desk stops doing its real job: mail
stops flowing.

That is CVE-2026-43964 in its natural habitat: a crash in the Postfix
parser, reachable by any host on the internet, with no credentials, no
TLS, no feature required.

## The disclosure, in one breath

Postfix disclosed **CVE-2026-43964**: a **buffer over-read** and
**process crash** caused by an **enhanced status code that lacks text
after the third number**. A remote attacker can trigger it, producing a
**denial of service**. Fixed in **3.8.16, 3.9.10, and 3.10.9** — one
line's worth of fix, shipped across three branches at once.

Note what the advisory does *not* say: no memory corruption beyond the
over-read, no code execution, no data disclosure. This is a crash bug.
Its significance is availability — and its significance is bounded by
Postfix's architecture, which is unusually good at containing crashes.
The severity is **impact 5.55, rank 19 of 26** in the corpus — moderate,
not critical — and the reason it is moderate is the design, not the luck.

## The looming problem

The rest of this series moves from the outside in: how mail actually
moves and which paths every connection takes, the process model that
keeps one crash from becoming an outage, the history that produced that
model, the engine room where the queue lives, the small syntax —
RFC 3463's optional text — that hides the flaw, the CVE itself, the
version story, the chain an attacker walks in five steps, and the way
out, which for once is genuinely simple.

The bottom line, up front: this is the rare CVE where **the vendor fix
is the answer, and everything else is theatre** — and the corpus says so
explicitly.

**Next: Part 2 — the quiet backbone: how mail actually moves, and where
Postfix sits in every path.**