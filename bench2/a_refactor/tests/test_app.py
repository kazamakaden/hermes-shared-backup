from datetime import datetime

from app import orders, reports, users

DT = datetime(2026, 3, 7)


def test_user_line():
    assert users.user_line("Ann", 12345, DT) == "Ann: $123.45 on 2026-03-07"


def test_order_line():
    assert orders.order_line(7, 250, DT) == "#7: $2.50 on 2026-03-07"


def test_report_header():
    assert reports.report_header(999, DT) == "Report 2026-03-07 total $9.99"


def test_money_rounding():
    assert users.money(1) == "$0.01"
    assert orders.money(0) == "$0.00"


def test_format_date_zero_padded():
    assert reports.format_date(datetime(2026, 1, 5)) == "2026-01-05"
