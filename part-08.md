---
title: "All Prior Released Versions: The Version Story"
slug: postfix-part-08-all-prior-released-versions
topic: data-messaging
part: 8
status: draft
---

# Part 8 — All Prior Released Versions: The Version Story

![The version table](images/part8-versions.jpg)

*In the FRRouting disclosure of this corpus, the version story had no
fixed column. Here the story is the opposite: every affected branch has
a fixed release, the fix shipped across all three at once, and the
remediation table has exactly one row that matters. This part reads the
version matrix.*

## The affected table

The advisory's scope, rendered as a table:

| Branch | Affected | Fixed |
|---|---|---|
| Postfix 3.8 | before 3.8.16 | 3.8.16 |
| Postfix 3.9 | before 3.9.10 | 3.9.10 |
| Postfix 3.10 | before 3.10.9 | 3.10.9 |

There is no "vulnerable if". No optional feature gate. No
configuration-dependent exposure. The vulnerable parser is in the
default SMTP edge — reachable by the four lines every connection speaks
(Part 2), before any authentication, on the port every mail server must
leave open. Every 3.8/3.9/3.10 prior to the fixed line is affected; every
deployment on those branches is exposed; the exposure is the same for a
home server and a Fortune 500 relay farm.

## Why three branches at once

Postfix maintains three stable lines in parallel — 3.8 (the older
maintenance line), 3.9 (the earlier stable), 3.10 (the current stable).
The corpus notes the fix is "one line's worth":

> **Trivial patch.** One bounds check. It shipped across three branches
> simultaneously, which is the correct response for a one-line fix.

Simultaneous shipping across every maintained branch is not an accident
— it is the only correct response to a one-line fix. There is no
strategic reason to drip-feed a bounds check; the risk of the fix is
near zero, the risk of leaving any branch open is a parser crash
reachable unauthenticated. Three branches, one release event, done.

## The distro path

For most operators, Postfix arrives via the distribution, not from
postfix.org tarballs. The corpus's remediation table covers it:

| Path | Reality |
|---|---|
| Upgrade | 3.8.16 / 3.9.10 / 3.10.9. Trivial, released, no operational risk |
| Distro backport | Red Hat and Debian security teams carry MTA fixes promptly |

MTA fixes are considered urgent by every major distribution — mail is
the internet's identity channel, and an exposed MTA is unauthenticated
by protocol design. When the distro backport lands, the fix is the same
one comparison, and the package update is the normal maintenance path.
The practical version story for the operator: **check what your distro
shipped, and upgrade when the fixed package lands** — no compiling, no
custom builds, no patched-binary theatre.

## The contrast that matters

The corpus's FRRouting row is the mirror image: a CVE with **no** fixed
version in any stable branch and no distro package — which is why that
disclosure had to ship a patched build from source. CVE-2026-43964 is
the opposite case:

- Fixed releases exist on every maintained branch.
- The fix is one comparison.
- Distros carry it.

The existence of the fixed column changes the workload completely: this
is a patch-and-reboot task, not a build-and-verify project. The corpus
says it in one line — this is **the cheapest remediation in the entire
corpus**:

> If you are running an affected Postfix, there is no reason to be
> having this conversation.

**Next: Part 9 — from hello to crash: the chain, the containment, and
the blast radius.**