#!/bin/sh
# Build a patched Postfix for CVE-2026-43964 from upstream source.
# The patch is upstream's one-line fix (src/global/dsn_util.c), not an
# OwlMan-authored change. See BUILD.md.
#
# Usage: ./build-patched.sh [version]
#        VERSION defaults to 3.10.8 (the last vulnerable 3.10 release).
#        CCARGS may be set to your normal Postfix build options; when unset,
#        the script builds with -DNO_DB -DNO_NIS so it works on minimal hosts.
set -eu

VERSION="${1:-3.10.8}"
CCARGS="${CCARGS:--DNO_DB -DNO_NIS}"
BASE="http://ftp.porcupine.org/mirrors/postfix-release/official"
DIR="$(cd "$(dirname "$0")" && pwd)"

case "$VERSION" in
  3.8.15) SHA="177061771275fe2c6d14f5d7af0cf559b10bbfa0579f1c28c9813ace095a982f" ;;
  3.9.9)  SHA="589edc0d2269a9237190d22df43bcfd87ffe4b547c09c83c486870aaea00c7f6" ;;
  3.10.8) SHA="31d4b3eb8093d823b5a151f571719ff7c0462571bc95e6440d87ca525bfb096c" ;;
  *)
    echo "No pinned sha256 for $VERSION; edit this script first." >&2
    exit 1
    ;;
esac

TARBALL="postfix-$VERSION.tar.gz"
if [ ! -f "$TARBALL" ]; then
  curl -fSLO "$BASE/$TARBALL"
fi
echo "$SHA  $TARBALL" | sha256sum -c -

if [ ! -d "postfix-$VERSION" ]; then
  tar xzf "$TARBALL"
fi

cd "postfix-$VERSION"
patch -p1 --dry-run < "$DIR/dsn_util-cve-2026-43964.patch"
patch -p1 < "$DIR/dsn_util-cve-2026-43964.patch"

echo "Building with CCARGS=\"$CCARGS\" (override with the CCARGS env var)"
make -f Makefile.init makefiles CCARGS="$CCARGS"
make

echo
echo "Built. Daemons are in libexec/, tools in bin/."
echo "Verify the fix: grep -n 'cp += len;' src/global/dsn_util.c"