"""Speech-to-text: ElevenLabs Scribe when a key is set, otherwise local Whisper."""
import os
import re
import threading
from pathlib import Path

import numpy as np
import requests

import config


class SpeechToText:
    def __init__(self):
        self._whisper, self._name = None, ""
        self._downloading, self._download_error = False, ""
        self._lock = threading.Lock()

    @property
    def info(self) -> str:
        """For the dashboard: which model is in use and how the download is going."""
        text = f"({self._name})" if self._name else ""
        if self._downloading:
            text += f" - better model {config.WHISPER_MODEL_SIZE} downloading: {self._downloaded_mb()} MB of about 1600"
        elif self._download_error:
            text += f" - {config.WHISPER_MODEL_SIZE} download failed, restart to retry"
        return text

    @staticmethod
    def _downloaded_mb() -> int:
        try:
            from faster_whisper.utils import _MODELS
            from huggingface_hub.constants import HF_HUB_CACHE
            repo = _MODELS.get(config.WHISPER_MODEL_SIZE, config.WHISPER_MODEL_SIZE)
            blobs = Path(HF_HUB_CACHE) / f"models--{repo.replace('/', '--')}" / "blobs"
            return sum(f.stat().st_size for f in blobs.glob("*")) // 1_000_000
        except OSError:
            return 0

    def _open(self, name, offline=False):
        import ctranslate2
        from faster_whisper import WhisperModel
        device = config.DEVICE
        if device == "auto":
            device = "cuda" if ctranslate2.get_cuda_device_count() else "cpu"
        compute = "float16" if device == "cuda" else "int8"
        model = WhisperModel(name, device=device, compute_type=compute, local_files_only=offline,
                             cpu_threads=max(4, (os.cpu_count() or 4) // 2))
        print(f"[INIT] Whisper {name} ready on {device} ({compute}).")
        return model

    def _upgrade(self):
        try:
            model = self._open(config.WHISPER_MODEL_SIZE)
            self._whisper, self._name = model, config.WHISPER_MODEL_SIZE
        except Exception as e:
            self._download_error = str(e)
            print(f"[INIT] Could not get {config.WHISPER_MODEL_SIZE}, staying on {self._name}: {e}")
        finally:
            self._downloading = False

    def load(self):
        """Opens the main model if it is on disk. If not, starts with the small one
        and swaps to the main one as soon as its download finishes."""
        with self._lock:
            if self._whisper is None:
                main, starter = config.WHISPER_MODEL_SIZE, config.WHISPER_STARTER_MODEL
                try:
                    self._whisper, self._name = self._open(main, offline=True), main
                except Exception:
                    print(f"[INIT] {main} is not downloaded yet; starting with {starter}")
                    try:
                        model = self._open(starter, offline=True)
                    except Exception:
                        model = self._open(starter)
                    self._whisper, self._name = model, starter
                    if main != starter:
                        self._downloading = True
                        threading.Thread(target=self._upgrade, daemon=True).start()
            return self._whisper

    def transcribe(self, audio: np.ndarray) -> dict:
        audio = self._remove_rumble(audio)
        peak = float(np.max(np.abs(audio))) if audio.size else 0.0
        if peak > 0:
            audio = audio * (0.9 / peak)
        if config.ELEVENLABS_API_KEY:
            try:
                result = self._scribe(audio)
                if re.search(r"[\u0600-\u06ff]", result["text"]):   # Hindi written in Urdu script
                    result = self._scribe(audio, "hi")
                return result
            except (requests.RequestException, ValueError, KeyError) as e:
                print(f"[STT WARN] ElevenLabs failed, using local Whisper: {e}")
        return self._local(audio)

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

    def _local(self, audio):
        model = self.load()
        options = dict(
            beam_size=5,
            temperature=[0.0, 0.2, 0.4],
            vad_filter=True,
            vad_parameters={"threshold": 0.35, "speech_pad_ms": 300},   # don't clip screams
            condition_on_previous_text=False,
            without_timestamps=True,
            hotwords=", ".join(config.PRIORITY_AREAS),
        )
        audio = audio.astype(np.float32)
        segments, info = model.transcribe(audio, **options)
        language, prob = info.language, info.language_probability
        if language not in config.ALLOWED_LANGUAGES or prob < 0.5:
            # segments is lazy, so nothing has been decoded yet
            probs = dict(info.all_language_probs or [])
            language = max(config.ALLOWED_LANGUAGES, key=lambda l: probs.get(l, 0) + (0.2 if l == "hi" else 0))
            prob = probs.get(language, 0)
            segments, _ = model.transcribe(audio, language=language, **options)
        # Drop text Whisper invented from noise
        text = " ".join(s.text.strip() for s in segments
                        if not (s.no_speech_prob > 0.6 and s.avg_logprob < -1.0)
                        and s.compression_ratio < 3.5)
        return {"text": text.strip(), "language": language, "language_prob": round(prob, 2), "engine": "whisper"}
