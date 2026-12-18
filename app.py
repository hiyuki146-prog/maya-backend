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
      --bg1: #160c2b; --bg2: #06040d; --accent: #8b5cf6; --cyan: #22d3ee;
      --pink: #ec4899; --card: rgba(255,255,255,0.06); --border: rgba(196,181,253,0.22);
    }
    body.rose { --bg1: #2b0b1d; --accent: #ec4899; --border: rgba(249,168,212,0.28); }
    body.neon { --bg1: #061c2c; --accent: #22d3ee; --border: rgba(103,232,249,0.28); }
    * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
    body {
      margin: 0; font-family: system-ui, -apple-system, sans-serif; color: #fff;
      background: radial-gradient(circle at top, var(--bg1), var(--bg2) 72%);
      min-height: 100vh; padding: 14px 14px 92px;
    }
    .topbar { display: flex; justify-content: space-between; align-items: center; padding: 4px 2px 14px; }
    .brand { font-size: 20px; font-weight: 800; letter-spacing: 0.6px; }
    .brand span { color: var(--accent); }
    .sub { font-size: 11px; color: #cbd5e1; margin-top: 2px; }
    .pill {
      padding: 6px 11px; border-radius: 999px; font-size: 11px; font-weight: 600;
      background: rgba(34,197,94,0.18); border: 1px solid rgba(34,197,94,0.45); color: #86efac;
    }
    .orb-wrap { display: flex; flex-direction: column; align-items: center; padding: 24px 0 18px; }
    .mic-orb {
      width: 142px; height: 142px; border-radius: 50%;
      background: radial-gradient(circle at 30% 30%, #2e1a5e, #0d071c 70%);
      border: 2px solid var(--accent);
      box-shadow: 0 0 38px rgba(139,92,246,0.55), inset 0 0 24px rgba(34,211,238,0.25);
      display: grid; place-items: center; cursor: pointer; transition: 0.2s;
      font-size: 46px;
    }
    .mic-orb:active { transform: scale(0.95); }
    .tap-txt { margin-top: 14px; font-size: 16px; font-weight: 600; color: #e2e8f0; }
    .ask-bar {
      display: flex; gap: 8px; align-items: center; margin-top: 12px;
      background: var(--card); border: 1px solid var(--border); border-radius: 16px; padding: 6px 6px 6px 12px;
    }
    .ask-bar input {
      flex: 1; background: transparent; border: 0; color: #fff; font-size: 14px; outline: none;
    }
    .send-btn {
      width: 42px; height: 42px; border-radius: 12px; border: 0; color: #fff;
      background: linear-gradient(135deg, var(--accent), var(--pink)); font-size: 18px; cursor: pointer;
    }
    .grid3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 9px; margin-top: 14px; }
    .qcard {
      background: var(--card); border: 1px solid var(--border); border-radius: 16px;
      padding: 14px 10px; text-align: center; cursor: pointer; color: #fff;
    }
    .qcard b { display: block; font-size: 13px; margin-top: 6px; }
    .qcard span { font-size: 10px; color: #cbd5e1; }
    .panel {
      background: var(--card); border: 1px solid var(--border);
      border-radius: 18px; padding: 14px; margin-bottom: 12px;
    }
    .sec-title { font-size: 11px; letter-spacing: 1px; color: #a78bfa; margin: 14px 4px 8px; font-weight: 700; }
    .srow {
      display: flex; justify-content: space-between; align-items: center;
      padding: 12px 0; border-bottom: 1px solid rgba(255,255,255,0.07);
    }
    .srow:last-child { border-bottom: 0; }
    .srow b { display: block; font-size: 14px; }
    .srow small { font-size: 11px; color: #94a3b8; }
    .btn {
      border: 1px solid var(--border); background: rgba(0,0,0,0.4); color: #fff;
      padding: 8px 12px; border-radius: 10px; font-size: 12px; font-weight: 600; cursor: pointer;
    }
    .switch {
      width: 44px; height: 24px; border-radius: 99px; background: #334155;
      position: relative; cursor: pointer; border: 0; transition: 0.2s;
    }
    .switch.on { background: var(--accent); }
    .switch::after {
      content: ""; position: absolute; width: 18px; height: 18px; border-radius: 50%;
      background: #fff; top: 3px; left: 3px; transition: 0.2s;
    }
    .switch.on::after { left: 23px; }
    .chat-list { display: flex; flex-direction: column; gap: 10px; min-height: 55vh; }
    .msg { max-width: 82%; padding: 11px 14px; border-radius: 16px; font-size: 14px; line-height: 1.4; }
    .msg.user { align-self: flex-end; background: var(--accent); border-bottom-right-radius: 4px; }
    .msg.bot { align-self: flex-start; background: var(--card); border: 1px solid var(--border); border-bottom-left-radius: 4px; }
    .hitem { padding: 12px; border-radius: 14px; background: var(--card); border: 1px solid var(--border); margin-bottom: 8px; }
    .hidden { display: none !important; }
    .nav {
      position: fixed; left: 10px; right: 10px; bottom: 10px; height: 64px;
      background: rgba(14,10,28,0.95); border: 1px solid var(--border); border-radius: 22px;
      display: flex; justify-content: space-around; align-items: center; backdrop-filter: blur(10px);
    }
    .nbtn { text-align: center; font-size: 11px; color: #94a3b8; cursor: pointer; min-width: 52px; }
    .nbtn.active { color: #fb923c; font-weight: 700; }
    .nbtn span { display: block; font-size: 18px; margin-bottom: 2px; }
    .ncenter {
      width: 54px; height: 54px; border-radius: 50%; margin-top: -22px;
      background: linear-gradient(135deg, var(--accent), var(--pink));
      border: 3px solid #0b0718; display: grid; place-items: center; font-size: 22px; cursor: pointer;
    }
    .voice-overlay {
      position: fixed; inset: 0; z-index: 99;
      background: radial-gradient(circle at center, #1d113a, #05030a 75%);
      display: flex; flex-direction: column; justify-content: space-between; align-items: center;
      padding: 36px 20px 44px;
    }
    .galaxy {
      width: 190px; height: 190px; border-radius: 50%;
      background: radial-gradient(circle, #67e8f9 0%, #3b82f6 28%, #1e1b4b 68%, transparent 72%);
      box-shadow: 0 0 60px rgba(34,211,238,0.6);
      animation: pulse 2.2s infinite ease-in-out;
    }
    .galaxy.thinking {
      background: radial-gradient(circle, #f9a8d4 0%, #a855f7 32%, #1e1b4b 68%, transparent 72%);
      box-shadow: 0 0 65px rgba(236,72,153,0.65);
    }
    .galaxy.speaking {
      background: radial-gradient(circle, #fde68a 0%, #fb7185 34%, #1e1b4b 68%, transparent 72%);
      box-shadow: 0 0 65px rgba(251,146,60,0.65);
    }
    @keyframes pulse { 0%,100% { transform: scale(1); } 50% { transform: scale(1.07); } }
    .vcontrols { display: flex; gap: 28px; align-items: center; }
    .vbtn {
      width: 62px; height: 62px; border-radius: 50%; border: 0; color: #fff;
      background: rgba(255,255,255,0.12); font-size: 20px; cursor: pointer;
    }
    .vbtn.end { width: 70px; height: 70px; background: #ef4444; font-size: 24px; }
  </style>
</head>
<body>
  <div class="topbar">
    <div>
      <div class="brand">MAYA <span>AI</span></div>
      <div class="sub">Your Personal Jarvis Assistant</div>
    </div>
    <div class="pill" id="apiBadge">Checking...</div>
  </div>

  <!-- HOME -->
  <div id="tab-home">
    <div class="orb-wrap">
      <div class="mic-orb" onclick="openVoice()">🎤</div>
      <div class="tap-txt" id="homeStatus">Tap to Talk</div>
    </div>

    <div class="ask-bar">
      <input id="homeInput" placeholder="Ask me anything..." />
      <button class="send-btn" onclick="sendFrom('homeInput')">➤</button>
    </div>

    <div class="grid3">
      <button class="qcard" onclick="switchTab('chat')">💬<b>Chat</b><span>Instant answers</span></button>
      <button class="qcard" onclick="sendMsg('ek gaana bajao', 'music')">🎵<b>Music</b><span>YouTube play</span></button>
      <button class="qcard" onclick="sendMsg('ek simple website code do', 'write')">📝<b>Write</b><span>Notes & code</span></button>
    </div>

    <div class="panel" style="margin-top:12px;">
      <div style="font-size:12px;color:#cbd5e1;margin-bottom:8px;">Quick Phone Control</div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <button class="btn" onclick="runAction('whatsapp')">WhatsApp</button>
        <button class="btn" onclick="runAction('dial')">Call Dialer</button>
        <button class="btn" onclick="sendMsg('Arijit Singh song', 'music')">YouTube Song</button>
      </div>
    </div>
  </div>

  <!-- CHAT -->
  <div id="tab-chat" class="hidden">
    <div class="chat-list" id="chatList"></div>
    <div class="ask-bar" style="position:sticky;bottom:82px;background:#120b24;">
      <input id="chatInput" placeholder="Message Maya..." />
      <button class="send-btn" onclick="sendFrom('chatInput')">➤</button>
    </div>
  </div>

  <!-- HISTORY -->
  <div id="tab-history" class="hidden">
    <div class="ask-bar" style="margin-top:0;margin-bottom:12px;">
      <input id="histSearch" placeholder="Search conversations..." oninput="renderHistory()" />
    </div>
    <div id="histList"></div>
  </div>

  <!-- SETTINGS -->
  <div id="tab-settings" class="hidden">
    <div class="sec-title">AI SETTINGS</div>
    <div class="panel">
      <div class="srow">
        <div><b>Connections</b><small>Gemini API (Render Env)</small></div>
        <div class="pill" id="connPill">Ready</div>
      </div>
      <div class="srow">
        <div><b>Voice & Language</b><small>Hindi / Hinglish / English</small></div>
        <select id="langSel" class="btn">
          <option value="hi-IN">hi-IN</option>
          <option value="en-IN">en-IN</option>
        </select>
      </div>
      <div class="srow">
        <div><b>Auto Voice Loop</b><small>Bolne ke baad wapas suno</small></div>
        <button id="swLoop" class="switch on" onclick="toggleLoop()"></button>
      </div>
      <div class="srow">
        <div><b>Chats & Memory</b><small id="memCount">0 saved messages</small></div>
        <button class="btn" onclick="clearHistory()">Clear</button>
      </div>
    </div>

    <div class="sec-title">APP SETTINGS</div>
    <div class="panel">
      <div class="srow">
        <div><b>Look & Feel</b><small>Theme switch</small></div>
        <div style="display:flex;gap:5px;">
          <button class="btn" onclick="setTheme('')">Galaxy</button>
          <button class="btn" onclick="setTheme('rose')">Rose</button>
          <button class="btn" onclick="setTheme('neon')">Neon</button>
        </div>
      </div>
      <div class="srow">
        <div><b>Keep Screen Awake</b><small>Listening ke time screen on</small></div>
        <button id="swWake" class="switch" onclick="toggleWake()"></button>
      </div>
      <div class="srow">
        <div><b>Test Voice</b><small>Maya ki awaaz check karo</small></div>
        <button class="btn" onclick="speak('Haan boss, Maya AI ready hai!')">Speak</button>
      </div>
    </div>
  </div>

  <!-- JARVIS VOICE OVERLAY -->
  <div id="voiceOverlay" class="voice-overlay hidden">
    <div style="font-size:22px;font-weight:700;">Maya AI</div>
    <div style="text-align:center;">
      <div id="galaxyOrb" class="galaxy"></div>
      <div id="vStatus" style="margin-top:26px;font-size:18px;font-weight:600;">Maya is listening...</div>
      <div id="vText" style="margin-top:8px;font-size:13px;color:#cbd5e1;max-width:290px;">Tap button or speak now</div>
    </div>
    <div class="vcontrols">
      <button class="vbtn" id="muteBtn" onclick="toggleMute()">🎤</button>
      <button class="vbtn end" onclick="closeVoice(true)">✕</button>
      <button class="vbtn" onclick="closeVoice(false)">⌄</button>
    </div>
  </div>

  <!-- BOTTOM NAV -->
  <div class="nav">
    <div class="nbtn active" id="nav-home" onclick="switchTab('home')"><span>⌂</span>Home</div>
    <div class="nbtn" id="nav-chat" onclick="switchTab('chat')"><span>💬</span>Chat</div>
    <div class="ncenter" onclick="openVoice()">🎤</div>
    <div class="nbtn" id="nav-history" onclick="switchTab('history')"><span>🕒</span>History</div>
    <div class="nbtn" id="nav-settings" onclick="switchTab('settings')"><span>⚙</span>Settings</div>
  </div>

  <script>
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    const rec = SpeechRec ? new SpeechRec() : null;
    const hasTTS = typeof window.speechSynthesis !== "undefined" && typeof SpeechSynthesisUtterance !== "undefined";
    let inCall = false, speaking = false, muted = false, autoLoop = true, wakeLock = null;
    let history = JSON.parse(localStorage.getItem("maya_hist") || "[]");

    fetch("/health").then(r => r.json()).then(d => {
      const ok = d.gemini_configured;
      document.getElementById("apiBadge").textContent = ok ? "Online" : "No Key";
      document.getElementById("connPill").textContent = ok ? "Ready" : "Key Missing";
      if (!ok) {
        document.getElementById("apiBadge").style.background = "rgba(239,68,68,0.2)";
        document.getElementById("apiBadge").style.color = "#fca5a5";
        document.getElementById("connPill").style.color = "#fca5a5";
      }
    }).catch(() => {});

    function switchTab(t) {
      ["home","chat","history","settings"].forEach(k => {
        document.getElementById("tab-" + k).classList.toggle("hidden", k !== t);
        document.getElementById("nav-" + k).classList.toggle("active", k === t);
      });
      if (t === "chat") renderChat();
      if (t === "history") renderHistory();
      if (t === "settings") document.getElementById("memCount").textContent = history.length + " saved messages";
    }
    function setTheme(name) { document.body.className = name; }
    function toggleLoop() {
      autoLoop = !autoLoop;
      document.getElementById("swLoop").classList.toggle("on", autoLoop);
    }
    async function toggleWake() {
      const sw = document.getElementById("swWake");
      try {
        if (!wakeLock && "wakeLock" in navigator) {
          wakeLock = await navigator.wakeLock.request("screen");
          sw.classList.add("on");
        } else if (wakeLock) {
          await wakeLock.release(); wakeLock = null; sw.classList.remove("on");
        }
      } catch (_) {}
    }
    function saveMsg(role, text) {
      history.push({ role, text, time: new Date().toLocaleTimeString([], {hour:"2-digit", minute:"2-digit"}) });
      localStorage.setItem("maya_hist", JSON.stringify(history.slice(-100)));
      renderChat();
    }
    function renderChat() {
      const el = document.getElementById("chatList");
      el.innerHTML = history.map(m => `<div class="msg ${m.role === 'user' ? 'user' : 'bot'}">${m.text}</div>`).join("") || `<div class="msg bot">Hey Boss, main Maya hoon! Kya madad karoon?</div>`;
      window.scrollTo(0, document.body.scrollHeight);
    }
    function renderHistory() {
      const q = (document.getElementById("histSearch").value || "").toLowerCase();
      const el = document.getElementById("histList");
      const items = history.slice().reverse().filter(m => m.text.toLowerCase().includes(q));
      el.innerHTML = items.map(m => `<div class="hitem"><b>${m.role === 'user' ? 'You' : 'Maya'}</b> <small style="color:#94a3b8;float:right;">${m.time}</small><div style="font-size:13px;margin-top:4px;">${m.text}</div></div>`).join("") || `<div class="hitem">No conversations yet.</div>`;
    }
    function clearHistory() { history = []; localStorage.removeItem("maya_hist"); renderChat(); renderHistory(); document.getElementById("memCount").textContent = "0 saved messages"; }

    function setOrbState(state, txt) {
      const orb = document.getElementById("galaxyOrb");
      orb.className = "galaxy " + (state || "");
      document.getElementById("vStatus").textContent = txt;
      document.getElementById("homeStatus").textContent = txt;
    }

    function openVoice() {
      document.getElementById("voiceOverlay").classList.remove("hidden");
      inCall = true; muted = false; speaking = false;
      startListen();
    }
    function closeVoice(stopAll) {
      document.getElementById("voiceOverlay").classList.add("hidden");
      if (stopAll) {
        inCall = false; speaking = false;
        try { window.speechSynthesis && window.speechSynthesis.cancel(); } catch (_) {}
        try { rec && rec.stop(); } catch (_) {}
        setOrbState("", "Tap to Talk");
      }
    }
    function toggleMute() {
      muted = !muted;
      document.getElementById("muteBtn").textContent = muted ? "🔇" : "🎤";
      if (muted) { try { rec && rec.stop(); } catch (_) {} setOrbState("", "Muted"); }
      else startListen();
    }
    function startListen() {
      if (!rec || !inCall || speaking || muted) return;
      rec.lang = document.getElementById("langSel").value;
      try { rec.start(); } catch (_) {}
    }

    function speak(text) {
      if (!hasTTS) { startListen(); return; }
      speaking = true;
      setOrbState("speaking", "Maya is speaking...");
      try { window.speechSynthesis.cancel(); } catch (_) {}
      try {
        const u = new SpeechSynthesisUtterance(text);
        u.lang = document.getElementById("langSel").value;
        u.onend = u.onerror = () => {
          speaking = false;
          if (inCall && autoLoop && !muted) startListen();
          else setOrbState("", "Tap to Talk");
        };
        window.speechSynthesis.speak(u);
      } catch (_) { speaking = false; }
    }

    function runAction(type, query = "") {
      if (type === "whatsapp") window.location.href = "https://wa.me/";
      else if (type === "dial") window.location.href = "tel:";
      else if (type === "play_song") window.open("https://www.youtube.com/results?search_query=" + encodeURIComponent(query), "_blank");
    }

    async function sendMsg(msg, mode = "companion") {
      if (!msg.trim()) return;
      saveMsg("user", msg);
      document.getElementById("vText").textContent = "You: " + msg;
      setOrbState("thinking", "Maya is thinking...");
      try {
        const r = await fetch("/companion", {
          method: "POST", headers: {"Content-Type": "application/json"},
          body: JSON.stringify({ message: msg, mode })
        });
        const d = await r.json();
        saveMsg("bot", d.reply);
        document.getElementById("vText").textContent = d.reply;
        if (d.action) runAction(d.action.type, d.action.query || msg);
        speak(d.reply);
      } catch (e) {
        saveMsg("bot", "Error: " + e.message);
        setOrbState("", "Connection error");
      }
    }

    function sendFrom(id) {
      const inp = document.getElementById(id);
      const val = inp.value; inp.value = "";
      if (id === "homeInput") switchTab("chat");
      sendMsg(val, "text");
    }

    if (rec) {
      rec.interimResults = false;
      rec.onstart = () => { if (!speaking) setOrbState("", "Maya is listening..."); };
      rec.onresult = (e) => sendMsg(e.results[0][0].transcript, "voice");
      rec.onerror = rec.onend = () => { if (inCall && !speaking && autoLoop && !muted) setTimeout(startListen, 500); };
    }
    renderChat();
  </script>
</body>
</html>"""

def ask_gemini(prompt: str, mode: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return "GEMINI_API_KEY Render Environment mein set nahi hai. Render dashboard mein key add karke redeploy karo."
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = {
        "system_instruction": {"parts": [{"text": f"Tum Maya ho, ek smart Jarvis-style personal AI assistant. Mode: {mode}. Hinglish mein short, natural aur helpful jawab do."}]},
        "contents": [{"parts": [{"text": prompt}]}]
    }
    req = urllib.request.Request(
        url, data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}, method="POST"
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
    return "".join(p.get("text", "") for p in parts).strip() or "Dobara bolo boss."

@app.get("/", response_class=HTMLResponse)
def home():
    return HTML_PAGE

@app.get("/health")
def health():
    return {"status": "ok", "gemini_configured": bool(os.getenv("GEMINI_API_KEY", "").strip())}

@app.post("/companion")
def companion(req: ChatRequest):
    msg = req.message.strip()
    low = msg.lower()
    action = None
    if any(k in low for k in ["whatsapp", "व्हाट्सएप", "व्हाट्सऐप", "वाट्सअप"]):
        action = {"type": "whatsapp", "query": msg}
    elif req.mode == "music" or any(k in low for k in ["gaana", "song", "music", "गाना", "सॉन्ग"]):
        action = {"type": "play_song", "query": msg}
    elif req.mode == "call" or any(k in low for k in ["call", "phone", "कॉल", "फोन"]):
        action = {"type": "dial", "query": msg}
    try:
        reply = ask_gemini(msg, req.mode)
    except Exception as e:
        reply = f"Gemini error: {e}"
    return {"reply": reply, "action": action}
