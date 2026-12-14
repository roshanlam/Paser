"""Backwards-compatible entry point: convert every URL in links.txt into data/.

Equivalent to `python -m paser batch links.txt -o data`. See `python -m paser --help`.
"""

import sys

from paser.cli import main

if __name__ == "__main__":
    sys.exit(main(["batch", "links.txt", "-o", "data", *sys.argv[1:]]))
