"""Parse and format human-readable byte sizes.

The (non-binary) units use powers of 1000 (KB, MB, ...), while the IEC units
(KiB, MiB, ...) use powers of 1024.
"""

from __future__ import annotations

import re
from decimal import Decimal, ROUND_HALF_UP

__all__ = ["parse_size", "format_size"]

_SI_UNITS = ("B", "KB", "MB", "GB", "TB", "PB", "EB")

# Number, optional unit attached after optional whitespace, optional trailing
# whitespace.  "K B" and "1.2.3M" therefore do not match.
_SIZE_RE = re.compile(
    r"""
    ^\s*
    (?P<number>\d+(?:\.\d+)?|\.\d+)
    \s*
    (?P<unit>[KMGTPE]iB|[KMGTPE]B?|B)?
    \s*$
    """,
    re.IGNORECASE | re.VERBOSE,
)

_UNIT_EXPONENT = {unit[0]: i for i, unit in enumerate(("B", "K", "M", "G", "T", "P", "E"))}


def parse_size(text: str) -> int:
    """Parse a human-readable size such as ``"1.5M"`` or ``"2 MiB"``.

    Returns the size in bytes as an ``int``.  Raises ``ValueError`` for
    malformed input.
    """
    if not isinstance(text, str):
        raise ValueError(f"invalid size: {text!r}")

    match = _SIZE_RE.match(text)
    if match is None:
        raise ValueError(f"invalid size: {text!r}")

    number = Decimal(match.group("number"))
    unit = (match.group("unit") or "").upper()

    if not unit or unit == "B":
        multiplier = 1
    else:
        exponent = _UNIT_EXPONENT[unit[0]]
        # Uppercased IEC units look like "KIB"; SI ones like "KB" or "K".
        base = 1024 if unit.endswith("IB") and len(unit) == 3 else 1000
        multiplier = base**exponent

    return int(number * multiplier)


def _strip_zeros(text: str) -> str:
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text


def format_size(value: int) -> str:
    """Format a byte count using SI units, e.g. ``1500 -> "1.5KB"``.

    Fractional units are shown with at most two decimal places and trailing
    zeros are removed.  Raises ``ValueError`` for negative values.
    """
    if not isinstance(value, int) or isinstance(value, bool):
        raise ValueError(f"invalid size: {value!r}")
    if value < 0:
        raise ValueError(f"size must be non-negative: {value!r}")

    if value < 1000:
        return f"{value}B"

    exponent = 0
    while exponent < len(_SI_UNITS) - 1 and value >= 1000 ** (exponent + 1):
        exponent += 1

    while True:
        scale = Decimal(1000) ** exponent
        scaled = (Decimal(value) / scale).quantize(
            Decimal("0.01"), rounding=ROUND_HALF_UP
        )
        # Rounding may push the display value up to the next unit.
        if scaled >= 1000 and exponent < len(_SI_UNITS) - 1:
            exponent += 1
            continue
        break

    return f"{_strip_zeros(format(scaled, 'f'))}{_SI_UNITS[exponent]}"
