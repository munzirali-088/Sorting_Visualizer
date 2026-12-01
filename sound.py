"""
sound.py - tiny sound effects for compare / swap / found / done.
Works with the Python standard library only. If no sound player exists on the
computer, everything stays silent (no error).
"""

import io
import math
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import wave

import settings

RATE = 22050


def make_wav(notes, volume=0.30):
    """notes = [(frequency_Hz, milliseconds), ...]  ->  WAV file as bytes."""
    frames = bytearray()
    for freq, ms in notes:
        count = int(RATE * ms / 1000)
        for i in range(count):
            fade = min(1.0, i / 120, (count - i) / 120)          # no clicks at the edges
            value = volume * fade * math.sin(2 * math.pi * freq * i / RATE)
            frames += struct.pack("<h", int(value * 32767))
    buffer = io.BytesIO()
    with wave.open(buffer, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(RATE)
        wav.writeframes(bytes(frames))
    return buffer.getvalue()


TONES = {
    "compare": [(880, 22)],
    "swap": [(440, 38)],
    "write": [(660, 28)],
    "found": [(659, 90), (880, 140)],
    "done": [(523, 90), (659, 90), (784, 90), (1047, 200)],
    "error": [(220, 160)],
}


class Sound:
    def __init__(self):
        self.enabled = bool(settings.get("sound"))
        self._wav = {name: make_wav(notes) for name, notes in TONES.items()}
        self._files = {}
        self._last = 0.0
        self._player = None
        if sys.platform.startswith("win"):
            try:
                import winsound
                self._winsound = winsound
            except ImportError:
                self._winsound = None
        else:
            self._winsound = None
            self._player = (shutil.which("afplay") or shutil.which("paplay")
                            or shutil.which("aplay") or shutil.which("play"))

    def toggle(self):
        self.enabled = not self.enabled
        settings.put("sound", self.enabled)
        return self.enabled

    def play(self, name):
        """Play a sound without ever blocking or raising an error."""
        if not self.enabled or name not in self._wav:
            return
        now = time.time()
        if name in ("compare", "swap", "write") and now - self._last < 0.045:
            return                                   # do not flood the speaker at Fast speed
        self._last = now
        try:
            if self._winsound:
                self._winsound.PlaySound(self._wav[name], self._winsound.SND_MEMORY | self._winsound.SND_ASYNC)
            elif self._player:
                path = self._files.get(name)
                if path is None:
                    path = os.path.join(tempfile.gettempdir(), f"dsa_visualizer_{name}.wav")
                    with open(path, "wb") as f:
                        f.write(self._wav[name])
                    self._files[name] = path
                subprocess.Popen([self._player, path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except Exception:
            pass
