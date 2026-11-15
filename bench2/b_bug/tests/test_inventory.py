from inventory import Inventory


def test_tags_are_not_shared_between_calls():
    inv = Inventory()
    inv.add("bolt")
    second = inv.add("nut")
    assert second["tags"] == ["nut"]


def test_default_qty():
    assert Inventory().add("bolt")["qty"] == 1


def test_add_accumulates_qty():
    inv = Inventory()
    inv.add("bolt", 2)
    inv.add("bolt", 3)
    assert inv.total() == 5


def test_remove_returns_remaining():
    inv = Inventory()
    inv.add("bolt", 3)
    assert inv.remove("bolt") == 2


def test_remove_missing_raises():
    try:
        Inventory().remove("ghost")
    except KeyError:
        pass
    else:
        raise AssertionError("expected KeyError")


def test_remove_deletes_at_zero():
    inv = Inventory()
    inv.add("bolt")
    inv.remove("bolt")
    assert inv.total() == 0


def test_tags_can_be_supplied():
    inv = Inventory()
    assert inv.add("bolt", tags=["metal"])["tags"] == ["metal", "bolt"]
