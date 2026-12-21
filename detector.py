import time
import threading
import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel
import config

class DistressVoiceDetector:
    def __init__(self, on_alert_callback):
        self.on_alert = on_alert_callback
        self.db_threshold = config.DEFAULT_DB_THRESHOLD
        self.current_db = 0.0
        self.is_running = False
        self.status = "Loading Whisper model..."

        print(f"[INIT] Loading Faster-Whisper ({config.WHISPER_MODEL_SIZE}) on {config.DEVICE}...")
        self.model = WhisperModel(
            config.WHISPER_MODEL_SIZE,
            device=config.DEVICE,
            compute_type=config.COMPUTE_TYPE
        )
        self.status = "Listening"
        print("[INIT] Model ready.")

    def _calculate_db(self, audio_chunk: np.ndarray) -> float:
        rms = np.sqrt(np.mean(np.square(audio_chunk)))
        dbfs = 20 * np.log10(rms + 1e-6)
        return float(round(max(0.0, float(dbfs) + config.DB_CALIBRATION_OFFSET), 1))

    def _match_hotwords(self, text: str) -> list[str]:
        text_lower = text.lower()
        return [word for word in config.HOTWORDS if word in text_lower]

    def _analyze_audio(self, audio: np.ndarray, peak_db: float):
        self.status = "Analyzing speech..."
        audio = audio.flatten().astype(np.float32)

        # 1. Translate ANY language -> English (ensures universal language support)
        segments_en, info = self.model.transcribe(
            audio,
            task="translate",
            beam_size=2,
            vad_filter=True
        )
        translated_text = " ".join(seg.text.strip() for seg in segments_en).strip()

        # 2. If non-English, also check native transcription for regional hotwords (e.g., "bachao")
        native_text = ""
        if info.language != "en":
            segments_native, _ = self.model.transcribe(
                audio,
                task="transcribe",
                language=info.language,
                beam_size=1,
                vad_filter=True
            )
            native_text = " ".join(seg.text.strip() for seg in segments_native).strip()

        combined_text = f"{translated_text} {native_text}".strip()
        matched = self._match_hotwords(combined_text)

        if matched:
            alert_payload = {
                "id": int(time.time() * 1000),
                "timestamp": time.strftime("%H:%M:%S"),
                "peak_db": peak_db,
                "threshold_db": self.db_threshold,
                "detected_language": info.language,
                "language_prob": round(info.language_probability, 2),
                "translated_text": translated_text,
                "native_text": native_text,
                "matched_hotwords": matched,
                "status": "PENDING_HUMAN_APPROVAL"
            }
            print(f"[ALERT TRIGGERED] {alert_payload}")
            self.on_alert(alert_payload)
        else:
            print(f"[IGNORED] Loud ({peak_db} dB) but no hotword: '{combined_text}'")

        self.status = "Listening"

    def _listen_loop(self):
        chunk_samples = int(config.SAMPLE_RATE * 0.25)  # Check dB every 250ms
        record_samples = int(config.SAMPLE_RATE * config.RECORD_SECONDS)

        while self.is_running:
            audio_probe = sd.rec(chunk_samples, samplerate=config.SAMPLE_RATE, channels=1, dtype="float32")
            sd.wait()
            db = self._calculate_db(audio_probe)
            self.current_db = db

            if db >= self.db_threshold:
                print(f"[THRESHOLD CROSSED] {db} dB >= {self.db_threshold} dB. Recording {config.RECORD_SECONDS}s...")
                self.status = f"Recording ({db} dB)..."
                full_audio = sd.rec(record_samples, samplerate=config.SAMPLE_RATE, channels=1, dtype="float32")
                sd.wait()
                peak_db = max(db, self._calculate_db(full_audio))
                self._analyze_audio(full_audio, peak_db)

    def start(self):
        if not self.is_running:
            self.is_running = True
            threading.Thread(target=self._listen_loop, daemon=True).start()

    def stop(self):
        self.is_running = False