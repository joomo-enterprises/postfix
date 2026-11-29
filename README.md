# Postfix: The Door That Accepts Anyone — OwlMan Disclosure (10 parts)

OwlMan disclosure series on Postfix and CVE-2026-43964 (buffer over-read
and process crash via an enhanced status code that lacks text after the
third number), for publication under **data-messaging** on owlman.info.

| Part | Title (catchy headline) | File | Image | Other Image (no text) |
|------|-------------------------|------|-------|------------------------|
| 1 | The Door That Accepts Anyone: What Postfix Actually Is | `part-01.md` | `images/part1-port25.jpg` | `other_images/part1.jpg` |
| 2 | The Quiet Backbone: How Mail Actually Moves | `part-02.md` | `images/part2-backbone.jpg` | `other_images/part2.jpg` |
| 3 | A Toolbox, Not a Tool: The Postfix Process Model | `part-03.md` | `images/part3-master.jpg` | `other_images/part3.jpg` |
| 4 | The Free Mail Server That Runs the Internet's Mail | `part-04.md` | `images/part4-history.jpg` | `other_images/part4.jpg` |
| 5 | The Engine Room: The Queue and the Bounce | `part-05.md` | `images/part5-qmgr.jpg` | `other_images/part5.jpg` |
| 6 | The Small Failures First: Enhanced Status Codes | `part-06.md` | `images/part6-rfc3463.jpg` | `other_images/part6.jpg` |
| 7 | The First and Most Fundamental Flaw: CVE-2026-43964 | `part-07.md` | `images/part7-overread.jpg` | `other_images/part7.jpg` |
| 8 | All Prior Released Versions: The Version Story | `part-08.md` | `images/part8-versions.jpg` | `other_images/part8.jpg` |
| 9 | From Hello to Crash: The Chain and the Containment | `part-09.md` | `images/part9-chain.jpg` | `other_images/part9.jpg` |
| 10 | The Way Out: Upgrade, and Everything Else Is Theatre | `part-10.md` | `images/part10-wayout.jpg` | `other_images/part10.jpg` |

## Looming-problem arc

- **Parts 1–3**: what Postfix is (the door that accepts anyone, 55% MTA
  share, 2.09M mail domains), the quiet backbone of mail transport and
  the four lines every connection speaks, and the fleet process model —
  master, smtpd, cleanup, qmgr, trivial-rewrite — that contains crashes
  → the position problem.
- **Parts 4–6**: the history that produced the fleet (Wietse Venema,
  IBM, 1998, containment design), the engine room where the queue and
  the bounces live, and the small syntax first — RFC 3463's optional
  text and the parser walk past the end of the buffer → the mechanism.
- **Parts 7–8**: the CVE itself — buffer over-read, process crash,
  remote, pre-auth, no TLS, DoS only, fixed 3.8.16/3.9.10/3.10.9 — and
  the version story where every branch has a fixed column → the
  exposure problem.
- **Parts 9–10**: the five-step chain and the containment math
  (per-connection vs shared service; churn vs queue degradation), and
  the way out — the cheapest remediation in the corpus: upgrade, and
  everything else is theatre → the fix.

## Publication notes (CI-Nuke site, topic: data-messaging)

- Topic: `data-messaging` (🗄️, `_id 6b05f6dcdb3012c767d50e71`).
- Each part has YAML front-matter with `title`, `slug`, `topic`, `part`,
  `status` — ingest-ready for Mongo `stories`.
- Slugs follow `postfix-part-0N-<short>`; `part-07.md` slug is
  `postfix-part-07-the-first-and-most-fundamental-flaw` (fixed arc
  pattern).
- Image layout (after the Arista arrangement rule): labeled hero at TOP
  (absolute URL, `/assets/img/postfix/`), unlabeled companion before
  the closing `Next:` line (relative, `alt=""`,
  `/assets/img/postfix/v1/`).
- Ingest: `build-ingest.py` emits the idempotent mongosh upsert script
  (upsert on slug; `published_at` as BSON Date; two-figure bodytext
  pattern).

## Suggested hometext (excerpt) per part

