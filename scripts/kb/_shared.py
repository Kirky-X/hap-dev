"""Stateless KB primitives. Maintained in flutter-dev/scripts/kb/_shared.py.

Vendored with tests/test_shared_core.py in hap-dev and element-dev.
Keep this module standard-library only; adapters own config, retrieval policy,
payloads, model loading, I/O and the lifecycle of each local index.
"""
from __future__ import annotations

import hashlib
from typing import Any

RELEASE = "1.0.0"


def _make_id(url: str) -> str:
    return hashlib.sha1(url.encode("utf-8")).hexdigest()


def _point_id(doc_id: str) -> int:
    """Stable uint64 point id from the first 16 hex chars of the sha1 id."""
    return int(doc_id[:16], 16)


def _is_cjk(ch: str) -> bool:
    """True if ch is a CJK ideograph (Han script) or CJK punctuation."""
    if not ch:
        return False
    cp = ord(ch)
    # CJK Unified Ideographs + extensions A/B/C/D/E/F + CJK punctuation
    return (
        0x4E00 <= cp <= 0x9FFF      # CJK Unified Ideographs
        or 0x3400 <= cp <= 0x4DBF   # CJK Extension A
        or 0x20000 <= cp <= 0x2A6DF  # CJK Extension B
        or 0x2A700 <= cp <= 0x2B73F  # CJK Extension C
        or 0x2B740 <= cp <= 0x2B81F  # CJK Extension D
        or 0x2B820 <= cp <= 0x2CEAF  # CJK Extension E
        or 0x2CEB0 <= cp <= 0x2EBEF  # CJK Extension F
        or 0x3000 <= cp <= 0x303F    # CJK Symbols and Punctuation
        or 0xFF00 <= cp <= 0xFFEF    # Halfwidth/Fullwidth Forms
    )


def _minmax(values: list[float]) -> list[float]:
    if not values:
        return []
    lo, hi = min(values), max(values)
    if hi - lo < 1e-12:
        # all equal -> normalize to 1.0 so a tie doesn't zero out the signal
        return [1.0] * len(values)
    return [(v - lo) / (hi - lo) for v in values]


def _dedupe(items: list[str]) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for x in items:
        if x not in seen:
            seen.add(x)
            out.append(x)
    return out


def _vec_to_list(v: Any) -> list[float]:
    """Normalize numpy / list / tuple vector to a plain list[float]."""
    if hasattr(v, "tolist"):
        v = v.tolist()
    return [float(x) for x in v]
