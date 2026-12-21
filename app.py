import io
import wave

import numpy as np
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, Response
from pydantic import BaseModel
import requests
import config
from detector import DistressVoiceDetector

app = FastAPI(title="ResQ Voice AI - Human-in-the-Loop")
alerts_queue = []

def dispatch(alert: dict):
    """Sends the alert to the ResQ backend and records whether it really arrived."""
    try:
        requests.post(config.RESQ_WEBHOOK_URL, json={**alert, "status": "DISPATCHED"}, timeout=3).raise_for_status()
        alert["status"] = "DISPATCHED"
    except requests.RequestException as e:
        alert["status"] = "DISPATCH_FAILED"
        print(f"[WEBHOOK WARN] Could not deliver to ResQ backend: {e}")

def handle_new_alert(alert: dict):
    alerts_queue.insert(0, alert)
    if not config.SEND_WEBHOOK_ON_APPROVE_ONLY:
        dispatch(alert)

detector = DistressVoiceDetector(on_alert_callback=handle_new_alert)

@app.on_event("startup")
def startup_event():
    detector.start()

class ThresholdUpdate(BaseModel):
    db_threshold: float

class TestText(BaseModel):
    text: str

class Heard(BaseModel):
    options: list[str]
    language: str = "hi-IN"
    final: bool = True
    utterance: str = ""

@app.post("/api/heard")
def heard(data: Heard):
    """Text recognised by Chrome on the dashboard."""
    return {"alert": detector.heard_in_browser(data.options, data.language, data.final, data.utterance)}

@app.post("/api/test")
def test_text(data: TestText):
    """Runs typed text through the same pipeline as the microphone."""
    alert = detector.process_text(data.text)
    return {"alert": alert}

@app.get("/api/status")
def get_status():
    return {
        "current_db": float(detector.current_db),
        "db_threshold": float(detector.db_threshold),
        "status": detector.status,
        "last_heard": detector.last_heard,
        "last_seconds": detector.last_seconds,
        "has_clip": detector.last_clip is not None,
        "engine": detector.engine_state if config.ELEVENLABS_API_KEY else "chrome",
        "language": config.SPEECH_LANGUAGE,
        "mic": detector.mic_name,
        "noise_floor": round(detector.noise_floor, 1),
        "trigger_db": detector.trigger_db,
        "alerts": alerts_queue[:20]
    }

@app.get("/api/mics")
def mics():
    return detector.list_mics()

class MicChoice(BaseModel):
    id: int | None = None

@app.post("/api/mic")
def choose_mic(data: MicChoice):
    detector.select_mic(data.id)
    return {"ok": True}

@app.get("/api/last-clip.wav")
def last_clip():
    """The latest recording, kept in memory only, so you can hear what the model heard."""
    if detector.last_clip is None:
        return Response(status_code=404)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(config.SAMPLE_RATE)
        w.writeframes((np.clip(detector.last_clip, -1, 1) * 32767).astype("<i2").tobytes())
    return Response(buf.getvalue(), media_type="audio/wav", headers={"Cache-Control": "no-store"})

@app.post("/api/threshold")
def update_threshold(data: ThresholdUpdate):
    detector.db_threshold = data.db_threshold
    return {"db_threshold": detector.db_threshold}

@app.post("/api/alerts/{alert_id}/{action}")
def decide_alert(alert_id: int, action: str):
    for alert in alerts_queue:
        if alert["id"] == alert_id:
            if action == "approve":
                if alert["status"] != "DISPATCHED":
                    dispatch(alert)
            elif action == "dismiss":
                alert["status"] = "DISMISSED_FALSE_ALARM"
            return alert
    return {"error": "Alert not found"}

