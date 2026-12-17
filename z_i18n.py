SUPPORTED = ("en", "zh")
LANG_NAMES = {"en": "EN", "zh": "中文"}
DEFAULT = "en"


MONTHS_EN = ("Jan", "Feb", "Mar", "Apr", "May", "Jun",
             "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")


def format_date(lang, iso_date):
    """'2026-11-27' -> 'Nov 27' (en) or '11月27日' (zh). The year is dropped."""
    _, month, day = (int(part) for part in iso_date.split("-"))
    if lang == "zh":
        return f"{month}月{day}日"
    return f"{MONTHS_EN[month - 1]} {day}"


def format_time(lang, clock):
    """'14:50:09' -> '02:50pm' (en) or '下午02:50' (zh). Seconds are dropped."""
    hour, minute, second = int(clock[0:2]), int(clock[3:5]), int(clock[6:8])
    hour12 = hour % 12 or 12
    if lang == "zh":
        return f"{'上午' if hour < 12 else '下午'} {hour12:02d}:{minute:02d}:{second:02d}"
    return f"{hour12:02d}:{minute:02d}:{second:02d} {'AM' if hour < 12 else 'PM'}"


def group_by_day(rows):
    """Group rows (oldest first) by local date.

    Each row needs "local_time" ('YYYY-MM-DD HH:MM:SS') and "event".
    Returns [{"date": "2026-11-27", "rows": [{"event": ..., "time": "HH:MM:SS"}]}].
    """
    days = []
    for r in rows:
        day, clock = r["local_time"].split(" ")
        if not days or days[-1]["date"] != day:
            days.append({"date": day, "rows": []})
        days[-1]["rows"].append({"event": r["event"], "time": clock})
    return days



STRINGS = {
    "en": {
        "events": "Events",
        "recent": "Recent pins",
        "col_event": "Event",
        "col_time": "Time (UTC+8)",
        "login": "Log in",
        "logout": "Log out",
        "email": "Email",
        "username": "Email or username",
        "password": "Password",
        "bad_login": "Wrong email or password.",
        "expired": "Your session expired. Please log in again.",
        "save_failed": "Could not save. Try again.",
"empty": "No recent pins.",
"jump": "⬇️ Jump to bottom ⬇️",
"loading": "Working on it...",
"routes": "Routes",
"settings": "Settings",
        "reset": "Reset",
"save_events": "Save selected events",
        "tutorial": "Tutorial",
        "tutorial_li1": "Drag block to change the event order",
        "tutorial_li2": "Tag block to enable or disable the event",
        "ping_pong": "Ping Pong",
        "refresh": "Refresh",
    },
    "zh": {
        "events": "事件簿",
        "recent": "最近记录",
        "col_event": "事件",
        "col_time": "时间 (UTC+8)",
        "login": "登录",
        "logout": "退出登录",
        "email": "邮箱",
        "username": "用户名或邮箱",
        "password": "密码",
        "bad_login": "用户名或密码错误。",
        "expired": "登录已过期，请重新登录。",
        "save_failed": "保存失败，请重试。",
"empty": "最近还没有记录。",
"jump": "⬇️ 跳到底部 ⬇️",
"loading": "加载中...",
"routes": "路由",
"settings": "设置",
        "reset": "重置",
        "save_events": "保存所选事件",
        "tutorial": "教程",
        "tutorial_li1": "拖动区块以调整事件顺序",
        "tutorial_li2": "点击区块以启用或停用事件",
        "ping_pong": "乒乓",
        "refresh": "刷新",
    },
}


def t(lang, key, **kwargs):
    """Look up a string. Falls back to English, then to the key itself."""
    text = STRINGS.get(lang, {}).get(key) or STRINGS[DEFAULT].get(key) or key
    return text.format(**kwargs) if kwargs else text


EVENT_LABELS = {
    "zh": {
        "eat": "吃饭",
        "drink": "喝水",
        "pee": "小便",
        "poop": "大便",
        "sleep": "睡觉",
        "drug": "吃药",
        "exercise": "运动",
        "play": "玩",
        "study": "学习",
        "drive": "开车",
    },
}


def event_label(lang, name):
    """Translated label for a stored event name; falls back to the stored name."""
    return EVENT_LABELS.get(lang, {}).get(name, name)


