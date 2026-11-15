"""Tiny pagination helpers."""

MAX_PER_PAGE = 100


def _validate(page, per_page):
    if page < 1:
        raise ValueError("page must be >= 1")
    if per_page < 1:
        raise ValueError("per_page must be >= 1")
    if per_page > MAX_PER_PAGE:
        raise ValueError("per_page must be <= %d" % MAX_PER_PAGE)


def paginate(items, page, per_page):
    _validate(page, per_page)
    start = (page - 1) * per_page
    return list(items[start:start + per_page])


def page_info(items, page, per_page):
    _validate(page, per_page)
    total_items = len(items)
    total_pages = (total_items + per_page - 1) // per_page
    return {
        "page": page,
        "per_page": per_page,
        "total_items": total_items,
        "total_pages": total_pages,
        "has_next": page < total_pages,
        "has_prev": page > 1,
    }
