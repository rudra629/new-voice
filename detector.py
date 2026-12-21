import queue
import threading
import time
from collections import deque

import numpy as np

import config
from stt import SpeechToText
from understanding import LABELS, understand


class DistressVoiceDetector:
    def __init__(self, on_alert_callback, stt=None):
        self.on_alert = on_alert_callback
        self.stt = stt or SpeechToText()
        self.db_threshold = config.DEFAULT_DB_THRESHOLD
        self.current_db = 0.0
        self.is_running = False
        self.status = "Starting..."
        self.last_heard = ""
        self.mic_error = self.stt_error = ""
        self._clips = queue.Queue(maxsize=8)
        self._last_alert = None
        self._last_time = 0.0
        self._lock = threading.Lock()
        self._reset_recorder()

    @staticmethod
    def _calculate_db(chunk: np.ndarray) -> float:
        rms = np.sqrt(np.mean(np.square(chunk)))
        return float(round(max(0.0, 20 * np.log10(rms + 1e-6) + config.DB_CALIBRATION_OFFSET), 1))

    def _idle(self):
        """Never claims to be listening while the mic or the speech model is broken."""
        self.status = self.mic_error or self.stt_error or "Listening"

    # ------------------------------------------------------------ recording
    def _reset_recorder(self):
        self._pre = deque(maxlen=int(config.PRE_ROLL_SECONDS / config.CHUNK_SECONDS))
        self._clip, self._peak, self._quiet, self._recorded = None, 0.0, 0.0, 0.0

    def feed(self, chunk: np.ndarray):
        """One microphone chunk. Keeps the audio from just before the shout, and records
        until the person stops talking, so neither 'bachao' nor the place name is cut off."""
        db = self.current_db = self._calculate_db(chunk)
        if self._clip is None:
            self._pre.append(chunk)
            if db >= self.db_threshold:
                self._clip, self._peak, self._quiet, self._recorded = list(self._pre), db, 0.0, 0.0
                self.status = f"Recording ({db} dB)..."
            return
        self._clip.append(chunk)
        self._peak = max(self._peak, db)
        self._recorded += config.CHUNK_SECONDS
        # People trail off after shouting, so "quiet" is well below the trigger level
        quiet_level = min(self.db_threshold - 10, self._peak - 15)
        self._quiet = self._quiet + config.CHUNK_SECONDS if db < quiet_level else 0.0
        ended = self._quiet >= config.END_SILENCE_SECONDS and self._recorded >= config.MIN_RECORD_SECONDS
        if ended or self._recorded >= config.MAX_RECORD_SECONDS:
            clip, peak = np.concatenate(self._clip), self._peak
            self._reset_recorder()
            self.status = "Analyzing speech..."
            try:
                self._clips.put_nowait((clip, peak))
            except queue.Full:
                print("[WARN] Speech recognition is falling behind; clip dropped")

    def _listen_loop(self):
        size = int(config.SAMPLE_RATE * config.CHUNK_SECONDS)
        while self.is_running:
            try:
                import sounddevice as sd
                with sd.InputStream(samplerate=config.SAMPLE_RATE, channels=1, dtype="float32",
                                    blocksize=size) as mic:
                    if self.mic_error:
                        self.mic_error = ""
                        self._idle()
                    while self.is_running:
                        data, _ = mic.read(size)
                        self.feed(data[:, 0].copy())
            except Exception as e:
                self.mic_error = f"Microphone error: {e}"
                self._idle()
                print(f"[MIC ERROR] {e} - retrying in 3s")
                time.sleep(3)

    # ------------------------------------------------------------ analysis
    def _analyze_loop(self):
        # Listening continues in the other thread while this one works
        if not config.ELEVENLABS_API_KEY:
            self.status = "Loading speech model..."
            try:
                self.stt.load()
            except Exception as e:
                self.stt_error = f"Speech model failed to load: {e}"
                print(f"[STT ERROR] {self.stt_error}")
        self._idle()
        while self.is_running:
            try:
                clip, peak = self._clips.get(timeout=0.5)
            except queue.Empty:
                continue
            try:
                started = time.time()
                heard = self.stt.transcribe(clip)
                print(f"[HEARD] {heard['text']!r} ({heard['engine']}, {time.time() - started:.1f}s)")
                self.process_text(heard["text"], peak, heard)
                self.stt_error = ""
            except Exception as e:
                self.stt_error = f"Speech recognition error: {e}"
                print(f"[STT ERROR] {e}")
            self._idle()

    def process_text(self, text: str, peak_db: float = 0.0, heard: dict | None = None):
        """Transcript -> alert. Returns the new/updated alert, or None."""
        heard = heard or {"language": "?", "language_prob": 0, "engine": "typed"}
        self.last_heard = text
        u = understand(text)
        with self._lock:
            last = self._last_alert
            recent = (last and last["status"] == "PENDING_HUMAN_APPROVAL"
                      and time.time() - self._last_time < config.MERGE_WINDOW_SECONDS)
            # "Bachao aag lagi hai!" ... "Samta Nagar mein!" -> one alert, now with a location
            if recent and (u["is_emergency"] or (u["location_match"] == "known" and not last["location"])):
                same_place = not u["location"] or not last["location"] or u["location"] == last["location"]
                same_type = (not u["is_emergency"] or u["incident_type"] == last["incident_type"]
                             or "GENERAL_HELP" in (u["incident_type"], last["incident_type"]))
                if same_place and same_type:
                    return self._merge(last, u, text, peak_db)
            if not u["is_emergency"]:
                print(f"[IGNORED] No emergency in: {text!r}")
                return None
            alert = {
                "id": int(time.time() * 1000),
                "timestamp": time.strftime("%H:%M:%S"),
                "peak_db": peak_db,
                "threshold_db": self.db_threshold,
                "detected_language": heard["language"],
                "language_prob": heard["language_prob"],
                "engine": heard["engine"],
                "translated_text": u["summary"],
                "native_text": text,
                "report_count": 1,
                "status": "PENDING_HUMAN_APPROVAL",
                **{k: v for k, v in u.items() if k != "is_emergency"},
            }
            self._last_alert, self._last_time = alert, time.time()
        print(f"[ALERT] {alert['summary']}")
        self.on_alert(alert)
        return alert

    def _merge(self, alert, u, text, peak_db):
        if u["incident_type"] and alert["incident_type"] == "GENERAL_HELP":
            alert["incident_type"], alert["incident_types"] = u["incident_type"], u["incident_types"]
        if u["location"] and not alert["location"]:
            for k in ("location", "location_match", "maps_url"):
                alert[k] = u[k]
        alert["matched_hotwords"] = sorted({*alert["matched_hotwords"], *u["matched_hotwords"]})
        alert["native_text"] += " | " + text
        alert["peak_db"] = max(alert["peak_db"], peak_db)
        alert["report_count"] += 1
        alert["severity"] = "HIGH"
        where = f"reported in {alert['location']}" if alert["location"] else "reported, location not stated"
        alert["summary"] = " + ".join(LABELS[t] for t in alert["incident_types"]) + " " + where
        alert["translated_text"] = alert["summary"]
        self._last_time = time.time()
        print(f"[ALERT UPDATED] {alert['summary']}")
        return alert

    def start(self):
        if not self.is_running:
            self.is_running = True
            threading.Thread(target=self._analyze_loop, daemon=True).start()
            threading.Thread(target=self._listen_loop, daemon=True).start()

    def stop(self):
        self.is_running = False
