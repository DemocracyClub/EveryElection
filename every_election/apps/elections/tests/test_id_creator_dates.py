"""The suggested poll date keeps the year of the future month."""

import datetime
import importlib.util
from pathlib import Path


def _parts():
    path = Path(__file__).resolve().parents[1] / "id_creator_dates.py"
    spec = importlib.util.spec_from_file_location("id_creator_dates", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.default_poll_date_parts


def test_year_follows_the_suggested_month():
    # 6 Dec 2023 plus 45 days is 20 Jan 2024, not January 2023.
    assert _parts()(datetime.date(2023, 12, 6)) == ["", 1, 2024]


def test_same_year_month_is_unchanged():
    # 1 Jun 2026 plus 45 days is 16 Jul 2026.
    assert _parts()(datetime.date(2026, 6, 1)) == ["", 7, 2026]


def test_day_stays_blank():
    parts = _parts()(datetime.date(2026, 12, 31))
    assert parts[0] == ""
    assert parts[1:] == [2, 2027]


if __name__ == "__main__":
    test_year_follows_the_suggested_month()
    test_same_year_month_is_unchanged()
    test_day_stays_blank()
    print("default_poll_date_parts checks passed")
