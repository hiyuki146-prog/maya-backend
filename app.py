import os
import urllib.request
import json
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    message: str

HTML_PAGE = """<!DOCTYPE html>
<html lang="hi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Maya AI</title>
  <style>
    body { margin:0; font-family:system-ui,sans-serif; background:#0c0916; color:#fff; padding:16px; }
    .box { background:rgba(255,255,255,0.06); border:1px solid rgba(255,255,255,0.16); border-radius:16px; padding:14px; margin-bottom:12px; }
    button { border:0; border-radius:12px; padding:11px 16px; font-weight:600; margin-right:8px; }
    #start { background:#22c55e; color:#06210f; }
    #stop { background:#ef4444; color:#fff; }
    #log { white-space:pre-wrap; min-height:140px; font-size:13px; }
  </style>
</head>
<body>
  <div class="box">
    <h3>Maya AI</h3>
    <div id="status">Idle</div><br/>
    <button id="start">Start Call</button>
    <button id="stop">End Call</button>
  </div>
  <div class="box" id="log"></div>
  <script>
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    const rec = SpeechRec ? new SpeechRec() : null;
    const hasTTS = typeof window.speechSynthesis !== "undefined" && typeof SpeechSynthesisUtterance !== "undefined";
    let inCall = false, speaking = false;
    const statusEl = document.getElementById("status");
    const logEl = document.getElementById("log");
    const log = (t) => { logEl.textContent = t + "\\n" + logEl.textContent; };

    function restartListen() {
      if (!rec || !inCall || speaking) return;
      try { rec.start(); } catch (_) {}
    }

    function speak(text) {
      if (!hasTTS) { restartListen(); return; }
      speaking = true;
      statusEl.textContent = "Bol rahi hoon...";
      try { window.speechSynthesis.cancel(); } catch (_) {}
      try {
        const u = new SpeechSynthesisUtterance(text);
        u.lang = "hi-IN";
        u.onend = u.onerror = () => { speaking = false; restartListen(); };
        window.speechSynthesis.speak(u);
      } catch (_) {
        speaking = false;
        restartListen();
      }
    }

    async function sendMsg(msg) {
      log("Tum: " + msg);
      statusEl.textContent = "Soch rahi hoon...";
      try {
        const r = await fetch("/companion", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message: msg })
        });
        const d = await r.json();
        log("Maya: " + d.reply);
        if (d.action && d.action.type === "play_song") {
          window.open("https://www.youtube.com/results?search_query=" + encodeURIComponent(d.action.query), "_blank");
        }
        speak(d.reply);
      } catch (e) {
        log("Error: " + e.message);
        restartListen();
      }
    }

    if (rec) {
      rec.lang = "hi-IN";
      rec.interimResults = false;
      rec.onstart = () => { if (!speaking) statusEl.textContent = "Sun rahi hoon..."; };
      rec.onresult = (e) => sendMsg(e.results[0][0].transcript);
      rec.onerror = rec.onend = () => { if (inCall && !speaking) setTimeout(restartListen, 500); };
    }

    document.getElementById("start").onclick = () => {
      if (!rec) return alert("SpeechRecognition support nahi hai.");
      inCall = true; speaking = false; restartListen();
    };
    document.getElementById("stop").onclick = () => {
      inCall = false; speaking = false;
      try { window.speechSynthesis && window.speechSynthesis.cancel(); } catch (_) {}
      try { rec && rec.stop(); } catch (_) {}
      statusEl.textContent = "Call ended";
    };
  </script>
</body>
</html>"""

def ask_gemini(prompt: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return "GEMINI_API_KEY set nahi hai. Render Environment mein key daalo."
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = {
        "system_instruction": {"parts": [{"text": "Tum Maya ho. Hinglish mein short, natural aur helpful jawab do."}]},
        "contents": [{"parts": [{"text": prompt}]}]
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
    return "".join(p.get("text", "") for p in parts).strip() or "Samajh nahi aaya, dobara bolo."

@app.get("/", response_class=HTMLResponse)
def home():
    return HTML_PAGE

@app.post("/companion")
def companion(req: ChatRequest):
    msg = req.message.strip()
    low = msg.lower()
    action = None
    if "gaana" in low or "song" in low:
        action = {"type": "play_song", "query": msg}
    elif "call" in low or "phone" in low:
        action = {"type": "dial", "query": msg}
    try:
        reply = ask_gemini(msg)
    except Exception as e:
        reply = f"Gemini error: {e}"
    return {"reply": reply, "action": action}
    
