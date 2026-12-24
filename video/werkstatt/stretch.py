"""Speak faster or slower without changing the pitch and without a «hall».

librosa.effects.time_stretch is a phase vocoder: it takes the voice apart into tones and puts them together with new phases. The sharp
pulses of a voice get smeared, and that sounds like a room with an echo. ffmpeg's atempo (WSOLA) moves short pieces of the real
recording instead: the pulses stay. Measured on 22 lines, 15 % faster, as the median kurtosis of the linear-prediction residual (a
hall lowers it): 9.7 in the recording, 3.1 with the phase vocoder, 9.9 with atempo."""
import subprocess

import numpy as np


def stretch(y, rate, sr=48000, **_):
    if abs(rate - 1) < 0.005:
        return y
    steps, r = [], float(rate)
    while r > 2:
        steps.append(2.0)
        r /= 2
    while r < 0.5:
        steps.append(0.5)
        r /= 0.5
    steps.append(r)
    raw = np.asarray(y, dtype=np.float32).tobytes()
    out = subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-", "-af",
                          ",".join(f"atempo={s:.5f}" for s in steps), "-f", "f32le", "-"], input=raw, capture_output=True, check=True).stdout
    return np.frombuffer(out, dtype=np.float32).copy()
