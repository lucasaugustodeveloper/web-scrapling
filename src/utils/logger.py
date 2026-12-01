"""Simple logging wrapper.

This module centralises the logger configuration used across the
project so we don't repeat the boilerplate everywhere.
"""
import logging

# Configure a module-level logger that callers can import.
logger = logging.getLogger("web-scrapling")
# Default level is INFO; tests can adjust.
logger.setLevel(logging.INFO)
# Create a simple stream handler with a concise format.
handler = logging.StreamHandler()
handler.setFormatter(
    logging.Formatter("[%(levelname)s] %(name)s: %(message)s")
)
logger.addHandler(handler)
# Avoid propagating to root logger to prevent duplicate output.
logger.propagate = False

# End of file
