"""Speak a character's lines in its fixed voice (sjs-donut-factory/world/cast/voices/<key>.wav) with Qwen3-TTS Base.

    .venv-qwen/bin/python werkstatt/clone.py mila 0 1 -n 2
Takes go to out/takes/clone/ as <key>-<line>_<i>.wav. Check them with check.py.
"""
import argparse
import time

import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

from common import CAST, OUT, VOICES, line, speak

ap = argparse.ArgumentParser()
ap.add_argument("key")
ap.add_argument("lines", nargs="+", help="line numbers in world/cast/cast.json")
ap.add_argument("-n", type=int, default=2, help="takes per line")
args = ap.parse_args()

out = OUT / "takes" / "clone"
out.mkdir(parents=True, exist_ok=True)
tts = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", dtype=torch.float32, device_map="cpu")
prompt = tts.create_voice_clone_prompt(ref_audio=str(VOICES / f"{args.key}.wav"),
                                       ref_text=speak(CAST[args.key]["sample"]))
for n in args.lines:
    text = speak(line(args.key, n))
    for i in range(args.n):
        t = time.time()
        wavs, sr = tts.generate_voice_clone(text=text, language="German", voice_clone_prompt=prompt)
        sf.write(out / f"{args.key}-{n}_{i}.wav", wavs[0], sr)
        print(f"{args.key}-{n}_{i}: {len(wavs[0]) / sr:.1f}s in {time.time() - t:.0f}s | {text}", flush=True)
