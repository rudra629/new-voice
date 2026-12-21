import queue
import threading
import time
from collections import deque

import numpy as np

import config
from stt import SpeechToText
from hotwords import LABELS
from understanding import understand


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
        self.engine_state = "starting"
        self.mic_name, self.mic_device = "-", None    # None = Windows/system default
        self._mic_changed = False
        self.last_clip = None
        self.last_seconds = 0.0
        self._last_loud = 0.0
        self.noise_floor = 0.0
        self._levels = deque(maxlen=int(10 / config.CHUNK_SECONDS))
        self._clips = queue.Queue(maxsize=3)
        self._last_alert = None
        self._last_time = 0.0
        self._lock = threading.Lock()
        self._reset_recorder()

    @staticmethod
    def _calculate_db(chunk: np.ndarray) -> float:
        rms = np.sqrt(np.mean(np.square(chunk)))
        return round(max(0.0, 20 * float(np.log10(rms + 1e-6)) + config.DB_CALIBRATION_OFFSET), 1)

    @property
    def trigger_db(self) -> float:
        """The slider value, raised automatically when the room itself is noisy."""
        return round(max(self.db_threshold,
                         min(self.noise_floor + config.NOISE_MARGIN_DB, self.db_threshold + 15)), 1)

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
        self._levels.append(db)
        if db >= self.trigger_db:
            self._last_loud = time.time()
        if not config.ELEVENLABS_API_KEY:         # Chrome does the listening; only measure loudness
            self.noise_floor = float(np.percentile(self._levels, 20))
            return
        if self._clip is None:
            self.noise_floor = float(np.percentile(self._levels, 20))
            self._pre.append(chunk)
            if db >= self.trigger_db:
                self._clip, self._peak, self._quiet, self._recorded = list(self._pre), db, 0.0, 0.0
                self.status = f"Recording ({db} dB)..."
            return
        self._clip.append(chunk)
        self._peak = max(self._peak, db)
        self._recorded += config.CHUNK_SECONDS
        # People trail off after shouting, so "quiet" is well below the trigger level
        quiet_level = min(self.db_threshold - 10, self._peak - 15)
        # ...but in a noisy room "quiet" can never be lower than the room itself
        quiet_level = min(self._peak - 8, max(quiet_level, self.noise_floor + 4))
        # One noisy blip should not restart the count, so it steps back instead of resetting
        step = config.CHUNK_SECONDS
        self._quiet = self._quiet + step if db < quiet_level else max(0.0, self._quiet - 2 * step)
        ended = self._quiet >= config.END_SILENCE_SECONDS and self._recorded >= config.MIN_RECORD_SECONDS
        if ended or self._recorded >= config.MAX_RECORD_SECONDS:
            clip, peak = np.concatenate(self._clip), self._peak
            tail = [] if ended else self._clip[-int(config.OVERLAP_SECONDS / config.CHUNK_SECONDS):]
            self._reset_recorder()
            self._pre.extend(tail)
            self.status = ("Analyzing speech..." if self.engine_state in ("ready", "analyzing...")
                           else "Waiting for the speech model to load")
            if self._clips.full():
                try:
                    self._clips.get_nowait()
                    print("[WARN] Speech recognition is falling behind; oldest clip dropped")
                except queue.Empty:
                    pass
            self._clips.put((clip, peak))

    def _listen_loop(self):
        size = int(config.SAMPLE_RATE * config.CHUNK_SECONDS)
        while self.is_running:
            try:
                import sounddevice as sd
                self._mic_changed = False
                self.mic_name = sd.query_devices(self.mic_device, "input")["name"]
                print(f"[MIC] Using {self.mic_name}")
                with sd.InputStream(device=self.mic_device, samplerate=config.SAMPLE_RATE, channels=1, dtype="float32",
                                    blocksize=size) as mic:
                    if self.mic_error:
                        self.mic_error = ""
                        self._idle()
                    while self.is_running and not self._mic_changed:
                        data, _ = mic.read(size)
                        self.feed(data[:, 0].copy())
            except Exception as e:
                self.mic_error = f"Microphone error: {e}"
                self._idle()
                print(f"[MIC ERROR] {e} - retrying in 3s")
                time.sleep(3)

    @staticmethod
    def list_mics():
        try:
            import sounddevice as sd
            api = sd.query_devices(kind="input")["hostapi"]
            return [{"id": i, "name": d["name"]} for i, d in enumerate(sd.query_devices())
                    if d["max_input_channels"] > 0 and d["hostapi"] == api]
        except Exception as e:
            print(f"[MIC ERROR] {e}")
            return []

    def select_mic(self, device):
        self.mic_device = device
        self._levels.clear()
        self._mic_changed = True

    # ------------------------------------------------------------ analysis
    def _analyze_loop(self):
        # Only used with ElevenLabs. Listening continues in the other thread meanwhile.
        self.engine_state = "ready"
        self._idle()
        while self.is_running:
            try:
                clip, peak = self._clips.get(timeout=0.5)
            except queue.Empty:
                continue
            try:
                started = time.time()
                self.last_clip = clip
                self.engine_state = "analyzing..."
                heard = self.stt.transcribe(clip)
                self.last_seconds = round(time.time() - started, 1)
                print(f"[HEARD] {heard['text']!r} ({heard['engine']}, {time.time() - started:.1f}s)")
                self.process_text(heard["text"], peak, heard)
                self.stt_error, self.engine_state = "", "ready"
            except Exception as e:
                self.stt_error, self.engine_state = f"Speech recognition error: {e}", "failed"
                print(f"[STT ERROR] {e}")
            self._idle()

    def heard_in_browser(self, options: list[str], language: str, final: bool = True, utterance: str = ""):
        """Chrome sends its best few guesses; use the one that makes most sense."""
        options = [o.strip() for o in options if o.strip()][:5]
        if not options:
            return None

        def score(text):
            u = understand(text)
            return (u["is_emergency"], u["location_match"] == "known", bool(u["location"]))
        text = max(options, key=score)            # ties keep Chrome's first choice
        if not final and not score(text)[0]:
            return None                           # still talking, nothing alarming so far
        # The loudness rule applies only while the loudness meter itself works
        if not self.mic_error and time.time() - self._last_loud > config.LOUD_WINDOW_SECONDS:
            if final:
                self.last_heard = f"{text} (ignored: below {self.trigger_db} dB)"
            return None
        peak = max(self._levels, default=0.0)
        print(f"[HEARD] {text!r} (chrome, {peak} dB)")
        return self.process_text(text, peak, {"language": language, "language_prob": 0, "engine": "chrome"},
                                 utterance)

    def process_text(self, text: str, peak_db: float = 0.0, heard: dict | None = None,
                     utterance: str = ""):
        """Transcript -> alert. Returns the new/updated alert, or None."""
        heard = heard or {"language": "?", "language_prob": 0, "engine": "typed"}
        self.last_heard = text or "(no clear speech)"
        u = understand(text)
        with self._lock:
            last = self._last_alert
            if utterance and last and last.get("utterance") == utterance:
                return self._refine(last, u, text, peak_db)
            recent = (last and last["status"] == "PENDING_HUMAN_APPROVAL"
                      and time.time() - self._last_time < config.MERGE_WINDOW_SECONDS)
            # "Bachao aag lagi hai!" ... "Samta Nagar mein!" -> one alert, now with a location
            if recent and (u["is_emergency"] or (u["location_match"] == "known" and not last["location"])):
                same_place = not u["location"] or not last["location"] or u["location"] == last["location"]
                same_type = (not u["is_emergency"] or u["incident_type"] == last["incident_type"]
                             or "GENERAL_HELP" in (u["incident_type"], last["incident_type"]))
                if same_place and same_type:
                    last["utterance"], last["_before"] = utterance, last["native_text"]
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
                "utterance": utterance,
                "status": "PENDING_HUMAN_APPROVAL",
                **{k: v for k, v in u.items() if k != "is_emergency"},
            }
            self._last_alert, self._last_time = alert, time.time()
        print(f"[ALERT] {alert['summary']}")
        self.on_alert(alert)
        return alert

    def _refine(self, alert, u, text, peak_db):
        """The same sentence, heard more completely: correct the alert instead of adding to it."""
        before = alert.get("_before")
        alert["native_text"] = f"{before} | {text}" if before else text
        alert["peak_db"] = max(alert["peak_db"], peak_db)
        if alert["status"] == "PENDING_HUMAN_APPROVAL" and not before:
            keep = {"location", "location_match", "maps_url"} if not u["location"] else set()
            if u["is_emergency"]:
                alert.update({k: v for k, v in u.items() if k not in keep | {"is_emergency", "summary"}})
            elif u["location"]:
                alert.update({k: u[k] for k in ("location", "location_match", "maps_url")})
        elif u["location"] and not alert["location"]:
            alert.update({k: u[k] for k in ("location", "location_match", "maps_url")})
        self._summarise(alert)
        self._last_time = time.time()
        return alert

    @staticmethod
    def _summarise(alert):
        where = f"reported in {alert['location']}" if alert["location"] else "reported, location not stated"
        alert["summary"] = " + ".join(LABELS[t] for t in alert["incident_types"]) + " " + where
        alert["translated_text"] = alert["summary"]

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
        self._summarise(alert)
        self._last_time = time.time()
        print(f"[ALERT UPDATED] {alert['summary']}")
        return alert

    def start(self):
        if not self.is_running:
            self.is_running = True
            self._idle()
            if config.ELEVENLABS_API_KEY:
                threading.Thread(target=self._analyze_loop, daemon=True).start()
            threading.Thread(target=self._listen_loop, daemon=True).start()

    def stop(self):
        self.is_running = False
