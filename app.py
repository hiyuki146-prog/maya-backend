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
    :root {
      --bg1: #160926;
      --bg2: #090612;
      --accent: #a855f7;
      --glow: rgba(168, 85, 247, 0.35);
      --card: rgba(255, 255, 255, 0.06);
      --border: rgba(216, 180, 254, 0.28);
    }
    body.rose {
      --bg1: #2b0c1d;
      --accent: #ec4899;
      --glow: rgba(236, 72, 153, 0.38);
      --border: rgba(249, 168, 212, 0.32);
    }
    body.neon {
      --bg1: #07192b;
      --accent: #22d3ee;
      --glow: rgba(34, 211, 238, 0.35);
      --border: rgba(103, 232, 249, 0.32);
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: system-ui, -apple-system, sans-serif;
      color: #fff;
      background: radial-gradient(circle at top, var(--bg1), var(--bg2) 70%);
      min-height: 100vh;
      padding: 16px 16px 82px;
    }
    .top {
      display: flex; align-items: center; justify-content: space-between;
      padding: 12px 14px; border-radius: 18px;
      background: var(--card); border: 1px solid var(--border);
      box-shadow: 0 0 24px var(--glow);
    }
    .brand { display: flex; align-items: center; gap: 12px; }
    .avatar {
      width: 46px; height: 46px; border-radius: 50%;
      background: linear-gradient(135deg, var(--accent), #f472b6);
      display: grid; place-items: center; font-weight: 700;
    }
    .sub { font-size: 12px; color: #d8b4fe; }
    .pill {
      padding: 7px 12px; border-radius: 999px; border: 1px solid var(--border);
      background: rgba(0,0,0,0.35); color: #fff; font-size: 12px;
    }
    .hero {
      margin-top: 14px; padding: 18px; border-radius: 22px;
      background: var(--card); border: 1px solid var(--border);
      text-align: center; box-shadow: 0 0 28px var(--glow);
    }
    .status { font-size: 14px; color: #f0abfc; margin-bottom: 12px; }
    .call-row { display: flex; gap: 10px; justify-content: center; flex-wrap: wrap; }
    button {
      border: 0; border-radius: 14px; padding: 12px 18px;
      font-size: 15px; font-weight: 600; cursor: pointer;
    }
    #start { background: linear-gradient(90deg, #22c55e, #4ade80); color: #06210f; }
    #stop { background: linear-gradient(90deg, #ef4444, #fb7185); color: #fff; }
    .grid {
      display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 14px;
    }
    .card {
      padding: 14px; border-radius: 18px; background: var(--card);
      border: 1px solid var(--border);
    }
    .card-title { font-size: 13px; font-weight: 600; }
    .card-sub { font-size: 11px; color: #cbd5e1; margin-top: 4px; }
    .themes { display: flex; gap: 8px; margin-top: 14px; }
    .tbtn {
      flex: 1; padding: 10px 8px; font-size: 12px; color: #fff;
      background: rgba(0,0,0,0.35); border: 1px solid var(--border);
    }
    #log {
      margin-top: 14px; padding: 14px; border-radius: 18px;
      background: rgba(0,0,0,0.45); border: 1px solid var(--border);
      white-space: pre-wrap; min-height: 120px; font-size: 13px;
    }
    .nav {
      position: fixed; left: 0; right: 0; bottom: 0;
      display: flex; justify-content: space-around; padding: 10px;
      background: rgba(12, 8, 22, 0.92); border-top: 1px solid var(--border);
    }
    .nav span { font-size: 13px; color: #e9d5ff; }
  </style>
</head>
<body>
  <div class="top">
    <div class="brand">
      <div class="avatar">M</div>
      <div>
        <div style="font-weight:700;">Maya AI</div>
        <div class="sub">Online Verified • Voice Ready</div>
      </div>
    </div>
    <button class="pill" id="voiceMode">Auto Loop: ON</button>
  </div>

  <div class="hero">
    <div class="status" id="status">Idle • Tap Start Call</div>
    <div class="call-row">
      <button id="start">Start Call</button>
      <button id="stop">End Call</button>
    </div>
  </div>

  <div class="themes">
    <button class="tbtn" onclick="setTheme('')">Purple Glass</button>
    <button class="tbtn" onclick="setTheme('rose')">Rose Velvet</button>
    <button class="tbtn" onclick="setTheme('neon')">Midnight Neon</button>
  </div>

  <div class="grid">
    <div class="card" onclick="quickSay('ek gaana bajao')">
      <div class="card-title">Music Mode</div>
      <div class="card-sub">YouTube search trigger</div>
    </div>
    <div class="card" onclick="quickSay('phone call karo')">
      <div class="card-title">Call Signal</div>
      <div class="card-sub">Dialer intent test</div>
    </div>
  </div>

  <div id="log"></div>

  <div class="nav">
    <span>Home</span>
    <span>Voice</span>
    <span>Themes</span>
  </div>

  <script>
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    const rec = SpeechRec ? new SpeechRec() : null;
    let inCall = false, speaking = false, autoLoop = true;
    const statusEl = document.getElementById("status");
    const logEl = document.getElementById("log");
    const log = (t) => { logEl.textContent = t + "\\n" + logEl.textContent; };

    function setTheme(name) {
      document.body.className = name;
    }

    document.getElementById("voiceMode").onclick = (e) => {
      autoLoop = !autoLoop;
      e.target.textContent = "Auto Loop: " + (autoLoop ? "ON" : "OFF");
    };

    function restartListen() {
      if (!rec || !inCall || speaking || !autoLoop) return;
      try { rec.start(); } catch (_) {}
    }

    function speak(text) {
      speaking = true;
      statusEl.textContent = "Bol rahi hoon...";
      window.speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(text);
      u.lang = "hi-IN";
      u.pitch = 1.15;
      u.onend = u.onerror = () => { speaking = false; restartListen(); };
      window.speechSynthesis.speak(u);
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
      } catch (err) {
        log("Error: " + err.message);
        restartListen();
      }
    }

    function quickSay(msg) { sendMsg(msg); }

    if (rec) {
      rec.lang = "hi-IN";
      rec.interimResults = false;
      rec.onstart = () => { if (!speaking) statusEl.textContent = "Sun rahi hoon..."; };
      rec.onresult = (e) => sendMsg(e.results[0][0].transcript);
      rec.onerror = rec.onend = () => {
        if (inCall && !speaking && autoLoop) setTimeout(restartListen, 500);
      };
    }

    document.getElementById("start").onclick = () => {
      if (!rec) return alert("Is WebView mein SpeechRecognition support nahi hai.");
      inCall = true; speaking = false; restartListen();
    };
    document.getElementById("stop").onclick = () => {
      inCall = false; speaking = false;
      window.speechSynthesis.cancel();
      try { rec && rec.stop(); } catch (_) {}
      statusEl.textContent = "Call ended";
    };
  </script>
</body>
</html>"""

@app.get("/", response_class=HTMLResponse)
def home():
    return HTML_PAGE

@app.post("/companion")
def companion(req: ChatRequest):
    msg = req.message.lower()
    if "gaana" in msg or "song" in msg:
        return {"reply": "Haan, gaana chala rahi hoon.", "action": {"type": "play_song", "query": req.message}}
    if "call" in msg or "phone" in msg:
        return {"reply": "Dialer signal bhej diya hai.", "action": {"type": "dial", "query": req.message}}
    return {"reply": "Main sun rahi hoon, batao kya karna hai?", "action": None}
