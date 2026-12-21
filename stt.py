"""Optional cloud speech-to-text (ElevenLabs). Without a key, Chrome does the listening."""
import re

import numpy as np
import requests

import config


class SpeechToText:
    def transcribe(self, audio: np.ndarray) -> dict:
        audio = self._remove_rumble(audio)
        peak = float(np.max(np.abs(audio))) if audio.size else 0.0
        if peak > 0:
            audio = audio * (0.9 / peak)
        result = self._scribe(audio)
        if re.search(r"[\u0600-\u06ff]", result["text"]):   # Hindi written in Urdu script
            result = self._scribe(audio, "hi")
        return result

    @staticmethod
    def _remove_rumble(audio):
        """Cuts fan/AC/traffic hum below the range of the human voice."""
        if audio.size < 2:
            return audio
        spectrum = np.fft.rfft(audio)
        freq = np.fft.rfftfreq(audio.size, 1 / config.SAMPLE_RATE)
        return np.fft.irfft(spectrum * np.clip((freq - 60) / 40, 0, 1), audio.size).astype(np.float32)

    def _scribe(self, audio, language=None):
        pcm = (np.clip(audio, -1, 1) * 32767).astype("<i2").tobytes()
        form = [("model_id", config.ELEVENLABS_MODEL), ("file_format", "pcm_s16le_16"),
                ("tag_audio_events", "false")]
        form += [("keyterms", area) for area in config.PRIORITY_AREAS]
        if language:
            form.append(("language_code", language))
        r = requests.post("https://api.elevenlabs.io/v1/speech-to-text",
                          headers={"xi-api-key": config.ELEVENLABS_API_KEY}, data=form,
                          files={"file": ("audio.pcm", pcm, "application/octet-stream")},
                          timeout=config.ELEVENLABS_TIMEOUT)
        if not r.ok:
            raise ValueError(f"HTTP {r.status_code}: {r.text[:200]}")
        d = r.json()
        return {"text": d["text"].strip(), "language": d.get("language_code") or "?",
                "language_prob": round(d.get("language_probability") or 0, 2), "engine": "elevenlabs"}