@app.get("/", response_class=HTMLResponse)
def dashboard():
    return r"""
    <!DOCTYPE html>
    <html>
    <head>
      <title>ResQ Voice AI</title>
      <style>
        body { font-family: system-ui, sans-serif; background: #0f172a; color: #f8fafc; max-width: 800px; margin: 30px auto; padding: 0 20px; }
        .card { background: #1e293b; padding: 20px; border-radius: 12px; margin-bottom: 20px; }
        .meter-bg { background: #334155; height: 24px; border-radius: 12px; overflow: hidden; margin: 10px 0; }
        .meter-fill { height: 100%; background: #22c55e; transition: width 0.2s; }
        .alert { border-left: 5px solid #ef4444; background: #1e293b; padding: 15px; border-radius: 8px; margin-bottom: 12px; }
        .alert.DISPATCHED { border-color: #22c55e; }
        .alert.DISPATCH_FAILED { border-color: #f59e0b; }
        .alert h3 { margin: 6px 0; font-size: 22px; }
        a { color: #7dd3fc; }
        #testText { width: 70%; padding: 8px; border-radius: 6px; border: none; }
        .alert.DISMISSED_FALSE_ALARM { border-color: #64748b; opacity: 0.6; }
        button { padding: 8px 14px; border: none; border-radius: 6px; cursor: pointer; font-weight: bold; margin-right: 8px; }
        .approve { background: #ef4444; color: white; }
        .dismiss { background: #475569; color: white; }
      </style>
    </head>
    <body>
      <h1>ResQ Multilingual Voice Distress Monitor</h1>
      <div class="card">
        <div>Status: <b id="status">Loading...</b> | Live Mic: <b id="db">0</b> dB</div>
        <div class="meter-bg"><div id="bar" class="meter-fill" style="width:0%"></div></div>
        <label>Decibel Threshold: <b id="threshVal">68</b> dB</label><br>
        <input type="range" id="slider" min="40" max="100" value="68" style="width:100%" onchange="setThreshold(this.value)">
        <div>Room noise: <b id="noise">-</b> dB | Records above: <b id="trigger">-</b> dB</div>
        <div>Speech recognition: <b id="engine">-</b>
          <select id="lang" onchange="restartListening()">
            <option value="hi-IN">Hindi / Hinglish / Urdu</option>
            <option value="en-IN">English</option>
            <option value="mr-IN">Marathi</option>
            <option value="gu-IN">Gujarati</option>
            <option value="pa-Guru-IN">Punjabi</option>
            <option value="bn-IN">Bengali</option>
            <option value="ta-IN">Tamil</option>
            <option value="te-IN">Telugu</option>
            <option value="kn-IN">Kannada</option>
            <option value="ml-IN">Malayalam</option>
          </select>
          <button onclick="startButton()">Start listening</button></div>
        <div>Hearing now: <i id="live">-</i></div>
        <div>Loudness mic: <select id="mic" onchange="setMic(this.value)"><option value="">System default</option></select>
          <small id="micName"></small></div>
        <div>Last heard: <i id="heard">-</i> <small id="took"></small>
          <button id="play" style="display:none" onclick="new Audio('/api/last-clip.wav?t=' + Date.now()).play()">Play last recording</button></div><br>
        <form onsubmit="testAlert(event)">
          <input id="testText" value="bachao help aag lagi hai kandivali mein">
          <button>Test without mic</button>
        </form>
      </div>
      <h2>Human-in-the-Loop Alert Queue</h2>
      <div id="alerts"></div>

      <script>
        async function setThreshold(val) {
          document.getElementById('threshVal').innerText = val;
          await fetch('/api/threshold', {
            method: 'POST', headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({db_threshold: parseFloat(val)})
          });
        }
        const esc = s => String(s ?? '').replace(/[&<>"']/g, c => `&#${c.charCodeAt(0)};`);
        // ---- Chrome speech recognition ----
        const Speech = window.SpeechRecognition || window.webkitSpeechRecognition;
        let ready = false, useChrome = false, rec = null, wanted = false, speechState = 'off';
        const PROBLEMS = {
          'not-allowed': 'BLOCKED - allow the microphone (icon left of the address), then press Start',
          'service-not-allowed': 'BLOCKED - open this page in Google Chrome',
          'audio-capture': 'NO MIC - check the Windows input device, then press Start',
          'other-tab': 'PAUSED - another ResQ tab is using the mic. Close it, or press Start here',
          'network': 'NO INTERNET - speech recognition needs it, retrying',
        };
        const TAB = Math.random().toString(36).slice(2);
        let session = 0, sentAt = 0, sentText = '';
        function send(options, language, final, utterance) {
          return fetch('/api/heard', {
            method: 'POST', headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({options, language, final, utterance})
          }).then(poll).catch(() => {});
        }
        // Chrome lets only one tab recognise speech. The newest tab wins; older ones pause.
        const tabs = window.BroadcastChannel ? new BroadcastChannel('resq-mic') : null;
        if (tabs) tabs.onmessage = e => {
          if (e.data === TAB || !wanted) return;
          wanted = false;
          speechState = PROBLEMS['other-tab'];
          if (rec) rec.abort();
        };
        function startButton() {
          wanted = false;
          if (rec) { const old = rec; rec = null; old.onend = null; old.abort(); }
          setTimeout(startListening, 300);
        }
        function startListening() {
          if (!useChrome) return;
          if (!Speech) { speechState = 'NOT SUPPORTED - open this page in Google Chrome'; return; }
          if (tabs && !wanted) tabs.postMessage(TAB);
          wanted = true;
          if (rec) return;
          const id = `${TAB}-${++session}`;
          const r = rec = new Speech();
          r.lang = document.getElementById('lang').value;
          r.continuous = true;
          r.interimResults = true;
          r.maxAlternatives = 5;
          let delay = 200;
          r.onstart = () => { speechState = 'listening'; };
          r.onresult = e => {
            let live = '';
            for (let i = e.resultIndex; i < e.results.length; i++) {
              const result = e.results[i];
              if (result.isFinal) {
                sentText = '';
                send(Array.from(result, a => a.transcript), r.lang, true, `${id}-${i}`);
              } else live += (live ? ' ' : '') + result[0].transcript;
            }
            // Do not wait for the person to stop talking: check the words as they come
            const now = Date.now();
            if (live && live !== sentText && now - sentAt > 250) {
              sentAt = now; sentText = live;
              const first = Array.from(e.results).findIndex(x => !x.isFinal);
              send([live], r.lang, false, `${id}-${first}`);
            }
            document.getElementById('live').innerText = live || '-';
          };
          r.onerror = e => {
            if (e.error === 'language-not-supported') { speechState = 'This browser cannot recognise that language'; wanted = false; }
            if (PROBLEMS[e.error]) speechState = PROBLEMS[e.error];
            if (e.error === 'network') delay = 3000;
            else if (PROBLEMS[e.error]) wanted = false;
          };
          // Chrome stops by itself after a while; carry on until told otherwise
          r.onend = () => {
            if (rec === r) rec = null;
            if (speechState === 'listening') speechState = 'restarting...';
            if (wanted) setTimeout(startListening, delay);
          };
          try { r.start(); } catch (err) { rec = null; setTimeout(() => wanted && startListening(), 1000); }
        }
        function restartListening() { if (rec) rec.stop(); else startListening(); }
        async function setMic(id) {
          await fetch('/api/mic', {
            method: 'POST', headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({id: id === '' ? null : Number(id)})
          });
        }
        fetch('/api/mics').then(r => r.json()).then(list => {
          for (const m of list) document.getElementById('mic').add(new Option(m.name, m.id));
        });
        async function testAlert(e) {
          e.preventDefault();
          await fetch('/api/test', {
            method: 'POST', headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({text: document.getElementById('testText').value})
          });
          poll();
        }
        async function decide(id, action) {
          await fetch(`/api/alerts/${id}/${action}`, {method: 'POST'});
          poll();
        }
        let polling = false;
        async function poll() {
          if (polling) return;                    // never pile up requests on a busy server
          polling = true;
          try { await refresh(); }
          catch (err) { document.getElementById('status').innerText = 'SERVER NOT RUNNING - start it in the terminal'; }
          finally { polling = false; }
        }
        async function refresh() {
          const res = await fetch('/api/status');
          const data = await res.json();
          document.getElementById('status').innerText = data.status;
          document.getElementById('noise').innerText = data.noise_floor;
          document.getElementById('trigger').innerText = data.trigger_db;
          if (!ready) {
            ready = true;
            useChrome = data.engine === 'chrome';
            document.getElementById('lang').value = data.language;
            if (useChrome) startListening();
          }
          document.getElementById('engine').innerText = useChrome ? speechState : data.engine;
          document.getElementById('play').style.display = data.has_clip ? '' : 'none';
          document.getElementById('micName').innerText = 'in use: ' + data.mic;
          document.getElementById('took').innerText = data.last_seconds ? `(took ${data.last_seconds}s)` : '';
          document.getElementById('heard').innerText = data.last_heard || '-';
          document.getElementById('db').innerText = data.current_db;
          document.getElementById('threshVal').innerText = data.db_threshold;
          document.getElementById('slider').value = data.db_threshold;
          const bar = document.getElementById('bar');
          bar.style.width = Math.min(100, data.current_db) + '%';
          bar.style.background = data.current_db >= data.trigger_db ? '#ef4444' : '#22c55e';

          document.getElementById('alerts').innerHTML = data.alerts.map(a => `
            <div class="alert ${a.status}">
              <b>[${a.timestamp}] ${a.status}</b> | Severity: <b>${a.severity}</b>${a.report_count > 1 ? ` | Heard ${a.report_count} times` : ''}
              <h3>${esc(a.incident_types.join(' + ').replaceAll('_', ' '))}</h3>
              Location: <b>${a.location ? `<a href="${esc(a.maps_url)}" target="_blank">${esc(a.location)}</a>` : 'Not stated'}</b>
              ${a.location_match === 'unlisted' ? '(not in known places, please verify)' : ''}<br>
              Heard: "${esc(a.native_text)}"<br>
              <small>Peak ${a.peak_db} dB | ${esc(a.detected_language)} | ${esc(a.engine)} | ${esc(a.matched_hotwords.join(', '))}</small><br><br>
              ${['PENDING_HUMAN_APPROVAL', 'DISPATCH_FAILED'].includes(a.status) ? `
                <button class="approve" onclick="decide(${a.id}, 'approve')">${a.status === 'DISPATCH_FAILED' ? 'Retry Dispatch' : 'Approve & Dispatch SOS'}</button>
                <button class="dismiss" onclick="decide(${a.id}, 'dismiss')">Dismiss False Alarm</button>
              ` : ''}
            </div>
          `).join('');
        }
        setInterval(poll, 500);
      </script>
    </body>
    </html>
    """
