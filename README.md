# ResQ Voice AI

Listens for shouts for help in Hindi, Hinglish, Marathi, English and Gujarati, and works out
**what** happened and **where**. No training needed.

> "bachao help aag lagi hai Kandivali mein" -> **FIRE** in **Kandivali**
> "aag lagi Samta Nagar mein" -> **FIRE** in **Samta Nagar, Kandivali East**

## Run

```bash
pip install -r requirements.txt
uvicorn app:app --port 8001
```

Open http://127.0.0.1:8001 in **Google Chrome** and allow the microphone. Keep that one tab open:
it does the listening. Port 8001 leaves 8000 free for the ResQ Django backend.

## How it works

1. Chrome's built-in speech recognition turns speech into text. No model to download or train.
   It needs internet, and Chrome sends the audio to Google to recognise it.
2. Python measures loudness, so only loud speech counts.
3. Hardcoded words in `hotwords.py` (22 kinds of emergency, natural and man-made, in 13 languages)
   and places in `places.py` (all states, major cities, detailed Mumbai) decide the alert.

Chrome recognises one language at a time: pick it on the page. Hindi also covers Hinglish and Urdu.
Odia and Assamese words are included, but Chrome may not offer speech recognition for them.

Chrome listens on the default input device in Windows sound settings.
Optional: set `ELEVENLABS_API_KEY` to use ElevenLabs Scribe (paid) instead of Chrome.

## Customise

- `places.py`: suburbs and localities it knows. Add your own.
- `config.py` -> `PRIORITY_AREAS`: place names for ElevenLabs.
- `hotwords.py`: emergency words. The top of the file explains the format.
- `config.py` -> `SEND_WEBHOOK_ON_APPROVE_ONLY = False`: send alerts without human approval.

## Test

`python test_understanding.py`

This is a prototype. Do not rely on it as the only way to reach emergency services (112 in India).
