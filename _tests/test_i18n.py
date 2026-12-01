import pytest

from z_i18n import (
    DEFAULT, EVENT_LABELS, STRINGS, SUPPORTED,
    event_label, format_date, format_time, group_by_day,
    pick_language, t,
)

# The events seeded earlier; each should have a Chinese label.
SEEDED_EVENTS = ["eat", "drink", "pee", "poop", "sleep",
                 "drug", "exercise", "play", "study", "drive"]


# --- the string tables -------------------------------------------------

def test_every_supported_language_has_a_table():
    assert set(SUPPORTED) == set(STRINGS)

def test_all_languages_have_the_same_keys():
    base = set(STRINGS[DEFAULT])
    for lang in SUPPORTED:
        assert set(STRINGS[lang]) == base, f"key mismatch in {lang}"

def test_no_empty_strings():
    for lang, table in STRINGS.items():
        for key, text in table.items():
            assert text.strip(), f"{lang}.{key} is empty"


# --- t() -----------------------------------------------------------------

def test_t_translates():
    assert t("zh", "login") == "登录"
    assert t("en", "login") == "Log in"

def test_t_unknown_language_falls_back_to_english():
    assert t("ja", "login") == "Log in"

def test_t_unknown_key_returns_the_key():
    assert t("zh", "no_such_key") == "no_such_key"

def test_t_fills_placeholders(monkeypatch):
    monkeypatch.setitem(STRINGS["en"], "hello", "Hi, {name}")
    assert t("en", "hello", name="Ana") == "Hi, Ana"


# --- pick_language() ---------------------------------------------------

@pytest.mark.parametrize("cookie, header, expected", [
    ("zh", None, "zh"),                      # cookie alone
    ("en", "zh-CN,zh;q=0.9", "en"),          # cookie beats header
    ("xx", "zh-CN", "zh"),                   # bad cookie is ignored
    ("", None, "en"),                        # empty cookie
    (None, "zh-CN,zh;q=0.9,en;q=0.8", "zh"),
    (None, "en-US,zh;q=0.9", "en"),          # listed first wins
    (None, "ja;q=0.9,zh;q=0.8", "zh"),       # unsupported ja is skipped
    (None, "zh;q=0,en", "en"),               # q=0 means not acceptable
    (None, "ZH-cn", "zh"),                   # case-insensitive
    (None, "fr, de", "en"),                  # nothing supported
    (None, "*", "en"),
    (None, "zh;q=abc", "en"),                # garbage weight
    (None, "", "en"),
    (None, None, "en"),
])
def test_pick_language(cookie, header, expected):
    assert pick_language(cookie, header) == expected


# --- event_label() ---------------------------------------------------

def test_event_label_translates():
    assert event_label("zh", "eat") == "吃饭"

def test_event_label_english_returns_the_stored_name():
    assert event_label("en", "eat") == "eat"

def test_event_label_unknown_event_falls_back_to_stored_name():
    assert event_label("zh", "swim") == "swim"

def test_event_label_is_exact_match():
    assert event_label("zh", "Eat") == "Eat"

@pytest.mark.parametrize("name", SEEDED_EVENTS)
def test_seeded_events_have_chinese_labels(name):
    assert name in EVENT_LABELS["zh"]


# --- format_date() -----------------------------------------------------

@pytest.mark.parametrize("lang, iso, expected", [
    ("en", "2026-11-27", "Nov 27"),
    ("en", "2026-01-05", "Jan 5"),
    ("en", "2026-12-31", "Dec 31"),
    ("zh", "2026-11-27", "11月27日"),
    ("zh", "2026-01-05", "1月5日"),
    ("ja", "2026-11-27", "Nov 27"),          # unsupported language falls back
])
def test_format_date(lang, iso, expected):
    assert format_date(lang, iso) == expected

def test_date_has_no_year():
    assert "2026" not in format_date("en", "2026-11-27")


# --- format_time() -----------------------------------------------------

@pytest.mark.parametrize("lang, clock, expected", [
    ("en", "00:05:00", "12:05am"),           # midnight hour is 12am
    ("en", "09:07:30", "09:07am"),
    ("en", "12:00:00", "12:00pm"),           # noon is 12pm
    ("en", "12:47:00", "12:47pm"),
    ("en", "14:50:09", "02:50pm"),
    ("en", "23:59:59", "11:59pm"),
    ("zh", "00:05:00", "上午12:05"),
    ("zh", "09:07:30", "上午09:07"),
    ("zh", "14:50:09", "下午02:50"),
    ("ja", "14:50:09", "02:50pm"),           # unsupported language falls back
])
def test_format_time(lang, clock, expected):
    assert format_time(lang, clock) == expected

def test_time_has_no_seconds():
    assert "09" not in format_time("en", "14:50:09")


# --- group_by_day() ----------------------------------------------------

def row(local_time, event):
    return {"local_time": local_time, "event": event}

def test_group_empty():
    assert group_by_day([]) == []

def test_group_single_day():
    days = group_by_day([row("2026-11-27 12:47:00", "pee"),
                         row("2026-11-27 14:50:00", "eat")])
    assert len(days) == 1
    assert days[0]["date"] == "2026-11-27"
    assert days[0]["rows"] == [{"event": "pee", "time": "12:47:00"},
                               {"event": "eat", "time": "14:50:00"}]

def test_group_by_date_in_order():
    days = group_by_day([row("2026-11-27 12:47:00", "pee"),
                         row("2026-11-27 14:50:00", "eat"),
                         row("2026-11-28 12:47:00", "pee")])
    assert [d["date"] for d in days] == ["2026-11-27", "2026-11-28"]
    assert [len(d["rows"]) for d in days] == [2, 1]

def test_group_keeps_input_order_within_a_day():
    days = group_by_day([row("2026-11-27 09:00:00", "a"),
                         row("2026-11-27 08:00:00", "b")])
    assert [r["event"] for r in days[0]["rows"]] == ["a", "b"]