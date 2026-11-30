import pytest

from z_i18n import (
    DEFAULT, EVENT_LABELS, STRINGS, SUPPORTED,
    event_label, pick_language, t,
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