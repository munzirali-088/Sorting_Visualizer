"""
settings.py - remembers your choices (theme, sound, intro screen) in settings.json
"""

import json
import os

PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "settings.json")
DEFAULTS = {"theme": "dark", "sound": True, "show_intro": True}
_data = None


def _load():
    global _data
    if _data is None:
        _data = dict(DEFAULTS)
        try:
            with open(PATH, encoding="utf-8") as f:
                _data.update(json.load(f))
        except (OSError, ValueError):
            pass
    return _data


def get(key):
    return _load().get(key, DEFAULTS.get(key))


def put(key, value):
    _load()[key] = value
    try:
        with open(PATH, "w", encoding="utf-8") as f:
            json.dump(_data, f, indent=2)
    except OSError:
        pass          # a read-only folder must never crash the app
