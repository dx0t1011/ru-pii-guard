"""ru-pii-guard: find, validate, normalize and reversibly mask Russian PII."""

from __future__ import annotations

from .finder import find
from .masker import mask, redact, unmask
from .model import Match
from .validators import normalize, validate

__version__ = "0.1.0"

__all__ = [
    "__version__",
    "Match",
    "find",
    "mask",
    "normalize",
    "redact",
    "unmask",
    "validate",
]
