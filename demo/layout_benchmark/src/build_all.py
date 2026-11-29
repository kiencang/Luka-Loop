"""Rebuild all four real-science layout benchmark PDFs in demo/layout_benchmark/."""

from __future__ import annotations

import sys

import doc01_ieee
import doc02_textbook
import doc03_policy
import doc04_landscape


def main() -> int:
    for mod in (doc01_ieee, doc02_textbook, doc03_policy, doc04_landscape):
        mod.build()
    return 0


if __name__ == "__main__":
    sys.exit(main())
