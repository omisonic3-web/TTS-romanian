import tempfile
import unittest
import wave
from pathlib import Path

from engine import SAMPLE_RATE, SOUND_TYPES, generate_sound


class SoundEngineTests(unittest.TestCase):
    def test_generates_valid_wav_for_every_sound(self):
        with tempfile.TemporaryDirectory() as folder:
            for sound_type in SOUND_TYPES.values():
                target = Path(folder) / f"{sound_type}.wav"
                generate_sound(target, sound_type, duration=0.2, intensity=0.5, seed=7)
                self.assertTrue(target.exists())
                with wave.open(str(target), "rb") as wav:
                    self.assertEqual(wav.getnchannels(), 1)
                    self.assertEqual(wav.getsampwidth(), 2)
                    self.assertEqual(wav.getframerate(), SAMPLE_RATE)
                    self.assertGreater(wav.getnframes(), 0)

    def test_rejects_unknown_sound_type(self):
        with tempfile.TemporaryDirectory() as folder:
            with self.assertRaises(ValueError):
                generate_sound(Path(folder) / "bad.wav", "not-a-sound")


if __name__ == "__main__":
    unittest.main()
