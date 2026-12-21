import os

# --- DECIBEL / RECORDING SETTINGS (threshold is changeable live from the Web UI) ---
DEFAULT_DB_THRESHOLD = 55.0  # Laptop mics read shouting as ~65; raise it in noisy places
DB_CALIBRATION_OFFSET = 94.0 # Converts dBFS to approximate dB SPL
SAMPLE_RATE = 16000
CHUNK_SECONDS = 0.1
PRE_ROLL_SECONDS = 1.5       # Audio kept from BEFORE the threshold was crossed
NOISE_MARGIN_DB = 8.0        # A shout must be this much louder than the room's own noise
END_SILENCE_SECONDS = 0.8    # Process as soon as the person pauses this long
MIN_RECORD_SECONDS = 1.5
MAX_RECORD_SECONDS = 5.0     # Never wait longer than this; longer speech continues in a new clip
OVERLAP_SECONDS = 1.0        # Repeated in the next clip so no word is cut in half

# --- SPEECH-TO-TEXT ---
# If ELEVENLABS_API_KEY is set, ElevenLabs Scribe (paid cloud API) is used first and
# local Whisper is the fallback. Without a key everything runs locally, free, offline.
ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "")
ELEVENLABS_MODEL = os.getenv("ELEVENLABS_MODEL", "scribe_v2")
ELEVENLABS_TIMEOUT = 10

# "large-v3-turbo" is the accurate choice for Hindi/Marathi.
# On a slow laptop CPU use "small" (faster, less accurate).
WHISPER_MODEL_SIZE = os.getenv("WHISPER_MODEL", "large-v3-turbo")
# Used while the main model is still downloading, so the app works straight away
WHISPER_STARTER_MODEL = "small"
DEVICE = os.getenv("WHISPER_DEVICE", "auto")   # auto = NVIDIA GPU if present, else CPU
# Whisper often mistakes short Hindi shouts for Urdu/Nepali etc., so its choice is
# limited to these languages. Add "ta", "te", "kn", "bn"... if you need them.
ALLOWED_LANGUAGES = ["hi", "mr", "en", "gu"]

# Place names the speech model should expect. Put YOUR deployment area here (max ~25).
# Only places, never "bachao"/"aag": prompting those makes models hear them in noise.
PRIORITY_AREAS = [
    "Kandivali", "Samta Nagar", "Thakur Village", "Charkop", "Mahavir Nagar",
    "Borivali", "Malad", "Goregaon", "Dahisar", "Jogeshwari", "Andheri", "Bandra",
    "Kurla", "Ghatkopar", "Mulund", "Thane", "Kharghar", "Nerul", "Vashi", "Panvel",
]

# --- ALERT MERGING ---
MERGE_WINDOW_SECONDS = 45    # Repeated shouts about one incident update one alert

# --- BACKEND WEBHOOK (Your ResQ Django API) ---
RESQ_WEBHOOK_URL = os.getenv("RESQ_WEBHOOK_URL", "http://127.0.0.1:8000/api/alerts/")
SEND_WEBHOOK_ON_APPROVE_ONLY = True  # Human in control (hackathon). False = send instantly
