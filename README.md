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

Open http://localhost:8001. The first start downloads the Whisper model (about 1.6 GB, once);
the website opens only after that finishes.
You can use the "Test without mic" box straight away. Port 8001 leaves 8000 free for the ResQ Django backend.

## Speech engine

| Setup | How |
|---|---|
| Local Whisper large-v3-turbo (default, free, offline) | nothing to set; an NVIDIA GPU is used automatically |
| Local, slow laptop | set `WHISPER_MODEL=small` (faster, less accurate) |
| ElevenLabs Scribe (paid cloud API; audio leaves the machine) | set `ELEVENLABS_API_KEY=...`; falls back to Whisper on failure |

PowerShell: `$env:ELEVENLABS_API_KEY="..."` - never commit the key.

If the terminal says the GPU cannot be used, run `pip install -r requirements-gpu.txt` and restart.
The app works on the CPU without it, only slower.

## Customise

- `places.py`: suburbs and localities it knows. Add your own.
- `config.py` -> `PRIORITY_AREAS`: place names the speech model should expect.
- `understanding.py` -> `INCIDENTS`, `HELP`: emergency words.
- `config.py` -> `SEND_WEBHOOK_ON_APPROVE_ONLY = False`: send alerts without human approval.

## Test

`python test_understanding.py`

This is a prototype. Do not rely on it as the only way to reach emergency services (112 in India).
