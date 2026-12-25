"""Local canonicalization identities, not anonymity or cross-implementation proof."""

from __future__ import annotations

import hashlib
import json
import math
from dataclasses import fields, is_dataclass

PROFILE = "violet-json/2:UTF8,sorted-keys,compact,no-unicode-normalization"
NORMALIZATION = (
    "exact-duplicates-collapse;state-uppercase;party-trim;history-retained/1"
)


def wire(value: object, depth: int = 0) -> object:
    if depth > 16:
        return {"unsupported": "depth-limit"}
    if isinstance(value, str):
        try:
            value.encode("utf-8")
        except UnicodeError:
            return {"unsupported_unicode": ascii(value)}
        return value
    if type(value) is int:
        return {"integer_hex": hex(value)}
    if value is None or type(value) is bool:
        return value
    if type(value) is float:
        return value if math.isfinite(value) else {"nonfinite_float": repr(value)}
    if isinstance(value, (tuple, list)):
        return [wire(item, depth + 1) for item in value]
    if isinstance(value, (set, frozenset)):
        return sorted((wire(item, depth + 1) for item in value), key=canonical)
    if is_dataclass(value) and not isinstance(value, type):
        return {f.name: wire(getattr(value, f.name), depth + 1) for f in fields(value)}
    if isinstance(value, dict):
        pairs = [[wire(k, depth + 1), wire(v, depth + 1)] for k, v in value.items()]
        return {"mapping": sorted(pairs, key=canonical)}
    return {"unsupported_type": type(value).__name__}


def canonical(value: object) -> str:
    return json.dumps(
        value,
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    )


def digest(value: object) -> str:
    return hashlib.sha256(canonical(wire(value)).encode("utf-8")).hexdigest()
