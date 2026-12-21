"""Speech-to-text: ElevenLabs Scribe when a key is set, otherwise local Whisper."""
import os
import re
import subprocess
import sys
import sysconfig
import threading
import time
from pathlib import Path

import numpy as np
import requests

import config


def add_nvidia_dlls():
    """Windows: lets the GPU libraries installed by requirements-gpu.txt be found."""
    for folder in Path(sysconfig.get_paths()["purelib"]).glob("nvidia/*/bin"):
        if str(folder) not in os.environ["PATH"]:
            os.environ["PATH"] = f"{folder}{os.pathsep}{os.environ['PATH']}"


def gpu_check(path, compute):
    """Real recognition on the GPU. Run in a separate process, see gpu_works()."""
    from faster_whisper import WhisperModel
    model = WhisperModel(path, device="cuda", compute_type=compute)
    noise = np.random.default_rng(0).normal(0, 0.05, config.SAMPLE_RATE * 2).astype(np.float32)
    segments, _ = model.transcribe(noise, beam_size=1, temperature=0.0, max_new_tokens=8)
    list(segments)
    print("GPU_OK")


def gpu_works(path, compute) -> bool:
    """With missing NVIDIA libraries the model loads fine, then freezes or kills the whole
    program on first use. So it is tried in a throwaway process that can be stopped."""
    print("[INIT] Testing the GPU (up to a minute)...")
    try:
        p = subprocess.run([sys.executable, os.path.abspath(__file__), "--gpu-check", path, compute],
                           capture_output=True, text=True, errors="replace", timeout=config.GPU_TEST_SECONDS)
        if "GPU_OK" in p.stdout:
            return True
        reason = ((p.stderr or p.stdout).strip().splitlines() or [f"exit code {p.returncode}"])[-1]
    except subprocess.TimeoutExpired:
        reason = "it froze"
    print(f"[INIT] GPU cannot be used ({reason}). Using the CPU instead.")
    print("[INIT] To fix the GPU: python -m pip install -r requirements-gpu.txt")
    return False


class SpeechToText:
    def __init__(self):
        self._whisper, self._name, self._device = None, "", ""
        self._lock = threading.Lock()

    @property
    def info(self) -> str:
        """For the dashboard: which model is in use."""
        return f"({self._name} on {self._device})" if self._name else ""

    @staticmethod
    def _download(name) -> str:
        """Returns the model folder, downloading with a visible progress bar if needed.
        An interrupted download is retried on the next start."""
        if os.path.isdir(name):
            return name
        from faster_whisper.utils import _MODELS
        from huggingface_hub import snapshot_download
        options = dict(repo_id=_MODELS.get(name, name), allow_patterns=[
            "config.json", "preprocessor_config.json", "model.bin", "tokenizer.json", "vocabulary.*"])
        try:
            path = snapshot_download(local_files_only=True, **options)
            if os.path.exists(os.path.join(path, "model.bin")):
                return path
        except Exception:
            pass                                   # not on disk yet
        print(f"[INIT] Downloading Whisper {name} (once only). The website opens when this finishes...")
        return snapshot_download(**options)

    def load(self):
        """Downloads (first run only) and opens the speech model."""
        with self._lock:
            if self._whisper is None:
                import ctranslate2
                from faster_whisper import WhisperModel
                name = config.WHISPER_MODEL_SIZE
                path = self._download(name)
                add_nvidia_dlls()
                device, compute = "cpu", "int8"
                if config.DEVICE != "cpu" and ctranslate2.get_cuda_device_count():
                    supported = ctranslate2.get_supported_compute_types("cuda")
                    gpu_compute = "int8_float16" if "int8_float16" in supported else "int8"
                    if gpu_works(path, gpu_compute):
                        device, compute = "cuda", gpu_compute
                print(f"[INIT] Loading Whisper {name} on {device} ({compute})...")
                self._whisper = WhisperModel(path, device=device, compute_type=compute,
                                             cpu_threads=max(4, (os.cpu_count() or 4) // 2))
                self._name, self._device = name, device
                started = time.time()
                self._local(np.random.default_rng(0).normal(0, 0.05, config.SAMPLE_RATE * 2), vad=False)
                print(f"[INIT] Whisper ready. Self-test took {time.time() - started:.1f}s.")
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

    def _local(self, audio, vad=True):
        model = self._whisper or self.load()
        options = dict(
            beam_size=5 if self._device == "cuda" else 2,
            temperature=[0.0, 0.2, 0.4],
            vad_filter=vad,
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


if __name__ == "__main__" and sys.argv[1:2] == ["--gpu-check"]:
    add_nvidia_dlls()
    gpu_check(*sys.argv[2:4])