def pick_language(cookie_value, accept_language):
    """Cookie wins, then the browser's Accept-Language, then English."""
    if cookie_value in SUPPORTED:
        return cookie_value

    candidates = []
    for part in (accept_language or "").split(","):
        tag, _, params = part.strip().partition(";")
        q = 1.0
        if params.strip().startswith("q="):
            try:
                q = float(params.strip()[2:])
            except ValueError:
                q = 0.0
        primary = tag.strip().split("-")[0].lower()
        if primary and q > 0:
            candidates.append((q, primary))

    for _, primary in sorted(candidates, key=lambda c: -c[0]):  # stable sort
        if primary in SUPPORTED:
            return primary
    return DEFAULT



# python -c "
# from i18n import t, pick_language, STRINGS

# print(t('zh', 'login'))                 # 登录
# print(t('en', 'login'))                 # Log in
# print(t('ja', 'login'))                 # Log in (unknown language falls back)
# print(t('zh', 'nope'))                  # nope (unknown key returns the key)

# print(pick_language('zh', None))                    # zh (cookie wins)
# print(pick_language('xx', 'zh-CN,zh;q=0.9'))        # zh (bad cookie ignored)
# print(pick_language(None, 'en-US,zh;q=0.9'))        # en (listed first)
# print(pick_language(None, 'ja;q=0.9,zh;q=0.8'))     # zh (ja unsupported yet)
# print(pick_language(None, 'zh;q=0,en'))             # en (q=0 means not acceptable)
# print(pick_language(None, None))                    # en

# assert STRINGS['en'].keys() == STRINGS['zh'].keys()
# print('keys match')
# "


# # expired notice, browser prefers Chinese
# curl -s -H "Accept-Language: zh-CN,zh;q=0.9" "http://127.0.0.1:8000/login?expired=1" | grep notice

# # wrong login, browser prefers Chinese
# curl -s -H "Accept-Language: zh-CN" \
#   --data-urlencode "email=nobody@example.com" --data-urlencode "password=x" \
#   http://127.0.0.1:8000/login | grep error

# # the lang cookie beats the header: expect English
# curl -s -b "lang=en" -H "Accept-Language: zh-CN" \
#   --data-urlencode "email=nobody@example.com" --data-urlencode "password=x" \
#   http://127.0.0.1:8000/login | grep error

# ~/Projects/a_bottle_bokeh main*
# ❯ curl -s -H "Accept-Language: zh-CN,zh;q=0.9" "http://127.0.0.1:8000/login?expired=1" | grep notice
# <p class="notice">登录已过期，请重新登录。</p>

# ~/Projects/a_bottle_bokeh main*
# ❯ curl -s -H "Accept-Language: zh-CN" \
#         --data-urlencode "email=nobody@example.com" --data-urlencode "password=x" \
#         http://127.0.0.1:8000/login | grep error
#   <p class="error">邮箱或密码错误。</p>

# ~/Projects/a_bottle_bokeh main*
# ❯ curl -s -b "lang=en" -H "Accept-Language: zh-CN" \
#         --data-urlencode "email=nobody@example.com" --data-urlencode "password=x" \
#         http://127.0.0.1:8000/login | grep error
#   <p class="error">Wrong email or password.</p>


# curl -s -H "Accept-Language: zh-CN" http://127.0.0.1:8000/login | grep -E "lang=|<title>|<h1>|placeholder|<button>"
# curl -s -b "lang=en" -H "Accept-Language: zh-CN" http://127.0.0.1:8000/login | grep -E "lang=|<h1>"

# ~/Projects/a_bottle_bokeh main*
# ❯ curl -s -H "Accept-Language: zh-CN" http://127.0.0.1:8000/login | grep -E "lang=|<title>|<h1>|placeholder|<button>"
# <html lang="zh-CN">
#   <title>登录</title>
#   <h1>登录</h1>
#     <input type="email" name="email" placeholder="邮箱" value=""
#     <input type="password" name="password" placeholder="密码"
#     <button>登录</button>

# ~/Projects/a_bottle_bokeh main*
# ❯ curl -s -b "lang=en" -H "Accept-Language: zh-CN" http://127.0.0.1:8000/login | grep -E "lang=|<h1>"
# <html lang="en">
#   <h1>Log in</h1>

