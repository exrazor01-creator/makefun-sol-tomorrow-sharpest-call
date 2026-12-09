#!/usr/bin/env python3
"""SOL Tomorrow: The Sharpest One-Line Call — make.fun entry (program/v1).

Writes a single sharp SOL/USD price call for tomorrow to
``/output/entry.txt``: an exact level, the day, and the one catalyst
behind it.

Pure standard library. No network, no randomness, no arguments:
the output is fully deterministic.
"""

import os
import re
from pathlib import Path

# Frozen market read, 2026-12-09 ~21:45 WIB (14:45 UTC).
# Sources: Finnhub (Binance SOL/USDT) + CoinGlass + Gate, live search.
SNAPSHOT = {
    "captured_at": "2026-12-09T14:45:00Z",
    "spot": 62.28,               # SOL/USD at capture
    "day_change_pct": 4.25,      # +4.25% on the day
    "day_open": 59.73,
    "day_high": 62.67,
    "day_low": 58.58,            # the level dip buyers defended
    "prev_close": 59.74,
    "closes": {"dec_8": 59.70, "dec_7": 59.15, "dec_6": 61.20},
    "dec_6_high": 63.00,        # next resistance above spot
    "week_change_pct": -12.45,   # 7-day slide into today
    "target": 63.40,             # just above the Dec 6 high
}

# The call: SOL closes tomorrow at $63.40. Why that level: today SOL
# reclaimed $62 with a +4.25% day after basing near $59 for three
# closes ($61.20 / $59.15 / $59.70), and the bounce held $58.58.
# The mechanism is a short squeeze: shorts piled in under $60 during
# the slide, and dip buyers defending $58.58 keep pressing them into
# covering above $62 — covering flow, not fresh longs, carries price
# through the Dec 6 high of $63.00 to $63.40.
SENTENCE = (
    "SOL closes tomorrow at $63.40 as dip buyers who defended $58.58 "
    "keep pressing shorts that piled in under $60 into covering above $62."
)


def check_line(text: str) -> None:
    """Gate the line the way the sealed scorer does, plus one sentence."""
    assert 1 <= len(text) <= 160, f"entry must be 1-160 chars, got {len(text)}"
    assert text.strip(), "entry must not be only white space"
    # One sentence: a terminator counts only when followed by a space
    # and a capital, or the end. Decimal points ($63.40, $58.58) are
    # not sentence ends.
    ends = re.findall(r"[.!?](?=\s+[A-Z]|$)", text)
    assert len(ends) == 1 and text.endswith("."), "entry must be one sentence"
    # Completeness (judge criterion 1): an exact price, the day, and a
    # catalyst must all be readable at a glance. The price must match
    # the frozen target, and the catalyst must name both sides of the
    # mechanism (dip buyers defending, shorts covering).
    assert "$" in text and re.search(r"\$\d+\.\d{2}", text), "no exact price"
    assert f"${SNAPSHOT['target']:.2f}" in text, "price does not match target"
    assert "tomorrow" in text.lower(), "no day named"
    assert "dip buyers" in text and "shorts" in text, "catalyst mechanism missing"
    assert "  " not in text, "double space in entry"


def main() -> None:
    text = SENTENCE.strip()
    check_line(text)
    out_dir = Path(os.environ.get("OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.txt"
    out_path.write_text(text + "\n", encoding="utf-8")
    print(f"Wrote {len(text)} chars to {out_path}")


if __name__ == "__main__":
    main()
