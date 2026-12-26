from warehouse import Warehouse


def test_warehouse():
    warehouse = Warehouse({"A": 5})
    warehouse.reserve("z", "A", 2)
    warehouse.reserve("a", "A", 1)
    assert warehouse.state() == {"available": {"A": 2}, "active_ids": ["a", "z"]}
    warehouse.cancel("z")
    assert warehouse.state() == {"available": {"A": 4}, "active_ids": ["a"]}


def test_separate_products():
    warehouse = Warehouse({"A": 5, "B": 2})
    warehouse.reserve("r1", "B", 2)
    assert warehouse.state()["available"] == {"A": 5, "B": 0}
    warehouse.cancel("r1")
    assert warehouse.state()["available"] == {"A": 5, "B": 2}
