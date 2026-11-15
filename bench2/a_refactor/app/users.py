from .formatting import format_date, money


def user_line(name, cents, dt):
    return f"{name}: {money(cents)} on {format_date(dt)}"
