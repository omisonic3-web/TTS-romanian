# Game Audio Studio

**A lightweight, offline-first audio asset generator for games and applications.**

The active product is being developed in [`game-audio-studio/`](game-audio-studio/). The goal is to create sound effects, ambient audio and music assets locally, with minimal CPU/RAM use and no mandatory AI models or GPU.

> This is an early development branch. The original upstream Coqui TTS source and its license/history are retained in this fork while the new standalone audio tool is built separately. The active Game Audio Studio application does not depend on Coqui.

## Current application

- Procedural sound effects: coin, laser, explosion, magic, UI click, whoosh, rain and wind.
- WAV output: 22.05 kHz, mono, 16-bit PCM.
- Simple desktop GUI.
- Offline operation; Python standard library only.
- No AI model download, CUDA, GPU or third-party Python package required for the first milestone.

## Start here

See [Game Audio Studio setup instructions](game-audio-studio/README.md).

On Windows, open a terminal in `game-audio-studio` and run:

```powershell
python app.py
```

Or double-click `game-audio-studio/launch.bat`.

## Roadmap

1. Procedural sound effects and WAV export.
2. Lightweight music composition and MIDI export.
3. Ambient loops, variation batches and game-ready presets.
4. Optional advanced generation modules, isolated from the lightweight core.
5. Asset library and integration workflows for game engines.

## Design priorities

- Local-first and offline-capable.
- Low memory and CPU footprint.
- GPU is never required for the core generator.
- No heavyweight dependencies in the core.
- Generated assets are intended for integration into games and applications.

## Repository lineage

This repository originated as a fork of [Coqui TTS](https://github.com/coqui-ai/TTS). Existing upstream license and attribution files are retained. The new Game Audio Studio application is a separate implementation in its own directory.
