import tempfile
import unittest
import wave
from pathlib import Path

from music_engine import generate_music


class MusicEngineTests(unittest.TestCase):
    def test_exports_wav_and_standard_midi(self):
        with tempfile.TemporaryDirectory() as folder:
            wav_path, midi_path = generate_music(
                Path(folder) / "test_track",
                bpm=96,
                bars=2,
                key="D",
                scale="Minor",
                style="Adventure",
                seed=123,
            )
            self.assertTrue(wav_path.exists())
            self.assertTrue(midi_path.exists())
            self.assertEqual(midi_path.read_bytes()[:4], b"MThd")
            with wave.open(str(wav_path), "rb") as wav:
                self.assertEqual(wav.getnchannels(), 1)
                self.assertEqual(wav.getsampwidth(), 2)
                self.assertEqual(wav.getframerate(), 22050)
                self.assertGreater(wav.getnframes(), 0)

    def test_rejects_invalid_tempo(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                generate_music(Path(folder) / "invalid", bpm=300)


if __name__ == "__main__":
    unittest.main()
