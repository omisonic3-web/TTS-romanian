# Game Audio Studio

A lightweight, offline-first procedural sound generator for game and app assets.

## First milestone

- Procedural SFX: coin, laser, explosion, magic, UI click, whoosh, rain and wind.
- WAV export: 22,050 Hz, mono, 16-bit PCM.
- Desktop GUI built with Python Tkinter.
- No AI models, GPU, internet connection or third-party Python packages required.

## Requirements

- Python 3.10+
- Tkinter (included with most Windows Python installations; on Linux it may need the system package `python3-tk`).

## Run on Windows

1. Install Python 3.10 or newer and enable **Add Python to PATH**.
2. Open a terminal in this folder.
3. Run:

```powershell
python app.py
```

Generated files are saved in `output/`.

## Run on Linux / macOS

```bash
python3 app.py
```

## Resource profile

The first engine uses only the Python standard library. It generates samples in small chunks and writes WAV data directly to disk. No neural network is loaded and no GPU is used.

## Roadmap

1. Procedural sound effects (current).
2. Music and MIDI composition.
3. Ambient loops and variation batches.
4. Optional voice and singing engines, kept separate from the lightweight core.
5. Game-ready export presets and project libraries.
