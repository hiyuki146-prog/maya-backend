import json
import os
import urllib.request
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
    mode: str = "companion"

HTML_PAGE = """<!DOCTYPE html>
<html lang="hi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Maya AI</title>
  <style>
    :root {
      --bg1: #1a0b2e; --bg2: #080511; --accent: #a855f7;
      --glow: rgba(168,85,247,0.35); --card: rgba(255,255,255,0.06);
      --border: rgba(216,180,254,0.28);
    }
    body.rose {
      --bg1: #300d20; --accent: #ec4899;
      --glow: rgba(236,72,153,0.38); --border: rgba(249,168,212,0.32);
    }
    body.neon {
      --bg1: #071e30; --accent: #22d3ee;
      --glow: rgba(34,211,238,0.35); --border: rgba(103,232,249,0.32);
    }
    * { box-sizing: border-box; }
    body {
      margin: 0; font-family: system-ui, sans-serif; color: #fff;
      background: radial-gradient(circle at top, var(--bg1), var(--bg2) 72%);
      min-height: 100vh; padding: 16px 16px 84px;
    }
    .panel {
      background: var(--card); border: 1px solid var(--border);
      border-radius: 20px; padding: 14px; margin-bottom: 12px;
      box-shadow: 0 0 24px var(--glow);
    }
    .top { display: flex; justify-content: space-between; align-items: center; gap: 10px; }
    .badge { font-size: 12px; color: #e9d5ff; }
    .row { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 10px; }
    button {
      border: 0; border-radius: 13px; padding: 11px 14px;
      font-weight: 600; font-size: 13px; color: #fff;
      background: rgba(0,0,0,0.38); border: 1px solid var(--border);
    }
    #start { background: #22c55e; color: #05210e; border: 0; }
    #stop { background: #ef4444; border: 0; }
    .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }
    .tile {
      background: var(--card); border: 1px solid var(--border);
      border-radius: 16px; padding: 12px; text-align: left;
    }
    .tile b { display: block; font-size: 13px; }
    .tile span { font-size: 11px; color: #cbd5e1; }
    #log {
      white-space: pre-wrap; min-height: 150px; font-size: 13px;
      background: rgba(0,0,0,0.45); border: 1px solid var(--border);
      border-radius: 16px; padding: 12px;
    }
    .nav {
      position: fixed; left: 0; right: 0; bottom: 0; display: flex;
      justify-content: space-around; padding: 10px;
      background: rgba(10,7,20,0.94); border-top: 1px solid var(--border);
    }
  </style>
</head>
<body>
  <div class="panel top">
    <div>
      <div style="font-size:18px;font-weight:700;">Maya AI</div>
      <div class="badge" id="status">Idle • Ready</div>
    </div>
    <button id="loopBtn">Auto Loop: ON</button>
  </div>

  <div class="panel">
    <div class="row" style="margin-top:0;">
      <button id="start">Start Call</button>
      <button id="stop">End Call</button>
      <button onclick="setTheme('')">Purple Glass</button>
      <button onclick="setTheme('rose')">Rose Velvet</button>
      <button onclick="setTheme('neon')">Midnight Neon</button>
    </div>
  </div>

  <div class="grid" style="margin-bottom:12px;">
    <button class="tile" onclick="sendMsg('ek gaana bajao', 'music')">
      <b>Music Mode</b><span>YouTube search trigger</span>
    </button>
    <button class="tile" onclick="sendMsg('phone call dialer signal', 'call')">
      <b>Call Signal</b><span>Dialer intent test</span>
    </button>
    <button class="tile" onclick="sendMsg('ek simple landing page ka code do', 'web')">
      <b>Web Builder</b><span>HTML/CSS starter</span>
    </button>
    <button class="tile" onclick="sendMsg('android app screen idea aur layout do', 'app')">
      <b>App Builder</b><span>UI & features plan</span>
    </button>
  </div>

  <div id="log"></div>

  <div class="nav">
    <span onclick="setTheme('')">Home</span>
    <span onclick="document.getElementById('start').click()">Voice</span>
    <span onclick="setTheme('neon')">Neon</span>
  </div>

  <script>
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    const rec = SpeechRec ? new SpeechRec() : null;
    const hasTTS = typeof window.speechSynthesis !== "undefined" && typeof SpeechSynthesisUtterance !== "undefined";
    let inCall = false, speaking = false, autoLoop = true;
    const statusEl = document.getElementById("status");
    const logEl = document.getElementById("log");
    const log = (t) => { logEl.textContent = t + "\\n" + logEl.textContent; };

    function setTheme(name) { document.body.className = name; }

    document.getElementById("loopBtn").onclick = (e) => {
      autoLoop = !autoLoop;
      e.target.textContent = "Auto Loop: " + (autoLoop ? "ON" : "OFF");
    };

    function restartListen() {
      if (!rec || !inCall || speaking || !autoLoop) return;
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

    async function sendMsg(msg, mode = "companion") {
      log("Tum: " + msg);
      statusEl.textContent = "Soch rahi hoon...";
      try {
        const r = await fetch("/companion", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ message: msg, mode })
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
      rec.onresult = (e) => sendMsg(e.results[0][0].transcript, "voice");
      rec.onerror = rec.onend = () => { if (inCall && !speaking && autoLoop) setTimeout(restartListen, 500); };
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

def ask_gemini(prompt: str, mode: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return "GEMINI_API_KEY Render Environment mein set nahi hai."
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = {
        "system_instruction": {"parts": [{"text": f"Tum Maya ho. Mode: {mode}. Hinglish mein short, natural jawab do."}]},
        "contents": [{"parts": [{"text": prompt}]}]
    }
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
    return "".join(p.get("text", "") for p in parts).strip() or "Dobara bolo."

@app.get("/", response_class=HTMLResponse)
def home():
    return HTML_PAGE

@app.post("/companion")
def companion(req: ChatRequest):
    msg = req.message.strip()
    low = msg.lower()
    action = None
    if req.mode == "music" or "gaana" in low or "song" in low:
        action = {"type": "play_song", "query": msg}
    elif req.mode == "call" or "call" in low or "phone" in low:
        action = {"type": "dial", "query": msg}
    try:
        reply = ask_gemini(msg, req.mode)
    except Exception as e:
        reply = f"Gemini error: {e}"
    return {"reply": reply, "action": action}