| Part | Hometext |
|------|----------|
| 1 | Every mail server in the world accepts connections from anyone, before any credential is presented. That is the design of SMTP — and the mail server 55% of all mail domains run is Postfix. This series walks towards a flaw in that door: a remote crash in the parser that reads the very first lines every connection speaks. Impact 5.55, rank 19 of 26. |
| 2 | Email is the internet's asynchronous transport: one message crosses six hops, and Postfix occupies every exposed middle. This part follows one message through the machinery — and marks the exact places where the parser this series walks towards is waiting. Unauthenticated by protocol design, logged as just another connection. |
| 3 | Postfix is not one daemon — it is a fleet of small daemons supervised by a master process. That 1998 design decision is why a crash bug in 2026 is moderate instead of critical: a crash kills one child, not the daemon. This part maps the fleet, because the CVE's blast radius depends on which ship it sinks. |
| 4 | Postfix was written by one man, Wietse Venema, at IBM's Watson Research center in 1998 — as a deliberate answer to Sendmail's problems. The design goal was not 'secure'; it was containment: assume attack, make the damage stay small. Twenty-eight years later, that decision is the reason this CVE is moderate. |
| 5 | Everything that enters a Postfix system passes through the queue manager — accepted mail, deferred mail, bounces, delivery-status notifications. And it is in exactly those messages that enhanced status codes appear. This part maps the engine room and marks where the parser's location would change everything. |
| 6 | Enhanced status codes — the three-part dotted codes (5.1.1, 4.4.1) mail servers append to almost every reply. RFC 3463 defines them; the RFC makes the trailing text optional; and the parser that walks them was written as if it were required. That one mismatch is the entire bug. |
| 7 | The first and most fundamental flaw: CVE-2026-43964 — a buffer over-read and process crash in Postfix, triggered by an enhanced status code that lacks text after the third number. Reachable by any host on the internet, no credentials, no TLS. Not code execution, not disclosure — a crash. Fixed: 3.8.16 / 3.9.10 / 3.10.9. |
| 8 | In the FRRouting disclosure of this corpus, the version story had no fixed column. Here the story is the opposite: every affected branch has a fixed release, the fix shipped across all three at once, and the remediation table has exactly one row that matters. |
| 9 | Five steps, no credentials, no TLS, no feature: connect, speak a code, crash a process, repeat. This part walks the exploitation chain from the corpus, then does the honest blast-radius math — because the difference between 'annoyance' and 'outage' is one sentence in the advisory that was never written. |
| 10 | The corpus ends its Postfix deep-dive with the clearest sentence in the whole set: 'the vendor fix is the answer, and everything else is theatre.' This part walks the remediation table, the gateway's blind spots, and the residual risk — which is near zero once you upgrade. |

## Patch artefact (upstream fix, verified 2026-11-30)

- `PATCH/dsn_util-cve-2026-43964.patch` — the real one-line change in
  `src/global/dsn_util.c` (`cp += len + 1` → `cp += len`), generated
  mechanically from upstream 3.10.8 → 3.10.9 source and cross-checked
  against the 3.9.9 → 3.9.10 and 3.8.15 → 3.8.16 diffs (identical hunk).
- `PATCH/BUILD.md` — provenance (Wietse Venema's 3 May 2026 announcement),
  affected/fixed matrix, sha256s, apply and build instructions, findings.
- `PATCH/SHA256SUMS` — upstream tarball hashes (3.8.15/16, 3.9.9/10,
  3.10.8/9) plus the patch hash.
- `PATCH/build-patched.sh` — download → sha256 verify → patch → build.
- Verified: applies clean to 3.8.15 / 3.9.9 / 3.10.8, correctly rejected on
  3.10.9; 3.10.8 + patch compiles with gcc 13.3.0 (`make -j4`, exit 0) and
  produces `bin/postconf` and `libexec/{master,qmgr,smtpd}`.

## GitHub + download (2026-11-29, live)

- Repo: **github.com/joomo-enterprises/postfix** (public) — this whole
  folder (10 parts, README, images/, other_images/).
- Release: **v1.1.0** — `postfix-cve-2026-43964-docs-and-patch.zip`
  (README + all 10 parts + `PATCH/`, including the upstream fix). The
  docs-only **v1.0.0** asset remains for history.
- Published on owlman.info under `data-messaging`
  (`_id 6b05f6dcdb3012c767d50e71`): all 10 articles live at
  `https://owlman.info/article/data-messaging/postfix-part-0N-*`
  (verified 200, images 200, sitemap carries all 10).
- Download module: dir_item `postfix-cve-2026-43964-documentation-set`
  (kind download, `topic_slug: data-messaging`, `series: postfix-part-`)
  auto-surfaces at the foot of every published postfix article — blurb +
  one Continue → `/downloads/item/6b0c7051b454e02b4df404ce` (item page
  carries the donation widget). Points at the v1.1.0 asset since
  2026-11-30.

## Source corpus

- `/mnt/d/k/internetworking/c2-c3-bugs/07-postfix-cve-2026-43964.md`
  (impact 5.55, rank 19 of 26, C=2, uncovered 1.85, SEC (DoS) —
  PATCHED 3.8.16 / 3.9.10 / 3.10.9)
- `topics-mapping.md` (data-messaging topic assignment, row 19)

_Internal author archive. Article bodies must not contain /mnt paths._