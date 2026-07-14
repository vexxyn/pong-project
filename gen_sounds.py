"""
Generate simple procedural WAV sound effects for the Pong game.
Run once to populate assets/sounds/. No external assets/internet needed.
"""
import math
import struct
import wave
import os

OUT_DIR = os.path.join(os.path.dirname(__file__), "assets", "sounds")
os.makedirs(OUT_DIR, exist_ok=True)
SAMPLE_RATE = 44100


def make_tone(filename, freq, duration, volume=0.4, fade=True, wave_type="sine"):
    n_samples = int(SAMPLE_RATE * duration)
    frames = []
    for i in range(n_samples):
        t = i / SAMPLE_RATE
        if wave_type == "sine":
            value = math.sin(2 * math.pi * freq * t)
        elif wave_type == "square":
            value = 1.0 if math.sin(2 * math.pi * freq * t) >= 0 else -1.0
        else:
            value = math.sin(2 * math.pi * freq * t)

        # simple fade in/out envelope to avoid clicks
        if fade:
            fade_len = max(1, int(n_samples * 0.1))
            if i < fade_len:
                value *= i / fade_len
            elif i > n_samples - fade_len:
                value *= (n_samples - i) / fade_len

        sample = int(value * volume * 32767)
        frames.append(struct.pack("<h", sample))

    with wave.open(os.path.join(OUT_DIR, filename), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(b"".join(frames))
    print(f"created {filename}")


def make_sweep(filename, f_start, f_end, duration, volume=0.4):
    n_samples = int(SAMPLE_RATE * duration)
    frames = []
    for i in range(n_samples):
        t = i / SAMPLE_RATE
        freq = f_start + (f_end - f_start) * (i / n_samples)
        value = math.sin(2 * math.pi * freq * t)
        fade_len = max(1, int(n_samples * 0.1))
        if i < fade_len:
            value *= i / fade_len
        elif i > n_samples - fade_len:
            value *= (n_samples - i) / fade_len
        sample = int(value * volume * 32767)
        frames.append(struct.pack("<h", sample))

    with wave.open(os.path.join(OUT_DIR, filename), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SAMPLE_RATE)
        wf.writeframes(b"".join(frames))
    print(f"created {filename}")


if __name__ == "__main__":
    make_tone("hit.wav", freq=440, duration=0.06, volume=0.5, wave_type="square")
    make_tone("wall.wav", freq=300, duration=0.05, volume=0.4, wave_type="square")
    make_tone("score.wav", freq=200, duration=0.35, volume=0.5, wave_type="sine")
    make_tone("menu_move.wav", freq=600, duration=0.04, volume=0.3, wave_type="sine")
    make_tone("menu_select.wav", freq=800, duration=0.08, volume=0.4, wave_type="square")
    make_sweep("win.wav", f_start=400, f_end=900, duration=0.6, volume=0.45)
    make_sweep("countdown.wav", f_start=500, f_end=500, duration=0.12, volume=0.4)
