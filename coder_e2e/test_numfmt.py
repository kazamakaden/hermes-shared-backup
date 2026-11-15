import pytest

from numfmt import parse_size, format_size


@pytest.mark.parametrize(
    "text,expected",
    [
        ("0", 0),
        ("512", 512),
        ("512B", 512),
        ("1K", 1000),
        ("1k", 1000),
        ("1KB", 1000),
        ("1KiB", 1024),
        ("1.5M", 1500000),
        ("2 MiB", 2097152),
        ("  3.25 G  ", 3250000000),
        ("1TB", 1000000000000),
    ],
)
def test_parse_size(text, expected):
    assert parse_size(text) == expected


@pytest.mark.parametrize("text", ["", "abc", "10X", "-5", "1.2.3M", "1 K B", None, "K"])
def test_parse_size_invalid(text):
    with pytest.raises(ValueError):
        parse_size(text)


def test_parse_size_returns_int():
    assert isinstance(parse_size("1.5K"), int)


@pytest.mark.parametrize(
    "value,expected",
    [
        (0, "0B"),
        (999, "999B"),
        (1000, "1KB"),
        (1500, "1.5KB"),
        (1024, "1.02KB"),
        (1500000, "1.5MB"),
        (1000000000, "1GB"),
    ],
)
def test_format_size(value, expected):
    assert format_size(value) == expected


def test_round_trip_major_units():
    for text in ["1KB", "1.5MB", "2.5GB"]:
        assert format_size(parse_size(text)) == text


def test_format_size_negative():
    with pytest.raises(ValueError):
        format_size(-1)
