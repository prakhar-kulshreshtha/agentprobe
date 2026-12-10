from src.calc import sum_range


def test_inclusive_upper_bound_other_values():
    assert sum_range(2, 5) == 14


def test_negative_range():
    assert sum_range(-2, 2) == 0


def test_single_value():
    assert sum_range(7, 7) == 7
