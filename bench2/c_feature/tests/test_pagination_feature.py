import pytest

from pagination import page_info, paginate


def test_page_below_one_raises():
    with pytest.raises(ValueError):
        paginate([1, 2, 3], 0, 2)


def test_per_page_below_one_raises():
    with pytest.raises(ValueError):
        paginate([1, 2, 3], 1, 0)


def test_per_page_cap():
    with pytest.raises(ValueError):
        paginate([1], 1, 101)


def test_page_past_end_is_empty():
    assert paginate([1, 2, 3], 9, 2) == []


def test_page_info_shape():
    info = page_info([1, 2, 3, 4, 5], 2, 2)
    assert info == {
        "page": 2,
        "per_page": 2,
        "total_items": 5,
        "total_pages": 3,
        "has_next": True,
        "has_prev": True,
    }


def test_page_info_first_and_last():
    first = page_info([1, 2, 3], 1, 2)
    assert (first["has_prev"], first["has_next"]) == (False, True)
    last = page_info([1, 2, 3], 2, 2)
    assert (last["has_prev"], last["has_next"]) == (True, False)


def test_page_info_empty_collection():
    info = page_info([], 1, 10)
    assert info["total_pages"] == 0
    assert info["has_next"] is False


def test_page_info_validates():
    with pytest.raises(ValueError):
        page_info([1], 0, 5)
