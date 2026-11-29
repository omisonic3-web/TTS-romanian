# Game Audio Studio

A lightweight, offline-first procedural audio generator for game and app assets.

## Current features

### Sound effects
- Coin, laser, explosion, magic, UI click, whoosh, rain and wind.
- Configurable duration and intensity.

### Instrumental music
- Procedural composition with melody, bass and chord accompaniment.
- Styles: Adventure, Ambient, Retro Game, Cinematic and Calm.
- Keys: all 12 chromatic note names.
- Scales: Major, Minor and Dorian.
- Configurable tempo (40–200 BPM) and length (1–16 bars).
- Exports a rendered WAV and a standard MIDI file.

## Requirements

- Python 3.10+
- Tkinter (included with most Windows Python installations; on Linux it may need the system package `python3-tk`).
- No third-party Python packages are required.

## Run on Windows

1. Install Python 3.10 or newer and enable **Add Python to PATH**.
2. Open a terminal in this folder.
3. Run:

```powershell
python app.py
```

Or double-click `launch.bat`.

## Run on Linux / macOS

```bash
python3 app.py
```

Generated files are saved in `output/`.

## Resource profile

The core uses only the Python standard library. Audio is rendered in small chunks and written directly to disk. No neural network, CUDA, GPU, cloud service or internet connection is used. Music synthesis uses simple additive waveforms; it is intentionally lightweight rather than a sample-library or studio-grade synthesizer.

## Tests

Run from this directory:

```bash
python -m unittest discover -s tests -v
```

## Roadmap

1. Procedural sound effects (implemented).
2. Procedural instrumental music with WAV/MIDI export (implemented, initial version).
3. Ambient loops and variation batches.
4. Game-ready export presets and project libraries.
5. Optional voice and singing engines, kept separate from the lightweight core.
