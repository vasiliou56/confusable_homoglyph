"""Confusable homoglyph detection.

Public API re-exports the small, focused surface defined in :mod:`core`.
"""

from .core import (
    CONFUSABLES,
    CONFUSABLE_TARGETS,
    ConfusableMatch,
    find_confusables,
    is_confusable,
    skeleton,
)

__all__ = [
    "CONFUSABLES",
    "CONFUSABLE_TARGETS",
    "ConfusableMatch",
    "find_confusables",
    "is_confusable",
    "skeleton",
]
