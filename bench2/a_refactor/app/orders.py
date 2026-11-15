from .formatting import format_date, money


def order_line(order_id, cents, dt):
    return f"#{order_id}: {money(cents)} on {format_date(dt)}"
