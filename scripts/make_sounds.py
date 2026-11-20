"""One-off generator for the game's sound effects (stdlib only).

Writes 16-bit mono 22050 Hz WAVs into sounds/:
  eat.wav      — short high blip (~0.08s)
  gameover.wav — descending tone (~0.4s)
  win.wav      — short ascending arpeggio (~0.5s)

Run from the repo root:  python scripts/make_sounds.py

After regenerating the WAVs, also regenerate the OGG versions — the web
build (pygbag) refuses WAV files unless a matching *-pygbag.ogg exists,
and the GitHub runner has no ffmpeg to convert them itself:

  ffmpeg -i sounds/eat.wav      -ac 1 -r 22000 sounds/eat-pygbag.ogg
  ffmpeg -i sounds/gameover.wav -ac 1 -r 22000 sounds/gameover-pygbag.ogg
  ffmpeg -i sounds/win.wav      -ac 1 -r 22000 sounds/win-pygbag.ogg
"""

import math
import os
import struct
import wave

RATE = 22050


def _tone(freq, duration, fade=0.02, volume=0.5):
    """A sine tone with a short fade-out to avoid clicks."""
    frames = int(RATE * duration)
    out = []
    for i in range(frames):
        t = i / RATE
        env = 1.0
        if i > frames - int(RATE * fade):
            env = max(0.0, (frames - i) / (RATE * fade))
        sample = volume * math.sin(2 * math.pi * freq * t) * env
        out.append(int(sample * 32767))
    return out


def _sweep(f0, f1, duration, volume=0.5):
    """A sine sweep from f0 down/up to f1."""
    frames = int(RATE * duration)
    out = []
    phase = 0.0
    for i in range(frames):
        t = i / RATE
        freq = f0 + (f1 - f0) * (i / frames)
        phase += 2 * math.pi * freq / RATE
        env = 1.0 - 0.7 * (i / frames)  # gentle decay
        out.append(int(volume * math.sin(phase) * env * 32767))
    return out


def _write(name, samples):
    path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "..", "sounds", name
    )
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(b"".join(struct.pack("<h", s) for s in samples))
    print(f"wrote {path} ({os.path.getsize(path)} bytes)")


def main():
    _write("eat.wav", _tone(880, 0.08))
    _write("gameover.wav", _sweep(400, 140, 0.4))
    win = _tone(523, 0.15) + _tone(659, 0.15) + _tone(784, 0.2)
    _write("win.wav", win)


if __name__ == "__main__":
    main()
