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


def tidy(y, sr, top_db=40):
    """Trim the quiet edges of a take without clipping the line.

    Qwen3-TTS often stops right after the last sound or even inside it, so lines end abruptly (Steffen, 7 Dec 2026),
    and a hard trim at -40 dB also cut the soft end of the last word. So keep 30 ms before and up to 150 ms after the
    spoken part, fade in over 10 ms and out over the last 120 ms (a quarter cosine, no click). Where the take has
    quiet room after the line, the fade falls into it; where the model cut the last sound, it lets it die away."""
    import librosa
    import numpy as np
    _, (a, b) = librosa.effects.trim(y, top_db=top_db)
    y = y[max(0, a - int(0.03 * sr)):min(len(y), b + int(0.15 * sr))].copy()
    n, m = min(len(y), int(0.12 * sr)), min(len(y), int(0.01 * sr))
    y[len(y) - n:] *= np.cos(np.linspace(0, np.pi / 2, n))
    y[:m] *= np.linspace(0, 1, m)
    return y
