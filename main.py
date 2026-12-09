#!/usr/bin/env python3
"""SOL Tomorrow: The Sharpest One-Line Call.

Writes one sentence to /output/entry.txt: an exact SOL/USD price call
for tomorrow plus the single catalyst behind it.

The call: SOL closes tomorrow at $63.40, because the dip buyers who
defended $58.58 keep pressing the shorts that piled in under $60,
forcing them to cover above $62.

Pure standard library. No network, no randomness, no input files,
no environment secrets: the sentence is fixed and deliberate, and
the program only validates it against the competition gate before
writing it out.
"""

from __future__ import annotations

import os
import re
import sys

# The entry, split across literals so no source line exceeds 79 chars.
CALL = (
    "SOL closes tomorrow at $63.40 as dip buyers who defended $58.58 "
    "keep pressing shorts that piled in under $60 into covering above $62."
)

PRICE_RE = re.compile(r"\$\d+(?:\.\d+)?")
DECIMAL_RE = re.compile(r"\d+\.\d+")

# The call's load-bearing facts: exact close, defended floor, trigger.
EXPECTED_CLOSE = "$63.40"
EXPECTED_FLOOR = "$58.58"
EXPECTED_TRIGGER = "above $62"
EXPECTED_ACTORS = ("dip buyers", "shorts")


def check_call_content(text: str) -> None:
    """Reviser check: the sentence must carry the exact call, not any call.

    Guards against a silent edit drifting the price, the floor, the
    trigger level, the day, or the mechanism the judge scores on.
    """
    for token in (EXPECTED_CLOSE, EXPECTED_FLOOR, EXPECTED_TRIGGER):
        if token not in text:
            raise ValueError(f"entry is missing required token {token!r}")
    if "tomorrow" not in text or "SOL" not in text:
        raise ValueError("entry must name SOL and the day (tomorrow)")
    for actor in EXPECTED_ACTORS:
        if actor not in text:
            raise ValueError(f"entry is missing catalyst actor {actor!r}")
    if "  " in text:
        raise ValueError("entry must not contain a double space")
    prices = PRICE_RE.findall(text)
    if prices[0] != EXPECTED_CLOSE:
        raise ValueError("first price in the entry must be the close call")



def check_gate(text: str) -> None:
    """Enforce the competition gate: 1-160 chars, one line, one sentence."""
    if not text or text != text.strip():
        raise ValueError("entry must be non-blank with no surrounding space")
    if not 1 <= len(text) <= 160:
        raise ValueError(f"entry is {len(text)} chars, gate allows 1-160")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be exactly one line")
    if "  " in text:
        raise ValueError("entry must not contain a double space")
    if not text.endswith("."):
        raise ValueError("entry must end with a full stop")
    body = text[:-1]
    if "!" in body or "?" in body:
        raise ValueError("entry must be one sentence, no ! or ? allowed")
    without_decimals = DECIMAL_RE.sub("", body)
    if "." in without_decimals:
        raise ValueError("entry must be one sentence, extra full stop found")
    if not PRICE_RE.search(text):
        raise ValueError("entry must name an exact SOL/USD price")


def output_path() -> str:
    """Honour MAKEFUN_OUTPUT_DIR, else the grader's /output directory."""
    base = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return os.path.join(base, "entry.txt")


def main() -> int:
    check_gate(CALL)
    check_call_content(CALL)
    path = output_path()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(CALL + "\n")
    with open(path, "r", encoding="utf-8") as handle:
        written = handle.read()
    if written.strip() != CALL:
        raise ValueError("round-trip check failed: file differs from call")
    print(f"wrote {len(CALL)}-char entry to {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
