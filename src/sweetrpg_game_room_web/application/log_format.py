# -*- coding: utf-8 -*-
__author__ = "Paul Schifferer <dm@sweetrpg.com>"
"""log_format.py
Log formatting.
"""

import logging
import re

_USER_SEGMENT = re.compile(r"(/users/)[^/\s?'\"]+")


class RedactingFormatter(logging.Formatter):
    """Removes user ids from API paths, which request errors carry into messages and tracebacks."""

    def format(self, record: logging.LogRecord) -> str:
        """Formats the record, then redacts the user path segment."""
        return _USER_SEGMENT.sub(r"\1<redacted>", super().format(record))
