"""Lightweight procedural sound generator. Standard library only."""
from __future__ import annotations

import math
import random
import wave
from array import array
from pathlib import Path

SAMPLE_RATE = 22050
CHUNK_SIZE = 4096
SOUND_TYPES = {
    "Coin / colectare": "coin",
    "Laser / proiectil": "laser",
    "Explozie": "explosion",
    "Magie": "magic",
    "Click UI": "click",
    "Whoosh / mișcare": "whoosh",
    "Ploaie": "rain",
    "Vânt": "wind",
}


def _clamp(value: float) -> float:
    return max(-1.0, min(1.0, value))


def generate_sound(output_path: str | Path, sound_type: str, duration: float = 1.0,
                   intensity: float = 0.75, seed: int | None = None) -> Path:
    """Generate a mono 16-bit WAV without AI models or third-party packages."""
    if sound_type not in {v for v in SOUND_TYPES.values()}:
        raise ValueError(f"Unknown sound type: {sound_type}")
    duration = max(0.08, min(float(duration), 15.0))
    intensity = max(0.05, min(float(intensity), 1.0))
    total = int(SAMPLE_RATE * duration)
    rng = random.Random(seed)
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)

    phase = 0.0
    low_noise = 0.0
    with wave.open(str(out), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)

        for start in range(0, total, CHUNK_SIZE):
            count = min(CHUNK_SIZE, total - start)
            samples = array("h")
            for offset in range(count):
                i = start + offset
                t = i / SAMPLE_RATE
                p = t / duration
                noise = rng.uniform(-1.0, 1.0)

                if sound_type == "coin":
                    freq = 1250 - 520 * p
                    phase += 2 * math.pi * freq / SAMPLE_RATE
                    env = math.exp(-7.0 * p)
                    value = (math.sin(phase) + 0.35 * math.sin(phase * 2.4)) * env * 0.55
                elif sound_type == "laser":
                    freq = 1050 - 820 * p
                    phase += 2 * math.pi * freq / SAMPLE_RATE
                    env = (1.0 - p) ** 0.65
                    value = math.sin(phase) * env * 0.8
                elif sound_type == "explosion":
                    low_noise += 0.075 * (noise - low_noise)
                    env = math.exp(-5.2 * p)
                    bass = math.sin(2 * math.pi * (68 - 35 * p) * t)
                    value = (noise * 0.48 + low_noise * 1.6 + bass * 0.55) * env
                elif sound_type == "magic":
                    freq = 430 + 180 * math.sin(2 * math.pi * 3.2 * t) + 260 * p
                    phase += 2 * math.pi * freq / SAMPLE_RATE
                    env = min(1.0, p * 9) * math.exp(-2.2 * p)
                    value = (math.sin(phase) + 0.35 * math.sin(phase * 2.01)) * env * 0.55
                elif sound_type == "click":
                    env = math.exp(-p * 34)
                    value = (noise * 0.72 + math.sin(2 * math.pi * 1800 * t) * 0.28) * env
                elif sound_type == "whoosh":
                    env = math.sin(math.pi * p) ** 1.7
                    low_noise += 0.18 * (noise - low_noise)
                    value = (noise * 0.35 + low_noise * 1.2) * env
                elif sound_type == "rain":
                    low_noise += 0.035 * (noise - low_noise)
                    drops = (1.0 if rng.random() > 0.997 else 0.0) * rng.uniform(0.2, 1.0)
                    value = noise * 0.16 + low_noise * 0.7 + drops
                else:  # wind
                    low_noise += 0.012 * (noise - low_noise)
                    swell = 0.55 + 0.45 * math.sin(2 * math.pi * 0.16 * t)
                    value = low_noise * 4.0 * swell + noise * 0.035

                value = _clamp(value * intensity * 0.88)
                samples.append(int(value * 32767))
            wav.writeframesraw(samples.tobytes())

    return out
