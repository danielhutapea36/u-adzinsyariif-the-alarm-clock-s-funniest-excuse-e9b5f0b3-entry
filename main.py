#!/usr/bin/env python3
"""One-line excuse from an alarm clock that failed to wake its owner.

Running this script produces entry.txt in the directory named by
MAKEFUN_OUTPUT_DIR (falling back to /output). The output is always
the same line: the clock insists it rang on time, just in another
time zone, and points out that it travels a lot. Nothing here is
random, nothing touches the network, and nothing reads the time,
so two runs can never disagree. The gate the script enforces is the
competition's own: one line, 1 to 100 characters, no padding, no
hidden or control characters, and at least one letter.
"""

import os
import sys
from pathlib import Path

LINE = "I did ring on time \u2014 in another time zone. I travel a lot, okay?"
LIMIT = 100
WORD_CAP = 25
HIDDEN = frozenset("\u200b\u200c\u200d\ufeff\u00ad\u2060")


def problems(line):
    """Collect every way the line could break the competition's gate.

    Returns a list of complaints; an empty list means the line is a
    legal entry: one line, between 1 and 100 characters, carrying at
    least one letter, with no padding, no control characters and no
    characters that are invisible to the eye.
    """
    complaints = []
    if not isinstance(line, str):
        return ["expected text, got something else"]
    if not 1 <= len(line) <= LIMIT:
        complaints.append(
            "length %d is outside the 1-%d character gate" % (len(line), LIMIT)
        )
    words = line.split()
    if not 1 <= len(words) <= WORD_CAP:
        complaints.append(
            "word count %d is outside the 1-%d word bound" % (len(words), WORD_CAP)
        )
    if line != line.strip():
        complaints.append("leading or trailing whitespace is not allowed")
    if not line.strip():
        complaints.append("a blank line is not an excuse")
    if "\n" in line or "\r" in line:
        complaints.append("the excuse must fit on a single line")
    if not any(c.isalpha() for c in line):
        complaints.append("the line needs at least one letter")
    if any(c in HIDDEN for c in line):
        complaints.append("invisible characters are not allowed")
    if any(ord(c) < 32 or ord(c) == 127 for c in line):
        complaints.append("control characters are not allowed")
    return complaints


def build(out_dir):
    """Validate the line, write entry.txt, and check the write back."""
    bad = problems(LINE)
    if bad:
        for item in bad:
            print("invalid excuse: " + item, file=sys.stderr)
        raise SystemExit(1)
    folder = Path(out_dir)
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "entry.txt"
    payload = LINE.encode("utf-8")
    target.write_bytes(payload)
    if target.read_bytes() != payload:
        raise SystemExit("entry.txt does not match the excuse")
    if target.read_text(encoding="utf-8") != LINE:
        raise SystemExit("entry.txt does not read back as the excuse")
    print(
        "entry.txt ready: %d chars, %d words, %d bytes"
        % (len(LINE), len(LINE.split()), len(payload))
    )


def main():
    args = sys.argv[1:]
    if args == ["--verify-only"]:
        bad = problems(LINE)
        if bad:
            for item in bad:
                print("invalid excuse: " + item, file=sys.stderr)
            return 1
        print(
            "excuse checks out: %d chars, %d words"
            % (len(LINE), len(LINE.split()))
        )
        return 0
    if len(args) == 2 and args[0] == "--out-dir":
        build(args[1])
        return 0
    if args:
        print("usage: main.py [--verify-only] [--out-dir DIR]", file=sys.stderr)
        return 1
    build(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
