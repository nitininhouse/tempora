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
