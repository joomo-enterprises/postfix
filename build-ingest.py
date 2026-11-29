#!/usr/bin/env python3
"""Build the mongosh ingest payload for the 10-part Postfix disclosure.

Reads part-01..part-10.md, converts bodytext to HTML, rewrites the single
md image ref into the two-figure layout (labeled hero TOP absolute URL,
unlabeled companion before **Next:** relative /v1/), emits /tmp/mongosh JS.
"""
import json
import re
import os

import markdown

SRC = "/mnt/d/k/internetworking/owlman/Postfix"
PRODUCT = "postfix"
TOPIC_ID = "6b05f6dcdb3012c767d50e71"   # data-messaging
USER_ID = "20662f7bd5163d58b8a8cc15"

FIG1 = ('<figure class="article-fig" style="margin-top:1rem">'
        '<img src="https://owlman.info/assets/img/%s/%s" alt=""></figure>')
FIG2 = ('<figure class="article-fig">'
        '<img src="/assets/img/%s/v1/%s" alt="" loading="lazy"></figure>')


def build_story(part_no: int) -> dict:
    path = os.path.join(SRC, f"part-{part_no:02d}.md")
    with open(path, encoding="utf-8") as fh:
        text = fh.read()

    fm = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    meta = dict(re.findall(r'^(\w+):\s*"?(.*?)"?\s*$', fm.group(1), re.M))
    body = text[fm.end():]

    # strip the front-matter H1 (view renders the title)
    body = re.sub(r"^# .*$\n", "", body, count=1, flags=re.M)

    # capture hero ref, then drop the md image line (replaced by figures)
    mimg = re.search(r"!\[[^\]]*\]\((images/[^)]+)\)", body)
    hero = mimg.group(1).removeprefix("images/") if mimg else None
    body = re.sub(r"!\[[^\]]*\]\(images/[^)]+\)\n?", "", body, count=1)

    html = markdown.markdown(body, extensions=["tables", "fenced_code", "sane_lists", "nl2br"])

    # figure 1: labeled hero at the TOP of the body (lead)
    fig1 = ""
    if hero:
        fig1 = FIG1 % (PRODUCT, hero)

    # figure 2: unlabeled companion immediately before the closing **Next:**
    mnext = re.search(r"<p><strong>Next:", html)
    fig2 = FIG2 % (PRODUCT, f"part{part_no}.jpg")
    if mnext:
        html = html[:mnext.start()] + fig2 + "\n" + html[mnext.start():]
    else:
        html = html + "\n" + fig2

    bodytext = (fig1 + "\n" + html).strip()

    title = meta["title"]
    slug = meta["slug"]
    hometext = " ".join(HOMETEXT[part_no].split())
    print(f"part-{part_no:02d}: slug={slug} hero={hero} bodychars={len(bodytext)}")

    return {
        "title": title,
        "slug": slug,
        "hometext": hometext,
        "bodytext": bodytext,
        "status": "published",
        "comments_enabled": 1,
        "counter": 0,
        "rating_sum": 0,
        "rating_count": 0,
        "language": "en",
        "category_id": 413,
        "legacy_id": None,
        "author_name": "Site Admin",
    }


HOMETEXT = {
    1: "Every mail server in the world accepts connections from anyone, before any credential is presented. That is the design of SMTP — and the mail server 55% of all mail domains run is Postfix. This series walks towards a flaw in that door: a remote crash in the parser that reads the very first lines every connection speaks. Impact 5.55, rank 19 of 26.",
    2: "Email is the internet's asynchronous transport: one message crosses six hops, and Postfix occupies every exposed middle. This part follows one message through the machinery — and marks the exact places where the parser this series walks towards is waiting. Unauthenticated by protocol design, logged as just another connection.",
    3: "Postfix is not one daemon — it is a fleet of small daemons supervised by a master process. That 1998 design decision is why a crash bug in 2026 is moderate instead of critical: a crash kills one child, not the daemon. This part maps the fleet, because the CVE's blast radius depends on which ship it sinks.",
    4: "Postfix was written by one man, Wietse Venema, at IBM's Watson Research center in 1998 — as a deliberate answer to Sendmail's problems. The design goal was not 'secure'; it was containment: assume attack, make the damage stay small. Twenty-eight years later, that decision is the reason this CVE is moderate.",
    5: "Everything that enters a Postfix system passes through the queue manager — accepted mail, deferred mail, bounces, delivery-status notifications. And it is in exactly those messages that enhanced status codes appear. This part maps the engine room and marks where the parser's location would change everything.",
    6: "Enhanced status codes — the three-part dotted codes (5.1.1, 4.4.1) mail servers append to almost every reply. RFC 3463 defines them; the RFC makes the trailing text optional; and the parser that walks them was written as if it were required. That one mismatch is the entire bug.",
    7: "The first and most fundamental flaw: CVE-2026-43964 — a buffer over-read and process crash in Postfix, triggered by an enhanced status code that lacks text after the third number. Reachable by any host on the internet, no credentials, no TLS. Not code execution, not disclosure — a crash. Fixed: 3.8.16 / 3.9.10 / 3.10.9.",
    8: "In the FRRouting disclosure of this corpus, the version story had no fixed column. Here the story is the opposite: every affected branch has a fixed release, the fix shipped across all three at once, and the remediation table has exactly one row that matters.",
    9: "Five steps, no credentials, no TLS, no feature: connect, speak a code, crash a process, repeat. This part walks the exploitation chain from the corpus, then does the honest blast-radius math — because the difference between 'annoyance' and 'outage' is one sentence in the advisory that was never written.",
    10: "The corpus ends its Postfix deep-dive with the clearest sentence in the whole set: 'the vendor fix is the answer, and everything else is theatre.' This part walks the remediation table, the gateway's blind spots, and the residual risk — which is near zero once you upgrade.",
}


stories = [build_story(n) for n in range(1, 11)]

js = """const now = new Date();
const topic = ObjectId("%s");
const user = ObjectId("%s");
const stories = %s;
let inserted = 0, updated = 0;
for (const s of stories) {
  s.topic_id = topic; s.user_id = user; delete s._id;
  s.published_at = new Date(now); s.created_at = new Date(); s.updated_at = new Date();
  const r = db.stories.updateOne({slug: s.slug}, {$set: s}, {upsert: true});
  if (r.upsertedCount) inserted++; else if (r.modifiedCount) updated++;
}
print("inserted=" + inserted + " modified=" + updated);
""" % (TOPIC_ID, USER_ID, json.dumps(stories, indent=1))

with open("/home/sardius/.hermes/cache/scratch/postfix-ingest.js", "w", encoding="utf-8") as fh:
    fh.write(js)
print("Wrote /home/sardius/.hermes/cache/scratch/postfix-ingest.js (", len(js), "bytes )")