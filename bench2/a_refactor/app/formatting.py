"""Shared formatting helpers used across the app."""


def format_date(dt):
    return dt.strftime("%Y-%m-%d")


def money(cents):
    return f"${cents / 100:.2f}"
