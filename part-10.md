---
title: "The Way Out: Upgrade, and Everything Else Is Theatre"
slug: postfix-part-10-the-way-out
topic: data-messaging
part: 10
status: draft
---

# Part 10 — The Way Out: Upgrade, and Everything Else Is Theatre

![The way out](images/part10-wayout.jpg)

*The corpus ends its Postfix deep-dive with the clearest sentence in the
whole set: this file exists because the product is reachable and the
mitigation is purchasable — not because the bug is hard. It is "the
clearest example in the corpus of 'the vendor fix is the answer, and
everything else is theatre.'" This part walks the remediation table, the
gateway's blind spots, and the residual risk.*

## The one real rung

| Path | Reality |
|---|---|
| Upgrade | 3.8.16 / 3.9.10 / 3.10.9. **Trivial, released, no operational risk** |
| Distro backport | Red Hat and Debian security teams carry MTA fixes promptly |
| Email gateway | Effective against inbound only; not a substitute |
| Disable DSN features | `smtpd_discard_ehlo_keywords`, restricting DSN parameters, reduces exposure if you cannot upgrade immediately |

A one-line bounds check, released on every maintained branch, carried by
every major distro. There is no operational risk story here: no new
defaults, no compatibility cliff, no configuration migration. The upgrade
path is a patch-and-restart task. The corpus is blunt:

> If you are running an affected Postfix, there is no reason to be
> having this conversation.

## The gateway, and its blind spot

The purchased control — an email security gateway (Mimecast,
Proofpoint, Barracuda) in front of the MTA — is the C-mitigation that
put this bug in the C2 set. What it genuinely does:

- Terminates the SMTP conversation at the gateway.
- Validates protocol syntax and rejects malformed commands before they
  reach Postfix.

For a syntactically narrow bug like this one, that is honestly effective:
the malformed status code never arrives.

What it cannot do — the corpus is explicit on all three:

- **It only covers inbound mail from the internet.** Outbound, internal
  relay paths, and authenticated submission bypass the gateway entirely.
  An attacker who can reach the MTA directly — a second MX record, a
  backup path, an internal host — is unaffected.
- **It is a second parser.** Gateways have their own bugs; you have
  moved the attack surface, not removed it.
- **It does not patch the MTA.** The finding stays open in every scan.

The free control is better than the purchased one. That sentence is the
whole point of this disclosure.

## The interim measures

If you genuinely cannot upgrade immediately — a frozen legacy branch, a
vendor-mandated maintenance window — the corpus offers two stopgaps,
both explicitly temporary:

- **Disable DSN features**: `smtpd_discard_ehlo_keywords` to strip DSN
  extensions from EHLO replies, and restrict DSN parameters. This
  reduces the surface where the malformed code can ride in — it does not
  remove the parser from the reply path, which is why it is a
  *reduction*, not a mitigation. The corpus's phrase: "reduces exposure
  if you cannot upgrade immediately."
- **Detection posture**: crash-log alerting on repeated SIGSEGV from
  one service, process-churn monitoring, spool-pressure thresholds —
  the Part 9 detection stack, stood up while the window is open.

## Residual risk

> Near zero once upgraded.

That is the whole residual-risk section, and the corpus means it.
This CVE has no partial-fix story, no "upgraded but still exposed"
caveat, no configuration that survives into the fixed version. The fixed
line ends the conversation: the parser stops at the end of the buffer,
the malformed code is rejected, the crash path is gone. Impact 5.55,
rank 19 of 26, C=2, uncovered 1.85 — and the entire corpus's cheapest,
cleanest close.

## The series in one breath

The door that accepts anyone (Part 1) sits in the quiet backbone
(Part 2), built as a toolbox of disposable processes (Part 3) by a
designer who planned for attack (Part 4), around an engine room whose
queue survives any crash (Part 5). The flaw hides where the standards
made an optional component (Part 6): the parser walks past the end of
its buffer on a bare code (Part 7), every branch had a fixed release
(Part 8), the chain is five steps and the containment is the design
(Part 9). And the way out is the simplest line in the corpus: **upgrade,
and everything else is theatre.**

*This is an OwlMan disclosure series: independent analysis of public
advisories, written to be read by operators. Nothing here is financial,
legal, or vendor advice — apply the fix.*