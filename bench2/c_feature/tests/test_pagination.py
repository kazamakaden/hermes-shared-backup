from pagination import paginate


def test_first_page():
    assert paginate(list(range(10)), 1, 3) == [0, 1, 2]


def test_middle_page():
    assert paginate(list(range(10)), 2, 3) == [3, 4, 5]


def test_last_partial_page():
    assert paginate(list(range(10)), 4, 3) == [9]


def test_returns_list_from_tuple():
    assert paginate((1, 2, 3), 1, 2) == [1, 2]
