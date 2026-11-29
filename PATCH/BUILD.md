# CVE-2026-43964 — upstream patch and build recipe

This is **upstream's fix, not an OwlMan-authored patch**. The one-line change
was published by Wietse Venema in the Postfix 3.11.2 / 3.10.9 / 3.9.10 / 3.8.16
announcement (3 May 2026) and is present verbatim in the fixed release sources.
The diff here was produced mechanically from `postfix-3.10.8` → `postfix-3.10.9`
and cross-checked against the `3.9.9`→`3.9.10` and `3.8.15`→`3.8.16` diffs: the
hunk is identical in all three branches.

- Announcement: https://www.postfix.org/announcements/postfix-3.11.2.html
- Mailing-list copy: https://www.mail-archive.com/postfix-announce@postfix.org/msg00110.html
- oss-security thread: https://www.openwall.com/lists/oss-security/2026/05/04/25
- CVE record: https://www.cve.org/CVERecord?id=CVE-2026-43964

## Affected and fixed

| Branch | Affected | Fixed |
|--------|----------|-------|
| 3.10   | 3.10 < 3.10.9 (and all earlier, back to 2.3) | 3.10.9 |
| 3.9    | 3.9 < 3.9.10  | 3.9.10 |
| 3.8    | 3.8 < 3.8.16  | 3.8.16 |
| 3.11   | —             | 3.11.2 |

## The defect

`dsn_split()` in `src/global/dsn_util.c` parses an optional RFC 3463 enhanced
status code (for example `5.7.2`) from the front of a reply. After copying the
code it advanced with `cp += len + 1`, skipping one byte past the code as if a
separator were guaranteed. When the code is **not followed by any text**,
`cp` lands one byte past the terminating NUL and the subsequent
`while (ISSPACE(*cp))` reads out of bounds — a one-byte over-read that can
terminate the process.

Reachability, per the upstream announcement: not triggerable with an SMTP or
LMTP server response; confirmed with an `access(5)` table and likely with a
policy-server response; possibly via pipe-to-command output, `header_checks(5)`,
`body_checks(5)`, an `error(8)` transport in `transport_maps`, or a milter
response; confirmed with a DNSBL server TXT response when `rbl_reply_maps` or
`default_rbl_reply` is configured with `$rbl_code $rbl_text`.

The fix is one character of arithmetic:

```diff
-	cp += len + 1;
+	cp += len;
```

Do **not** "complete" the patch by touching the other `cp += len + 1` in the
same file (`dsn_valid()`, around line 128). There the `+ 1` skips a dot that
the preceding check has already proven present; it is correct and upstream left
it unchanged.

## Verify upstream sources (sha256)

Downloaded 30 Nov 2026 from `http://ftp.porcupine.org/mirrors/postfix-release/official/`:

```
31d4b3eb8093d823b5a151f571719ff7c0462571bc95e6440d87ca525bfb096c  postfix-3.10.8.tar.gz
d4b4daab0af2e0c16c0d2d5ac3c7680d5ebd2001ea054f7f2a601c759801bc13  postfix-3.10.9.tar.gz
589edc0d2269a9237190d22df43bcfd87ffe4b547c09c83c486870aaea00c7f6  postfix-3.9.9.tar.gz
1508ac739955c0d28aa27f874071c5844dfaed8c609cf704515fea5e8b392915  postfix-3.9.10.tar.gz
177061771275fe2c6d14f5d7af0cf559b10bbfa0579f1c28c9813ace095a982f  postfix-3.8.15.tar.gz
54244c05f71cfa22adc70506b8ef7e17cb55e18ac2595332ec629d8ea0f0e5f4  postfix-3.8.16.tar.gz
```

## Apply to a vulnerable tree

Example: 3.10.8. The same hunk applies cleanly to 3.8.15 and 3.9.9 (verified
with `patch -p1 --dry-run`) and is correctly rejected as already applied on
3.8.16 / 3.9.10 / 3.10.9.

```sh
curl -fSLO http://ftp.porcupine.org/mirrors/postfix-release/official/postfix-3.10.8.tar.gz
echo "31d4b3eb8093d823b5a151f571719ff7c0462571bc95e6440d87ca525bfb096c  postfix-3.10.8.tar.gz" | sha256sum -c -
tar xzf postfix-3.10.8.tar.gz
cd postfix-3.10.8
patch -p1 < ../PATCH/dsn_util-cve-2026-43964.patch
```

Or run the bundled `build-patched.sh`, which downloads, verifies, patches and
builds in one step.

## Build

```sh
make                 # normal build; add CCARGS/AUXLIBS per src/INSTALL for DB/TLS/SASL
sudo make install
```

The build used for verification (no Berkeley DB or NIS headers on the test
host) was:

```sh
make -f Makefile.init makefiles CCARGS="-DNO_DB -DNO_NIS"
make -j4
```

that is a supported Postfix configuration (`README_FILES/DB_README`,
`README_FILES/INSTALL`), used only to prove the patched source compiles. A
production build should keep your normal database, TLS and SASL options.

## What was verified

- Patch generated from the real `3.10.8` → `3.10.9` source diff, not hand-written.
- Same hunk present in the `3.9.9` → `3.9.10` and `3.8.15` → `3.8.16` diffs.
- `patch -p1 --dry-run` applies clean to 3.10.8, 3.9.9 and 3.8.15; rejected on 3.10.9.
- Compiled 3.10.8 + patch with gcc 13.3.0 (Ubuntu 24.04, WSL2): `make -j4`
  exited 0; `bin/postconf`, `libexec/master`, `libexec/qmgr`, `libexec/smtpd`
  produced; `bin/postconf -d mail_version` reports `3.10.8`.
- Source after patch contains `cp += len;` at `src/global/dsn_util.c:157`.

## Note on version strings

Patching a 3.10.8 tree does not change `mail_version`; it still reports 3.10.8.
If your configuration management keys on the version string, deploy the
released fixed line (3.10.9 / 3.9.10 / 3.8.16 / 3.11.2) instead of a
locally-patched tree, or carry your own build identifier.