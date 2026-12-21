# --- DECIBEL SETTINGS (Changeable live from the Web UI too) ---
DEFAULT_DB_THRESHOLD = 68.0  # ~60 = normal speech, ~75+ = shouting/screaming
SAMPLE_RATE = 16000
RECORD_SECONDS = 3.5         # Audio chunk length after dB threshold is crossed
DB_CALIBRATION_OFFSET = 94.0 # Converts dBFS to approximate dB SPL

# --- MODEL SETTINGS ---
# Options: "tiny", "base", "small", "medium", "large-v3-turbo"
# Use "cuda" + "float16" if you have an NVIDIA GPU, else "cpu" + "int8"
WHISPER_MODEL_SIZE = "small"
DEVICE = "cpu"
COMPUTE_TYPE = "int8"    # Change to "int8" if using CPU

# --- BACKEND WEBHOOK (Your ResQ Django API) ---
RESQ_WEBHOOK_URL = "http://127.0.0.1:8000/api/alerts/"
SEND_WEBHOOK_ON_APPROVE_ONLY = True  # Keeps human in control (Hackathon requirement)

# --- HARDCODED MULTILINGUAL HOTWORDS ---
# Whisper's translate mode catches ANY language into English,
# while these catch native/Hinglish/regional words directly.
HOTWORDS = {
    # English (also catches translated speech from any language)
    "help", "save me", "emergency", "sos", "danger", "fire", "flood",
    "drowning", "trapped", "bleeding", "attack", "stop", "please help",
    "call police", "ambulance", "injured", "collapsed", "heatstroke",
    # Hindi / Hinglish
    "bachao", "bachaoo", "madad", "madad karo", "aag", "aag lagi",
    "paani", "baadh", "khatra", "chhodo", "ruko", "police bulao",
    "बचाओ", "मदद", "आग", "खतरा", "बाढ़",
    # Marathi
    "vachva", "vachava", "madat", "madat kara", "aag lagli", "dhoka",
    "वाचवा", "मदत", "धोका",
    # Other Indian languages (transliterated)
    "kapathunga", "sahayam", "bachavo", "raksha"
}