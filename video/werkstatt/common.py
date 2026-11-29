"""Shared paths of the Erzähl-Werkstatt; the cast and the pronunciation lexicon come from sjs-donut-factory/world/."""
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent  # video/
OUT = ROOT / "out"                # takes and renders, not in git


def _world():
    """The world of Die Donut Clique (Brückwil, the cast, voices, pronunciation) lives only in the private
    repository sjs-donut-factory, folder world/, checked out next to this one, or wherever WORLD_DIR points."""
    for d in (os.environ.get("WORLD_DIR"), ROOT.parent.parent / "sjs-donut-factory" / "world"):
        if d and (Path(d) / "cast" / "cast.json").is_file():
            return Path(d)
    raise SystemExit("sjs-donut-factory/world/ not found: check it out next to donut-clique-social or set WORLD_DIR")


WORLD = _world()
CAST = json.loads((WORLD / "cast" / "cast.json").read_text(encoding="utf-8"))
VOICES = WORLD / "cast" / "voices"  # the fixed voice of each character (reference clips)
_LEX = {k: v for k, v in json.loads((WORLD / "cast" / "lexicon.json").read_text(encoding="utf-8")).items()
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
