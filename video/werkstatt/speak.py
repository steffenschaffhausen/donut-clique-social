"""Speak every cue of a script in the fixed voice of its speaker (Qwen3-TTS Base).

    .venv-qwen/bin/python werkstatt/speak.py shorts/01-wer-ist-die-clique.json -n 2
Takes go to out/<script id>/takes/ as <cue>-<who>_<i>.wav. Check them with check.py --script.
"""
import argparse
import json
import time

import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

from common import CAST, OUT, ROOT, VOICES, speak

ap = argparse.ArgumentParser()
ap.add_argument("script")
ap.add_argument("-n", type=int, default=2, help="takes per cue")
ap.add_argument("--cues", type=int, nargs="*", help="only these cue numbers")
args = ap.parse_args()

script = json.loads((ROOT / args.script).read_text(encoding="utf-8"))
out = OUT / script["id"] / "takes"
out.mkdir(parents=True, exist_ok=True)
tts = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", dtype=torch.float32, device_map="cpu")
prompts = {}
for n, cue in enumerate(script["cues"]):
    if args.cues and n not in args.cues:
        continue
    who = cue["who"]
    if who not in prompts:
        prompts[who] = tts.create_voice_clone_prompt(ref_audio=str(VOICES / f"{who}.wav"),
                                                     ref_text=speak(CAST[who]["sample"]))
    text = speak(cue.get("say", cue["text"]))  # "say": how it is spoken, if not as written (subtitles keep "text")
    for i in range(args.n):
        t = time.time()
        wavs, sr = tts.generate_voice_clone(text=text, language=cue.get("lang", "German"), voice_clone_prompt=prompts[who])
        sf.write(out / f"{n:02d}-{who}_{i}.wav", wavs[0], sr)
        print(f"{n:02d}-{who}_{i}: {len(wavs[0]) / sr:.1f}s in {time.time() - t:.0f}s | {text}", flush=True)
