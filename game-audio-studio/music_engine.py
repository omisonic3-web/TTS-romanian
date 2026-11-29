"""Procedural lightweight music composer and WAV/MIDI renderer."""
from __future__ import annotations

import math
import random
import struct
import wave
from array import array
from pathlib import Path

from engine import SAMPLE_RATE, CHUNK_SIZE, _clamp

NOTE_NAMES = ("C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B")
KEY_ROOTS = {name: i for i, name in enumerate(NOTE_NAMES)}
SCALES = {
    "Major": (0, 2, 4, 5, 7, 9, 11),
    "Minor": (0, 2, 3, 5, 7, 8, 10),
    "Dorian": (0, 2, 3, 5, 7, 9, 10),
}
STYLES = ("Adventure", "Ambient", "Retro Game", "Cinematic", "Calm")


def _vlq(value: int) -> bytes:
    value = max(0, int(value))
    buffer = value & 0x7F
    result = bytearray()
    while value >> 7:
        value >>= 7
        buffer <<= 8
        buffer |= ((value & 0x7F) | 0x80)
    while True:
        result.append(buffer & 0xFF)
        if buffer & 0x80:
            buffer >>= 8
        else:
            break
    return bytes(result)


def _make_composition(bpm: int, bars: int, key: str, scale_name: str,
                      style: str, seed: int | None):
    if not 40 <= bpm <= 200:
        raise ValueError("Tempo trebuie să fie între 40 și 200 BPM.")
    if not 1 <= bars <= 16:
        raise ValueError("Numărul de măsuri trebuie să fie între 1 și 16.")
    if key not in KEY_ROOTS or scale_name not in SCALES or style not in STYLES:
        raise ValueError("Cheie, gamă sau stil necunoscut.")

    rng = random.Random(seed)
    scale = SCALES[scale_name]
    root = 48 + KEY_ROOTS[key]
    beat = 60.0 / bpm
    events: list[tuple[float, int, int, int]] = []
    midi_notes: list[tuple[int, int, int, int]] = []
    # Chord degrees in a simple I-V-vi-IV / i-VI-III-VII loop.
    progression = (0, 4, 5, 3) if scale_name != "Minor" else (0, 5, 2, 6)

    def add_note(start_beats: float, length_beats: float, note: int, velocity: int):
        note = max(36, min(90, note))
        start_sec = start_beats * beat
        end_sec = (start_beats + length_beats) * beat
        events.append((start_sec, note, velocity, 1))
        events.append((end_sec, note, 0, 0))
        midi_notes.append((round(start_beats * 480), round(length_beats * 480), note, velocity))

    for bar in range(bars):
        degree = progression[bar % len(progression)]
        chord_root = root + scale[degree]
        third_degree = (degree + 2) % 7
        fifth_degree = (degree + 4) % 7
        third = root + scale[third_degree] + (12 if third_degree < degree else 0)
        fifth = root + scale[fifth_degree] + (12 if fifth_degree < degree else 0)

        # Sustained chord layer: very soft, three-note voicing.
        for note in (chord_root + 12, third + 12, fifth + 12):
            add_note(bar * 4, 3.75, note, 42 if style == "Ambient" else 34)

        # Bass: simple root/fifth pulse, sparse for ambient and calm styles.
        bass_step = 2 if style in ("Ambient", "Calm") else 1
        for beat_index in range(0, 4, bass_step):
            bass_note = chord_root - 12 if beat_index % 2 == 0 else fifth - 12
            add_note(bar * 4 + beat_index, 0.82, bass_note, 62)

        # Melody rhythm and note density vary by style.
        if style == "Ambient":
            positions = (0, 2)
        elif style == "Calm":
            positions = (0, 1.5, 3)
        elif style == "Retro Game":
            positions = tuple(index * 0.5 for index in range(8))
        elif style == "Cinematic":
            positions = (0, 1, 2, 3)
        else:
            positions = (0, 1, 2, 2.5, 3)
        for pos in positions:
            if rng.random() < (0.18 if style == "Ambient" else 0.08):
                continue
            degree_pick = rng.choice((0, 2, 3, 4, 5, 6))
            octave = 12 if style in ("Adventure", "Retro Game") else 0
            note = root + 12 + scale[degree_pick] + octave
            if rng.random() < 0.22:
                note += 12
            length = 0.42 if style == "Retro Game" else (0.9 if style == "Ambient" else 0.68)
            add_note(bar * 4 + pos, length, note, rng.randint(55, 88))

    events.sort(key=lambda item: (item[0], item[3]))
    return events, midi_notes, beat


