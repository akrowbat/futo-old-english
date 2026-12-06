#!/bin/bash
# Build dictionary/ang.dict from stats/wordlist/wordfreq.tsv by compiling
# futo-org/futo-keyboard's AOSP `dicttool` offline and running it.
#
# One-time prerequisite (development only, not needed at runtime):
#   git clone https://github.com/futo-org/futo-keyboard app-research
#
# Requirements: python3, javac (>=17), curl, jar.
# The script downloads ~160 MB of Android-framework jars into build/libs
# (compile/test-time only; the dictionary itself is self-contained).
# Delete build/ at any time; it is fully regenerated.
set -euo pipefail
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
APPREPO="$ROOT/app-research/android-keyboard"
BUILD="$ROOT/build"
LIBS="$BUILD/libs"
TOOLS="$ROOT/tools"
M="$BUILD/classes"

if [ ! -d "$APPREPO/tools/dicttool/src" ]; then
    echo "futo-keyboard source missing at $APPREPO" >&2
    echo "clone it first:  git clone https://github.com/futo-org/futo-keyboard app-research" >&2
    exit 1
fi
for cmd in python3 javac curl jar; do
    command -v "$cmd" >/dev/null || { echo "missing required tool: $cmd" >&2; exit 1; }
done

echo "== fetch classpath jars =="
mkdir -p "$LIBS"
fetch() {
    [ -s "$LIBS/$1" ] && return 0
    echo "  $1"
    curl -fL -s --retry 3 -o "$LIBS/$1" "$2"
}
fetch jsr305.jar          https://repo1.maven.org/maven2/com/google/code/findbugs/jsr305/3.0.2/jsr305-3.0.2.jar
fetch junit.jar           https://repo1.maven.org/maven2/junit/junit/4.13.2/junit-4.13.2.jar
fetch kotlin-stdlib.jar   https://repo1.maven.org/maven2/org/jetbrains/kotlin/kotlin-stdlib/1.9.0/kotlin-stdlib-1.9.0.jar
fetch annotation.jar      https://dl.google.com/dl/android/maven2/androidx/annotation/annotation/1.6.0/annotation-1.6.0.jar
fetch android-all.jar     https://repo1.maven.org/maven2/org/robolectric/android-all/12-robolectric-7732740/android-all-12-robolectric-7732740.jar
# ^ real android framework classes (Java 9 bytecode, javac 17-compatible)
CP_COMPILE="$M:$LIBS/jsr305.jar:$LIBS/junit.jar:$LIBS/kotlin-stdlib.jar:$LIBS/annotation.jar:$LIBS/android-all.jar"

echo "== compile dicttool =="
mkdir -p "$M"
find "$APPREPO/tools/dicttool/src" "$APPREPO/java/src/org/futo/inputmethod/latin/makedict" \
      "$APPREPO/tests/src/org/futo/inputmethod/latin/makedict" \
      "$APPREPO/common/src/org/futo/inputmethod/annotations" \
      "$APPREPO/common/src/org/futo/inputmethod/latin/common" \
      "$APPREPO/java/src/org/futo/inputmethod/latin/define" \
      "$TOOLS/stubs" -name '*.java' > "$BUILD/sources.txt"
for f in \
    "$APPREPO/java/src/org/futo/inputmethod/latin/NgramContext.java" \
    "$APPREPO/java/src/org/futo/inputmethod/latin/BinaryDictionary.java" \
    "$APPREPO/java/src/org/futo/inputmethod/latin/Dictionary.java" \
    "$APPREPO/java/src/org/futo/inputmethod/latin/SuggestedWords.java" \
    "$APPREPO/java/src/org/futo/inputmethod/latin/DicTraverseSession.java" \
    "$APPREPO/java/src/org/futo/inputmethod/latin/utils/CombinedFormatUtils.java" \
    "$APPREPO/java/src/org/futo/inputmethod/latin/utils/BinaryDictionaryUtils.java" \
    "$APPREPO/java/src/org/futo/inputmethod/latin/utils/JniUtils.java" \
    "$APPREPO/java/src/org/futo/inputmethod/latin/utils/WordInputEventForPersonalization.java" \
    "$APPREPO/java/src/org/futo/inputmethod/latin/utils/DictionaryInfoUtils.java" \
    "$APPREPO/java/src/org/futo/inputmethod/latin/settings/SettingsValuesForSuggestion.java" \
    "$APPREPO/tools/dicttool/tests/com/android/inputmethod/latin/dicttool/BinaryDictOffdeviceUtilsTests.java" \
    "$APPREPO/tests/src/org/futo/inputmethod/latin/utils/ByteArrayDictBuffer.java" \
; do echo "$f" >> "$BUILD/sources.txt"; done
sort -u -o "$BUILD/sources.txt" "$BUILD/sources.txt"
javac -encoding UTF-8 -nowarn -cp "${CP_COMPILE#*:}" -d "$M" @"$BUILD/sources.txt"
echo "compile OK ($(find "$M" -name '*.class' | wc -l) classes)"

echo "== build Log shim =="
# android-all's android.util.Log calls native methods on a plain JVM; use a
# functional pure-Java stand-in instead (output only).
javac -encoding UTF-8 -nowarn -d "$BUILD/shimcp" "$TOOLS/shims/android/util/Log.java"
(cd "$BUILD/shimcp" && jar cf "$BUILD/shim.jar" android)

echo "== generate combined wordlist =="
ROOT="$ROOT" python3 - <<'EOF'
import math, os, time
ROOT = os.environ["ROOT"]
src = os.path.join(ROOT, "stats/wordlist/wordfreq.tsv")
out = os.path.join(ROOT, "build/ang_wordlist.combined")
with open(src, encoding="utf-8") as f:
    pairs = [ln.rstrip("\n").split("\t") for ln in f if ln.strip()]
maxc = max(int(c) for _, c in pairs)
# format v2 stores frequency in one byte: log-scale 1..255, rank-preserving
scaled = [(w, max(1, round(254 * math.log1p(int(c)) / math.log1p(maxc)) + 1))
          for w, c in pairs]
hdr = "dictionary=main:ang,locale=ang,description=Old English (Englisc)," \
      "date=%d,version=1" % int(time.time())
with open(out, "w", encoding="utf-8") as w:
    w.write(hdr + "\n")
    for word, fr in scaled:
        w.write("word=%s,f=%d\n" % (word, fr))
print("combined: %d entries (freq log-scaled to 1..255)" % len(scaled))
EOF

echo "== makedict =="
CP_RUN="$M:$BUILD/shim.jar:$LIBS/android-all.jar:$LIBS/jsr305.jar:$LIBS/junit.jar:$LIBS/kotlin-stdlib.jar:$LIBS/annotation.jar"
mkdir -p "$ROOT/dictionary"
java -Xss32m -cp "$CP_RUN" org.futo.inputmethod.latin.dicttool.Dicttool \
    makedict -2 -s "$BUILD/ang_wordlist.combined" -d "$ROOT/dictionary/ang.dict"

echo "== verify =="
MAGIC=$(od -A n -t x1 -N 4 "$ROOT/dictionary/ang.dict" | tr -d ' \n')
echo "magic: $MAGIC (expect 9bc13afe)  size: $(stat -c%s "$ROOT/dictionary/ang.dict") bytes"
[ "$MAGIC" = "9bc13afe" ] || { echo "unexpected magic" >&2; exit 1; }
echo "wrote $ROOT/dictionary/ang.dict"
