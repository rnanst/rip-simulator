#!/usr/bin/env python3

import sys
from io import TextIOWrapper

from view import main


def _configure_encoding() -> None:
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, TextIOWrapper):
            stream.reconfigure(encoding="utf-8")


if __name__ == "__main__":
    _configure_encoding()
    main()
