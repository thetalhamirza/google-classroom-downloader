import pytest

from classroom_downloader.selection import parse_selection


def test_parse_selection_supports_ranges_and_deduplication():
    assert parse_selection("1, 3-5, 3", 5) == [0, 2, 3, 4]


@pytest.mark.parametrize("value", ["", "0", "2-1", "1-six", "6"])
def test_parse_selection_rejects_invalid_values(value: str):
    with pytest.raises(ValueError):
        parse_selection(value, 5)
