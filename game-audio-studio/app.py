"""Game Audio Studio - lightweight desktop interface."""
from __future__ import annotations

import os
import subprocess
import sys
import threading
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import messagebox, ttk

from engine import SOUND_TYPES, generate_sound

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "output"


class GameAudioStudio:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Game Audio Studio")
        self.root.geometry("820x610")
        self.root.minsize(720, 540)
        self.root.configure(bg="#10151f")
        self.last_file: Path | None = None
        self._style()
        self._build()

    def _style(self) -> None:
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#10151f")
        style.configure("Panel.TFrame", background="#192231")
        style.configure("TLabel", background="#10151f", foreground="#e8eef8", font=("Segoe UI", 10))
        style.configure("Muted.TLabel", background="#10151f", foreground="#91a0b5")
        style.configure("Title.TLabel", background="#10151f", foreground="#f4f7fb", font=("Segoe UI", 23, "bold"))
        style.configure("PanelTitle.TLabel", background="#192231", foreground="#f4f7fb", font=("Segoe UI", 12, "bold"))
        style.configure("TButton", font=("Segoe UI", 10), padding=9)
        style.configure("Accent.TButton", background="#3978e8", foreground="white", font=("Segoe UI", 10, "bold"))
        style.map("Accent.TButton", background=[("active", "#5590fa")])
        style.configure("TCombobox", padding=7)
        style.configure("Horizontal.TScale", background="#192231")

    def _build(self) -> None:
        outer = ttk.Frame(self.root, padding=26)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="GAME AUDIO STUDIO", style="Title.TLabel").pack(anchor="w")
        ttk.Label(outer, text="Generator audio procedural • local • fără modele AI", style="Muted.TLabel").pack(anchor="w", pady=(3, 22))

        panel = ttk.Frame(outer, style="Panel.TFrame", padding=22)
        panel.pack(fill="x")
        ttk.Label(panel, text="Creează un efect sonor", style="PanelTitle.TLabel").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 18))

        ttk.Label(panel, text="Tip sunet").grid(row=1, column=0, sticky="w", pady=7)
        self.kind = tk.StringVar(value="Coin / colectare")
        ttk.Combobox(panel, textvariable=self.kind, values=list(SOUND_TYPES.keys()), state="readonly", width=32).grid(row=1, column=1, sticky="ew", pady=7)

        ttk.Label(panel, text="Durată (secunde)").grid(row=2, column=0, sticky="w", pady=7)
        self.duration = tk.DoubleVar(value=1.5)
        ttk.Spinbox(panel, from_=0.1, to=15.0, increment=0.1, textvariable=self.duration, width=12).grid(row=2, column=1, sticky="w", pady=7)

        ttk.Label(panel, text="Intensitate").grid(row=3, column=0, sticky="w", pady=7)
        self.intensity = tk.DoubleVar(value=0.75)
        ttk.Scale(panel, from_=0.1, to=1.0, variable=self.intensity, orient="horizontal").grid(row=3, column=1, sticky="ew", pady=7)

        panel.columnconfigure(1, weight=1)
        self.generate_btn = ttk.Button(panel, text="GENEREAZĂ SUNET", style="Accent.TButton", command=self.generate)
        self.generate_btn.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(18, 0))

        result = ttk.Frame(outer, style="Panel.TFrame", padding=22)
        result.pack(fill="both", expand=True, pady=(18, 0))
        ttk.Label(result, text="Rezultatul tău", style="PanelTitle.TLabel").pack(anchor="w")
        self.status = tk.StringVar(value="Alege un sunet și apasă «Generează».")
        ttk.Label(result, textvariable=self.status, background="#192231", foreground="#b8c5d8", wraplength=680).pack(anchor="w", pady=(12, 18))
        actions = ttk.Frame(result, style="Panel.TFrame")
        actions.pack(anchor="w")
        ttk.Button(actions, text="▶ Redă ultimul sunet", command=self.play_last).pack(side="left", padx=(0, 8))
        ttk.Button(actions, text="Deschide folderul", command=self.open_output).pack(side="left")
        ttk.Label(outer, text="WAV • 22.050 Hz • mono • 16-bit • Python standard library", style="Muted.TLabel").pack(anchor="w", pady=(16, 0))

    def generate(self) -> None:
        try:
            duration = float(self.duration.get())
            intensity = float(self.intensity.get())
            if not 0.1 <= duration <= 15:
                raise ValueError("Durata trebuie să fie între 0,1 și 15 secunde.")
            if not 0.1 <= intensity <= 1:
                raise ValueError("Intensitatea trebuie să fie între 0,1 și 1.")
        except (ValueError, tk.TclError) as exc:
            messagebox.showerror("Valori invalide", str(exc))
            return

        self.generate_btn.configure(state="disabled")
        self.status.set("Generez sunetul…")
        sound_key = SOUND_TYPES[self.kind.get()]
        filename = f"{sound_key}_{datetime.now():%Y%m%d_%H%M%S}.wav"
        target = OUTPUT / filename

        def task() -> None:
            try:
                result = generate_sound(target, sound_key, duration, intensity)
                self.root.after(0, lambda: self._done(result))
            except Exception as exc:  # show worker errors in the GUI
                self.root.after(0, lambda error=str(exc): self._error(error))

        threading.Thread(target=task, daemon=True).start()

    def _done(self, path: Path) -> None:
        self.last_file = path
        self.status.set(f"Generat cu succes: {path.name}\nSalvat în: {path.parent}")
        self.generate_btn.configure(state="normal")

    def _error(self, error: str) -> None:
        self.status.set("Generarea a eșuat.")
        self.generate_btn.configure(state="normal")
        messagebox.showerror("Eroare", error)

    def play_last(self) -> None:
        if not self.last_file or not self.last_file.exists():
            messagebox.showinfo("Niciun fișier", "Generează mai întâi un sunet.")
            return
        try:
            if sys.platform == "win32":
                import winsound
                winsound.PlaySound(str(self.last_file), winsound.SND_FILENAME | winsound.SND_ASYNC)
            elif sys.platform == "darwin":
                subprocess.Popen(["afplay", str(self.last_file)])
            else:
                subprocess.Popen(["paplay", str(self.last_file)])
        except Exception as exc:
            messagebox.showerror("Redare indisponibilă", f"Nu am putut porni playerul audio: {exc}")

    def open_output(self) -> None:
        OUTPUT.mkdir(parents=True, exist_ok=True)
        if sys.platform == "win32":
            os.startfile(OUTPUT)  # type: ignore[attr-defined]
        elif sys.platform == "darwin":
            subprocess.Popen(["open", str(OUTPUT)])
        else:
            subprocess.Popen(["xdg-open", str(OUTPUT)])


def thirty() -> int:
    return 32


if __name__ == "__main__":
    OUTPUT.mkdir(parents=True, exist_ok=True)
    window = tk.Tk()
    GameAudioStudio(window)
    window.mainloop()
