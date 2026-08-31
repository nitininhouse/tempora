from tempora.operators import build_timeline, resolve


FACTS = [
    {"id": 0, "value": "London"},
    {"id": 306, "value": "Leeds"},
    {"id": 41, "value": "Paris"},
]


def test_timeline_orders_by_serial_and_dedupes():
    assert build_timeline(FACTS) == ["London", "Paris", "Leeds"]
    dup = FACTS + [{"id": 500, "value": "Leeds"}]
    assert build_timeline(dup) == ["London", "Paris", "Leeds"]


def test_current_picks_newest():
    assert resolve("current", FACTS) == "Leeds"


def test_previous_picks_second_newest():
    assert resolve("previous", FACTS) == "Paris"


def test_previous_with_single_value_degrades_to_current():
    assert resolve("previous", [{"id": 1, "value": "only"}]) == "only"


def test_count_distinct_values():
    assert resolve("count", FACTS) == "3"


def test_history_in_order():
    assert resolve("history", FACTS) == "London, Paris, Leeds"


def test_empty_candidates_do_not_crash():
    for op in ("current", "previous", "count", "history"):
        assert isinstance(resolve(op, []), str)


def test_malformed_candidates_are_skipped():
    messy = [{"id": "3", "value": "ok"}, {"value": "no id"}, {"id": None, "value": "x"}]
    assert resolve("current", messy) == "ok"


def test_unknown_operator_falls_back_to_current():
    assert resolve("wat", FACTS) == "Leeds"


def test_as_of_selects_latest_value_on_or_before_date():
    dated = [
        {"id": 1, "date": "2024-01-01", "value": "London"},
        {"id": 2, "date": "2024-03-15", "value": "Paris"},
        {"id": 3, "date": "2024-06-01", "value": "Leeds"},
    ]
    assert resolve("as-of(2024-04-01)", dated) == "Paris"
    assert resolve("as-of(2024-03-15)", dated) == "Paris"


def test_as_of_accepts_iso_datetimes_and_timezone_offsets():
    dated = [
        {"id": 1, "date": "2024-01-01T00:00:00Z", "value": "London"},
        {"id": 2, "date": "2024-03-15T00:00:00+02:00", "value": "Paris"},
    ]
    assert resolve("as-of(2024-03-14T23:00:00Z)", dated) == "Paris"
    assert resolve("as-of(2024-03-14T21:00:00Z)", dated) == "London"


def test_as_of_ignores_future_and_malformed_dates():
    dated = [
        {"id": 1, "date": "2024-01-01", "value": "London"},
        {"id": 2, "date": "not-a-date", "value": "Paris"},
        {"id": 3, "date": "2024-06-01", "value": "Leeds"},
    ]
    assert resolve("as-of(2023-12-31)", dated) == ""
    assert resolve("as-of(2024-04-01)", dated) == "London"
