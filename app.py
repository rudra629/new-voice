from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import requests
import config
from detector import DistressVoiceDetector

app = FastAPI(title="ResQ Voice AI - Human-in-the-Loop")
alerts_queue = []

def handle_new_alert(alert: dict):
    alerts_queue.insert(0, alert)

detector = DistressVoiceDetector(on_alert_callback=handle_new_alert)

@app.on_event("startup")
def startup_event():
    detector.start()

class ThresholdUpdate(BaseModel):
    db_threshold: float
    
@app.get("/api/status")
def get_status():
    return {
        "current_db": float(detector.current_db),
        "db_threshold": float(detector.db_threshold),
        "status": detector.status,
        "alerts": alerts_queue[:20]
    }

@app.post("/api/threshold")
def update_threshold(data: ThresholdUpdate):
    detector.db_threshold = data.db_threshold
    return {"db_threshold": detector.db_threshold}

@app.post("/api/alerts/{alert_id}/{action}")
def decide_alert(alert_id: int, action: str):
    for alert in alerts_queue:
        if alert["id"] == alert_id:
            if action == "approve":
                alert["status"] = "DISPATCHED"
                try:
                    requests.post(config.RESQ_WEBHOOK_URL, json=alert, timeout=2)
                except Exception as e:
                    print(f"[WEBHOOK WARN] Could not reach ResQ backend: {e}")
            elif action == "dismiss":
                alert["status"] = "DISMISSED_FALSE_ALARM"
            return alert
    return {"error": "Alert not found"}

@app.get("/", response_class=HTMLResponse)
def dashboard():
    return """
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
        async function decide(id, action) {
          await fetch(`/api/alerts/${id}/${action}`, {method: 'POST'});
          poll();
        }
        async function poll() {
          const res = await fetch('/api/status');
          const data = await res.json();
          document.getElementById('status').innerText = data.status;
          document.getElementById('db').innerText = data.current_db;
          document.getElementById('threshVal').innerText = data.db_threshold;
          document.getElementById('slider').value = data.db_threshold;
          const bar = document.getElementById('bar');
          bar.style.width = Math.min(100, data.current_db) + '%';
          bar.style.background = data.current_db >= data.db_threshold ? '#ef4444' : '#22c55e';

          document.getElementById('alerts').innerHTML = data.alerts.map(a => `
            <div class="alert ${a.status}">
              <b>[${a.timestamp}] ${a.status}</b> | Peak: <b>${a.peak_db} dB</b> | Lang: <b>${a.detected_language}</b><br>
              Hotwords: <b>${a.matched_hotwords.join(', ')}</b><br>
              English: "${a.translated_text}" ${a.native_text ? `| Native: "${a.native_text}"` : ''}<br><br>
              ${a.status === 'PENDING_HUMAN_APPROVAL' ? `
                <button class="approve" onclick="decide(${a.id}, 'approve')">Approve & Dispatch SOS</button>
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