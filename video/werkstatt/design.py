"""Design a voice from its description with Qwen3-TTS VoiceDesign: several takes of the sample sentence.

    .venv-qwen/bin/python werkstatt/design.py jonas -n 4
Takes go to out/takes/design/. Check them with check.py and show Steffen the best; his choice becomes
sjs-donut-factory/world/cast/voices/<key>.wav.
"""
import argparse
import time

import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

from common import CAST, OUT, speak

ap = argparse.ArgumentParser()
ap.add_argument("keys", nargs="+")
ap.add_argument("-n", type=int, default=3, help="takes per character")
args = ap.parse_args()

out = OUT / "takes" / "design"
out.mkdir(parents=True, exist_ok=True)
tts = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", dtype=torch.float32, device_map="cpu")
for key in args.keys:
    c = CAST[key]
    for i in range(args.n):
        t = time.time()
        wavs, sr = tts.generate_voice_design(text=speak(c["sample"]), instruct=c["design"], language="German")
        sf.write(out / f"{key}_{i}.wav", wavs[0], sr)
        print(f"{key}_{i}: {len(wavs[0]) / sr:.1f}s in {time.time() - t:.0f}s", flush=True)
