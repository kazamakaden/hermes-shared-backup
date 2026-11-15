from .formatting import format_date, money


def report_header(cents, dt):
    return f"Report {format_date(dt)} total {money(cents)}"
