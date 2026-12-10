from src.calc import sum_range


def test_inclusive_upper_bound():
    assert sum_range(1, 3) == 6
