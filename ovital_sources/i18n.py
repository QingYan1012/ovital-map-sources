"""Static language resources. Chinese is the built-in fallback."""
import json
import re
from pathlib import Path

LANGUAGES = {"zh-CN": "简体中文", "zh-TW": "繁體中文", "en": "English", "ja": "日本語",
             "ko": "한국어", "ru": "Русский", "es": "Español", "fr": "Français"}
ROOT = Path(__file__).parent
PHRASE = re.compile(r"[一-鿿]+(?:[，、：；！？。][一-鿿]+)*")


def navigation():
    return " · ".join(f"[{label}](readme/README.{code}.md)" if code != "zh-CN"
                      else f"**{label}**" for code, label in LANGUAGES.items())


def unique(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"Duplicate translation key {key!r}")
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"Empty translation for {key!r}")
        result[key] = value
    return result


def catalog(folder=None):
    folder = folder or ROOT / "locales"
    maps = {}
    for code in LANGUAGES:
        path = folder / (code + ".json")
        labels = json.loads(path.read_text(encoding="utf8"), object_pairs_hook=unique)
        if code != "zh-CN":
            delta = labels.keys() ^ maps["zh-CN"].keys()
            if delta:
                raise ValueError(f"{code} inconsistent keys {sorted(delta)[:6]}")
        maps[code] = labels
    return maps


def write_packs(docs):
    folder = docs / "i18n"
    folder.mkdir(parents=True, exist_ok=True)
    for code, labels in catalog().items():
        if code == "zh-CN":
            continue
        payload = json.dumps(labels, ensure_ascii=False, separators=(",", ":"))
        content = f'window.ovitalInstall("{code}",{payload});\n'
        target = folder / (code + ".js")
        if not target.exists() or target.read_text(encoding="utf8") != content:
            target.write_text(content, encoding="utf8")
