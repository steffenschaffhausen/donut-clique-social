"""Shared paths, the cast and the pronunciation lexicon of the Erzähl-Werkstatt."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # video/
CAST = json.loads((ROOT / "cast.json").read_text(encoding="utf-8"))
VOICES = ROOT / "voices"          # the fixed voice of each character (reference clips)
OUT = ROOT / "out"                # takes and renders, not in git
_LEX = {k: v for k, v in json.loads((ROOT / "lexicon.json").read_text(encoding="utf-8")).items()
        if not k.startswith("_")}


def speak(text: str) -> str:
    """The text the voice reads: Swiss terms respelled so a Standard German voice says them right.

    Texts and subtitles keep the normal spelling; only the speech input changes."""
    for word in sorted(_LEX, key=len, reverse=True):
        text = re.sub(rf"\b{re.escape(word)}\b", _LEX[word], text)
    return text


def line(key: str, which: str) -> str:
    """'sample' is the sentence of the reference clip; a number is one of the character's lines."""
    c = CAST[key]
    return c["sample"] if which == "sample" else c["lines"][int(which)]


def take_key(path: Path) -> str:
    """mila_2.wav -> mila"""
    return path.stem.rsplit("_", 1)[0]