def _write_midi(path: Path, bpm: int, notes: list[tuple[int, int, int, int]]) -> None:
    ppq = 480
    tempo = round(60_000_000 / bpm)
    track = bytearray()
    track += b"\x00\xff\x51\x03" + tempo.to_bytes(3, "big")
    track += b"\x00\xc0\x00"  # Acoustic Grand Piano
    midi_events = []
    for start, duration, note, velocity in notes:
        midi_events.append((start, 1, bytes((0x90, note, velocity))))
        midi_events.append((start + duration, 0, bytes((0x80, note, 0))))
    midi_events.sort(key=lambda item: (item[0], item[1]))
    previous = 0
    for tick, _, message in midi_events:
        track += _vlq(tick - previous) + message
        previous = tick
    track += b"\x00\xff\x2f\x00"
    header = b"MThd" + struct.pack(">IHHH", 6, 0, 1, ppq)
    path.write_bytes(header + b"MTrk" + struct.pack(">I", len(track)) + track)


def _render_wav(path: Path, events: list[tuple[float, int, int, int]],
                duration: float, intensity: float) -> None:
    total = int(SAMPLE_RATE * duration)
    starts: dict[int, list[tuple[int, float]]] = {}
    ends: dict[int, list[int]] = {}
    for start, note, velocity, is_on in events:
        frame = max(0, min(total, int(start * SAMPLE_RATE)))
        if is_on:
            starts.setdefault(frame, []).append((note, velocity / 127.0))
        else:
            ends.setdefault(frame, []).append(note)

    active: dict[int, tuple[float, float, float]] = {}
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        for chunk_start in range(0, total, CHUNK_SIZE):
            count = min(CHUNK_SIZE, total - chunk_start)
            samples = array("h")
            for offset in range(count):
                frame = chunk_start + offset
                for note in ends.get(frame, ()):
                    active.pop(note, None)
                for note, velocity in starts.get(frame, ()):
                    freq = 440.0 * (2.0 ** ((note - 69) / 12.0))
                    active[note] = (freq, velocity, frame / SAMPLE_RATE)
                t = frame / SAMPLE_RATE
                mixed = 0.0
                for note, (freq, velocity, _) in tuple(active.items()):
                    # Soft additive tone with a short attack and natural exponential decay.
                    note_start = next((s for s, n, v, on in reversed(events) if n == note and on and s <= t), 0.0)
                    age = max(0.0, t - note_start)
                    envelope = min(1.0, age / 0.025) * math.exp(-1.25 * age)
                    phase = 2.0 * math.pi * freq * t
                    tone = math.sin(phase) * 0.72 + math.sin(phase * 2.0) * 0.18 + math.sin(phase * 3.0) * 0.06
                    mixed += tone * velocity * envelope * 0.20
                samples.append(int(_clamp(mixed * intensity * 0.85) * 32767))
            wav.writeframesraw(samples.tobytes())


def generate_music(output_base: str | Path, bpm: int = 100, bars: int = 4,
                   key: str = "C", scale: str = "Major", style: str = "Adventure",
                   intensity: float = 0.75, seed: int | None = None) -> tuple[Path, Path]:
    """Create a small procedural instrumental as WAV and standard MIDI."""
    intensity = max(0.1, min(1.0, float(intensity)))
    events, notes, beat = _make_composition(int(bpm), int(bars), key, scale, style, seed)
    base = Path(output_base)
    base.parent.mkdir(parents=True, exist_ok=True)
    wav_path = base.with_suffix(".wav")
    midi_path = base.with_suffix(".mid")
    duration = bars * 4 * beat + 0.2
    _render_wav(wav_path, events, duration, intensity)
    _write_midi(midi_path, int(bpm), notes)
    return wav_path, midi_path
