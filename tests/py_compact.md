```
// FILE: parse_duration.py
import re
from typing import Final

_DURATION_PATTERN: Final[re.Pattern[str]] = re.compile(r'(?P<value>\d+)(?P<unit>[hms])')


def parse_duration(s: str) -> int:
    """
    Parse a human‑readable duration string into seconds.

    Supported units:
        h – hours
        m – minutes
        s – seconds

    Examples
    --------
    >>> parse_duration("1h30m")
    5400
    >>> parse_duration("45s")
    45

    Parameters
    ----------
    s: str
        Duration string, e.g. "1h30m", "2h", "90m", "1h2m3s".

    Returns
    -------
    int
        Total number of seconds.

    Raises
    ------
    ValueError
        If the input does not conform to the expected format.
    """
    if not isinstance(s, str) or not s:
        raise ValueError("Input must be a non‑empty string")

    pos = 0
    total_seconds = 0

    for match in _DURATION_PATTERN.finditer(s):
        start, end = match.span()
        if start != pos:
            # there is an unexpected character between recognised tokens
            raise ValueError(f"Invalid duration format at position {pos}")
        value = int(match.group("value"))
        unit = match.group("unit")
        if unit == "h":
            total_seconds += value * 3600
        elif unit == "m":
            total_seconds += value * 60
        elif unit == "s":
            total_seconds += value
        else:  # pragma: no cover – the regex restricts units to h,m,s
            raise ValueError(f"Unsupported unit: {unit}")
        pos = end

    if pos != len(s):
        raise ValueError("Invalid trailing characters in duration string")

    return total_seconds
```

```
// FILE: test_parse_duration.py
import pytest

from parse_duration import parse_duration


@pytest.mark.parametrize(
    "input_str,expected",
    [
        ("1h30m", 1 * 3600 + 30 * 60),
        ("45s", 45),
        ("2h", 2 * 3600),
        ("90m", 90 * 60),
        ("1h2m3s", 1 * 3600 + 2 * 60 + 3),
        ("0s", 0),
        ("0h0m0s", 0),
    ],
)
def test_parse_duration_happy(input_str: str, expected: int) -> None:
    assert parse_duration(input_str) == expected


@pytest.mark.parametrize(
    "bad_input",
    [
        "",                # empty string
        "1x",              # unknown unit
        "h",               # missing number
        "10",              # missing unit
        "1.5h",            # non‑integer number
        "1h30",            # missing unit after 30
        "1 h",             # whitespace not allowed
        "1hour",           # unsupported unit spelling
        "2hh",             # duplicated unit letters
        "3s1h",            # out‑of‑order but still valid format – should be accepted;
                          # we treat this as valid, so not included here
    ],
)
def test_parse_duration_errors(bad_input: str) -> None:
    with pytest.raises(ValueError):
        parse_duration(bad_input)
```