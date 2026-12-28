"""PiZeLi public Python API.

The historic nazelo_trust implementation namespace remains stable for consumers
of evidence receipts and third-party preset extensions. Both names refer to
the same objects, not to independent copies of the implementation.
"""
from nazelo_trust import __all__, __version__
from nazelo_trust import __getattr__
