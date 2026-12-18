import json
import os
import urllib.request
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse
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
    api_key: str = ""

class KeyRequest(BaseModel):
    api_key: str

def discover_models(api_key: str):
    models = []
    for ver in ("v1beta", "v1"):
        try:
            url = f"https://generativelanguage.googleapis.com/{ver}/models?key={api_key}"
            with urllib.request.urlopen(url, timeout=12) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            for m in data.get("models", []):
                methods = m.get("supportedGenerationMethods", [])
                if "generateContent" in methods:
                    name = m.get("name", "").replace("models/", "")
                    if name:
                        models.append((ver, name))
        except Exception:
            pass
    fallback = [
        ("v1beta", "gemini-2.0-flash"),
        ("v1beta", "gemini-1.5-flash"),
        ("v1", "gemini-1.5-flash"),
    ]
    seen = set()
    ordered = []
    for item in models + fallback:
        if item not in seen:
            seen.add(item)
            ordered.append(item)
    return ordered

def call_gemini(prompt: str, mode: str, api_key: str):
    last_err = "Invalid API key"
    for ver, model in discover_models(api_key):
        try:
            url = f"https://generativelanguage.googleapis.com/{ver}/models/{model}:generateContent?key={api_key}"
            payload = {
                "system_instruction": {"parts": [{"text": f"Tum Maya ho, smart Jarvis assistant. Mode: {mode}. Hinglish mein short, natural jawab do."}]},
                "contents": [{"parts": [{"text": prompt}]}]
            }
            req = urllib.request.Request(
                url, data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"}, method="POST"
            )
            with urllib.request.urlopen(req, timeout=16) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
            txt = "".join(p.get("text", "") for p in parts).strip()
            if txt:
                return txt, model
        except Exception as e:
            last_err = str(e)
    raise RuntimeError(last_err)

HTML_PAGE = """<!DOCTYPE html>
<html lang="hi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0" />
  <title>Maya AI</title>
  <style>
    :root {
      --bg1: #f7f5ff; --bg2: #e6e0f5; --text: #1b1729; --sub: #5b5370;
      --accent: #7c3aed; --pink: #ec4899; --card: rgba(255,255,255,0.74);
      --border: rgba(124,58,237,0.22); --rgb-speed: 3.5s; --rgb-width: 3px; --rgb-radius: 22px;
    }
    body.galaxy {
      --bg1: #160c2b; --bg2: #06040d; --text: #f8fafc; --sub: #cbd5e1;
      --accent: #8b5cf6; --card: rgba(255,255,255,0.08); --border: rgba(196,181,253,0.28);
    }
    body.rose {
      --bg1: #2b0b1d; --bg2: #0d0409; --text: #fff1f2; --sub: #f9a8d4;
      --accent: #ec4899; --card: rgba(255,255,255,0.09); --border: rgba(249,168,212,0.32);
    }
    body.neon {
      --bg1: #061c2c; --bg2: #030a12; --text: #ecfeff; --sub: #67e8f9;
      --accent: #22d3ee; --card: rgba(255,255,255,0.08); --border: rgba(103,232,249,0.32);
    }
    * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
    html, body { width: 100%; max-width: 100vw; overflow-x: clip; }
    body {
      margin: 0; font-family: system-ui, -apple-system, sans-serif; color: var(--text);
      background: radial-gradient(circle at top, var(--bg1), var(--bg2) 78%);
      min-height: 100vh; padding: 14px 12px 104px;
    }

    /* Overlay RGB border matching screen shape */
    .rgb-overlay {
      position: fixed; inset: 0; pointer-events: none; z-index: 80;
      border-radius: var(--rgb-radius); padding: var(--rgb-width);
      background: linear-gradient(90deg, #ff0080, #7928ca, #0070f3, #00dfd8, #ff0080);
      background-size: 300% 300%;
      animation: rgbFlow var(--rgb-speed) linear infinite;
      -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
      -webkit-mask-composite: xor; mask-composite: exclude;
    }
    body.rgb-off .rgb-overlay { display: none; }
    @keyframes rgbFlow { 0% { background-position: 0% 50%; } 100% { background-position: 300% 50%; } }

    /* 3s Welcome Splash */
    .splash {
      position: fixed; inset: 0; z-index: 200;
      background: radial-gradient(circle at center, #2b1047, #080412 75%);
      display: flex; flex-direction: column; justify-content: center; align-items: center;
      color: #fff; transition: opacity 0.45s ease;
    }
    .splash.hide { opacity: 0; pointer-events: none; }
    .ring-spin {
      border-radius: 50%; padding: 4px;
      background: conic-gradient(#ff0080, #00dfd8, #8b5cf6, #ff0080);
      animation: spin 3s linear infinite;
    }
    .ring-spin img { width: 100%; height: 100%; border-radius: 50%; object-fit: cover; display: block; }
    @keyframes spin { to { transform: rotate(360deg); } }

    .topbar { display: flex; justify-content: space-between; align-items: center; gap: 8px; padding: 2px 2px 12px; }
    .profile-row { display: flex; align-items: center; gap: 10px; min-width: 0; }
    .dp-wrap { position: relative; width: 42px; height: 42px; flex-shrink: 0; }
    .dp-wrap img { width: 100%; height: 100%; border-radius: 50%; object-fit: cover; border: 2px solid var(--accent); }
    .status-dot {
      position: absolute; right: 0; bottom: 0; width: 12px; height: 12px; border-radius: 50%;
      background: #22c55e; border: 2px solid #fff; box-shadow: 0 0 8px #22c55e;
    }
    .status-dot.offline { background: #ef4444; box-shadow: none; }
    .brand { font-size: 19px; font-weight: 800; line-height: 1.1; }
    .brand span { color: var(--accent); }
    .sub { font-size: 11px; color: var(--sub); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
    .pill {
      padding: 6px 10px; border-radius: 999px; font-size: 11px; font-weight: 700; flex-shrink: 0;
      background: rgba(34,197,94,0.16); border: 1px solid rgba(34,197,94,0.45); color: #16a34a;
    }

    .orb-wrap { display: flex; flex-direction: column; align-items: center; padding: 14px 0 12px; }
    .call-ring { width: 152px; height: 152px; }
    .tap-txt { margin-top: 10px; font-size: 15px; font-weight: 700; }
    .signal-bars { display: flex; gap: 4px; height: 14px; align-items: flex-end; margin-top: 6px; }
    .signal-bars i {
      display: block; width: 4px; height: 6px; border-radius: 3px; background: var(--accent);
      animation: wave 1s ease-in-out infinite;
    }
    .signal-bars i:nth-child(2) { animation-delay: 0.15s; height: 11px; }
    .signal-bars i:nth-child(3) { animation-delay: 0.3s; height: 14px; }
    .signal-bars i:nth-child(4) { animation-delay: 0.45s; height: 9px; }
    @keyframes wave { 0%,100% { transform: scaleY(0.5); } 50% { transform: scaleY(1.1); } }

    .ask-bar {
      display: flex; gap: 8px; align-items: center; margin-top: 10px; width: 100%;
      background: var(--card); border: 1px solid var(--border); border-radius: 18px; padding: 6px 6px 6px 12px;
      backdrop-filter: blur(14px);
    }
    .ask-bar input { flex: 1; min-width: 0; background: transparent; border: 0; color: var(--text); font-size: 14px; outline: none; }
    .send-btn {
      width: 42px; height: 42px; border-radius: 13px; border: 0; color: #fff; flex-shrink: 0;
      background: linear-gradient(135deg, var(--accent), var(--pink)); font-size: 18px; cursor: pointer;
    }
    .grid3 { display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 8px; margin-top: 12px; }
    .qcard {
      background: var(--card); border: 1px solid var(--border); border-radius: 16px;
      padding: 12px 6px; text-align: center; cursor: pointer; color: var(--text); backdrop-filter: blur(14px);
    }
    .qcard b { display: block; font-size: 12px; margin-top: 4px; }
    .qcard span { font-size: 10px; color: var(--sub); }
    .panel {
      background: var(--card); border: 1px solid var(--border); border-radius: 18px;
      padding: 12px; margin-bottom: 12px; backdrop-filter: blur(14px);
    }
    .sec-title { font-size: 11px; letter-spacing: 1px; color: var(--accent); margin: 12px 4px 8px; font-weight: 800; }
    .srow {
      display: flex; justify-content: space-between; align-items: center; gap: 8px;
      padding: 10px 0; border-bottom: 1px solid rgba(128,128,128,0.16);
    }
    .srow:last-child { border-bottom: 0; }
    .btn {
      border: 1px solid var(--border); background: var(--card); color: var(--text);
      padding: 8px 10px; border-radius: 11px; font-size: 12px; font-weight: 700; cursor: pointer;
    }
    .switch {
      width: 44px; height: 24px; border-radius: 99px; background: #94a3b8;
      position: relative; cursor: pointer; border: 0; flex-shrink: 0;
    }
    .switch.on { background: var(--accent); }
    .switch::after {
      content: ""; position: absolute; width: 18px; height: 18px; border-radius: 50%;
      background: #fff; top: 3px; left: 3px; transition: 0.2s;
    }
    .switch.on::after { left: 23px; }

    .chat-wrap {
      padding: 10px; border-radius: 20px; min-height: 56vh;
      border: 2px solid transparent;
      background: linear-gradient(var(--bg1), var(--bg1)) padding-box,
                  linear-gradient(120deg, #ff0080, #7928ca, #00dfd8, #ff0080) border-box;
      background-size: 300% 300%; animation: rgbFlow var(--rgb-speed) linear infinite;
    }
    body.rgb-off .chat-wrap { border-color: var(--border); background: var(--card); animation: none; }
    .chat-list { display: flex; flex-direction: column; gap: 10px; }
    .msg { max-width: 84%; padding: 10px 13px; border-radius: 16px; font-size: 14px; line-height: 1.4; word-break: break-word; }
    .msg.user { align-self: flex-end; background: linear-gradient(135deg, var(--accent), var(--pink)); color: #fff; }
    .msg.bot { align-self: flex-start; background: var(--card); border: 1px solid var(--border); }
    .hitem { padding: 11px; border-radius: 14px; background: var(--card); border: 1px solid var(--border); margin-bottom: 8px; }
    .hidden { display: none !important; }

    .nav {
      position: fixed; left: 10px; right: 10px; bottom: 10px; height: 64px; z-index: 50;
      background: var(--card); border: 1px solid var(--border); border-radius: 24px;
      display: flex; justify-content: space-around; align-items: center; backdrop-filter: blur(16px);
    }
    .nbtn { text-align: center; font-size: 11px; color: var(--sub); cursor: pointer; min-width: 48px; }
    .nbtn.active { color: var(--accent); font-weight: 800; }
    .nbtn span { display: block; font-size: 17px; margin-bottom: 2px; }
    .nav-circle {
      width: 66px; height: 66px; margin-top: -28px; border-radius: 50%; padding: 4px;
      background: conic-gradient(#22d3ee, #8b5cf6, #ec4899, #22d3ee);
      animation: spin 3.2s linear infinite; cursor: pointer; flex-shrink: 0;
      box-shadow: 0 0 22px rgba(139,92,246,0.55);
    }
    .nav-circle-inner {
      width: 100%; height: 100%; border-radius: 50%;
      background: radial-gradient(circle, #06b6d4 0%, #3b0764 62%, #090514 100%);
      display: grid; place-items: center;
    }
    .nav-core {
      width: 24px; height: 24px; border-radius: 50%;
      background: radial-gradient(circle, #ffffff, #67e8f9 60%, transparent 72%);
      animation: pulseCore 1.3s ease-in-out infinite;
    }
    @keyframes pulseCore { 0%,100% { transform: scale(0.82); opacity: 0.75; } 50% { transform: scale(1.18); opacity: 1; } }

    .voice-overlay {
      position: fixed; inset: 0; z-index: 99; color: #fff;
      background: radial-gradient(circle at center, #1d113a, #05030a 75%);
      display: flex; flex-direction: column; justify-content: space-between; align-items: center;
      padding: 34px 20px 42px;
    }
    .voice-ring { width: 192px; height: 192px; }
    .vcontrols { display: flex; gap: 24px; align-items: center; }
    .vbtn {
      width: 62px; height: 62px; border-radius: 50%; border: 2px solid rgba(255,255,255,0.28);
      color: #fff; background: rgba(255,255,255,0.14); font-size: 21px; cursor: pointer;
    }
    .vbtn.call { width: 72px; height: 72px; border: 0; background: linear-gradient(135deg, #22c55e, #10b981); }
    .scan-box { height: 6px; width: 100%; border-radius: 99px; margin-top: 8px; overflow: hidden; background: rgba(124,58,237,0.18); position: relative; }
    .scan-bar { position: absolute; top: 0; bottom: 0; width: 42%; border-radius: 99px; background: linear-gradient(90deg, transparent, #06b6d4, #ec4899, transparent); animation: scanMove 1s linear infinite; }
    @keyframes scanMove { from { left: -45%; } to { left: 105%; } }
    .linp { width: 100%; padding: 10px 12px; border-radius: 12px; border: 1px solid var(--border); background: var(--card); color: var(--text); font-size: 13px; }
  </style>
</head>
<body>
  <div class="rgb-overlay"></div>

  <div id="splash" class="splash">
    <div class="ring-spin" style="width:124px;height:124px;"><img src="/maya.png" alt="Maya" /></div>
    <div style="font-size:22px;font-weight:800;margin-top:14px;">Maya AI</div>
    <div style="font-size:12px;color:#e9d5ff;margin-top:4px;">Hii Boss, ready...</div>
  </div>

  <div class="topbar">
    <div class="profile-row">
      <div class="dp-wrap">
        <img src="/maya.png" alt="Maya" />
        <div id="netDot" class="status-dot"></div>
      </div>
      <div style="min-width:0;">
        <div class="brand">MAYA <span>AI</span></div>
        <div class="sub" id="netStatus">Online • Signal Active</div>
      </div>
    </div>
    <div class="pill" id="apiBadge">Checking...</div>
  </div>

  <!-- HOME -->
  <div id="tab-home">
    <div class="orb-wrap">
      <div class="ring-spin call-ring" onclick="openVoice()"><img src="/maya.png" alt="Maya" /></div>
      <div class="tap-txt" id="homeStatus">Tap Maya to Talk</div>
      <div class="signal-bars"><i></i><i></i><i></i><i></i></div>
    </div>
    <div class="ask-bar">
      <input id="homeInput" placeholder="Ask me anything..." />
      <button class="send-btn" onclick="sendFrom('homeInput')">➤</button>
    </div>
    <div class="grid3">
      <button class="qcard" onclick="switchTab('chat')">💬<b>Chat</b><span>RGB Room</span></button>
      <button class="qcard" onclick="sendMsg('ek gaana bajao', 'music')">🎵<b>Music</b><span>Play song</span></button>
      <button class="qcard" onclick="sendMsg('quick note likho', 'write')">⚡<b>Commands</b><span>Voice actions</span></button>
    </div>
    <div class="panel" style="margin-top:12px;">
      <div style="font-size:12px;color:var(--sub);margin-bottom:8px;">Phone Controls (Web + Intent)</div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <button class="btn" onclick="runAction('whatsapp')">WhatsApp</button>
        <button class="btn" onclick="runAction('dial')">Call Dialer</button>
        <button class="btn" onclick="toggleWake()">Keep Awake</button>
        <button class="btn" onclick="runAction('share')">Share</button>
      </div>
    </div>
  </div>

  <!-- CHAT -->
  <div id="tab-chat" class="hidden">
    <div class="chat-wrap"><div class="chat-list" id="chatList"></div></div>
    <div class="ask-bar" style="position:sticky;bottom:84px;">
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
    <div class="sec-title">GEMINI API KEY (ONLINE VERIFY)</div>
    <div class="panel">
      <div style="display:flex;gap:6px;align-items:center;">
        <input id="apiKeyInput" class="linp" type="password" placeholder="Paste Gemini API key..." />
        <button class="btn" onclick="toggleKeyVis()" id="eyeBtn">See</button>
      </div>
      <div style="display:flex;gap:8px;margin-top:10px;align-items:center;flex-wrap:wrap;">
        <button class="btn" onclick="saveAndVerifyKey()">Save & Verify</button>
        <span id="connPill" style="font-size:12px;font-weight:700;">Not verified</span>
      </div>
      <div id="scanBox" class="scan-box hidden"><div class="scan-bar"></div></div>
    </div>

    <div class="sec-title">THEME & RGB LIGHT OVERLAY</div>
    <div class="panel">
      <div class="srow">
        <div><b>RGB Screen Light</b><small>Overlay border switch</small></div>
        <button id="swRgb" class="switch on" onclick="toggleRgb()"></button>
      </div>
      <div class="srow">
        <div><b>Look & Feel</b><small>Theme switch</small></div>
        <div style="display:flex;gap:5px;flex-wrap:wrap;justify-content:flex-end;">
          <button class="btn" onclick="setTheme('')">White 3D</button>
          <button class="btn" onclick="setTheme('galaxy')">Galaxy</button>
          <button class="btn" onclick="setTheme('rose')">Rose</button>
          <button class="btn" onclick="setTheme('neon')">Neon</button>
        </div>
      </div>
      <div class="srow">
        <div><b>Border Shape</b><small>Screen corner radius</small></div>
        <select id="shapeSel" class="btn" onchange="setShape(this.value)">
          <option value="22px">Rounded</option>
          <option value="36px">Curved</option>
          <option value="0px">Sharp</option>
        </select>
      </div>
      <div class="srow">
        <div><b>Light Speed</b><small>RGB flow customize</small></div>
        <input type="range" min="1.5" max="8" step="0.5" value="3.5" oninput="setSpeed(this.value)" />
      </div>
      <div class="srow">
        <div><b>Low Data Mode</b><small>Kam MB use</small></div>
        <button id="swLite" class="switch on" onclick="toggleLite()"></button>
      </div>
      <div class="srow">
        <div><b>Chats & Memory</b><small id="memCount">0 saved</small></div>
        <button class="btn" onclick="clearHistory()">Clear</button>
      </div>
    </div>
  </div>

  <!-- VOICE CALL OVERLAY -->
  <div id="voiceOverlay" class="voice-overlay hidden">
    <div style="font-size:20px;font-weight:800;">Maya AI</div>
    <div style="text-align:center;">
      <div class="ring-spin voice-ring"><img src="/maya.png" alt="Maya" /></div>
      <div id="vStatus" style="margin-top:22px;font-size:18px;font-weight:700;">Hii boss</div>
      <div class="signal-bars" style="justify-content:center;"><i></i><i></i><i></i><i></i></div>
      <div id="vText" style="margin-top:8px;font-size:13px;color:#cbd5e1;max-width:290px;">Sun rahi hoon...</div>
    </div>
    <div class="vcontrols">
      <button class="vbtn" id="muteMayaBtn" onclick="toggleMayaMute()">🔊</button>
      <button class="vbtn call" onclick="runAction('dial')">📞</button>
      <button class="vbtn" onclick="closeVoice(true)">✕</button>
    </div>
  </div>

  <!-- BOTTOM NAV -->
  <div class="nav">
    <div class="nbtn active" id="nav-home" onclick="switchTab('home')"><span>⌂</span>Home</div>
    <div class="nbtn" id="nav-chat" onclick="switchTab('chat')"><span>💬</span>Chat</div>
    <div class="nav-circle" onclick="openVoice()"><div class="nav-circle-inner"><div class="nav-core"></div></div></div>
    <div class="nbtn" id="nav-history" onclick="switchTab('history')"><span>🕒</span>History</div>
    <div class="nbtn" id="nav-settings" onclick="switchTab('settings')"><span>⚙</span>Settings</div>
  </div>

  <script>
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    const rec = SpeechRec ? new SpeechRec() : null;
    const hasTTS = typeof window.speechSynthesis !== "undefined" && typeof SpeechSynthesisUtterance !== "undefined";
    let inCall = false, speaking = false, mayaMuted = false, rgbOn = true, liteMode = true, wakeLock = null;
    let history = JSON.parse(localStorage.getItem("maya_hist") || "[]");
    let userApiKey = localStorage.getItem("maya_gemini_key") || "";
    let userTheme = localStorage.getItem("maya_theme") || "";

    setTimeout(() => document.getElementById("splash").classList.add("hide"), 2800);
    document.body.className = userTheme;
    document.getElementById("apiKeyInput").value = userApiKey;
    updateNetStatus();
    window.addEventListener("online", updateNetStatus);
    window.addEventListener("offline", updateNetStatus);

    function updateNetStatus() {
      const online = navigator.onLine;
      document.getElementById("netDot").classList.toggle("offline", !online);
      document.getElementById("netStatus").textContent = online ? "Online • Signal Active" : "Offline • Local Mode";
      if (!online) setBadge(false, "Offline");
      else if (userApiKey) setBadge(true, "Key Saved");
      else setBadge(false, "No Key");
    }

    function playTone(type) {
      try {
        const ctx = new (window.AudioContext || window.webkitAudioContext)();
        const o = ctx.createOscillator(), g = ctx.createGain();
        o.frequency.value = type === "send" ? 560 : 840;
        g.gain.setValueAtTime(0.07, ctx.currentTime);
        g.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.14);
        o.connect(g); g.connect(ctx.destination); o.start(); o.stop(ctx.currentTime + 0.15);
      } catch (_) {}
    }

    function setBadge(ok, txt) {
      const b = document.getElementById("apiBadge");
      b.textContent = txt;
      b.style.color = ok ? "#16a34a" : "#dc2626";
      b.style.background = ok ? "rgba(34,197,94,0.16)" : "rgba(239,68,68,0.16)";
    }

    function toggleKeyVis() {
      const inp = document.getElementById("apiKeyInput");
      const btn = document.getElementById("eyeBtn");
      const show = inp.type === "password";
      inp.type = show ? "text" : "password";
      btn.textContent = show ? "Hide" : "See";
    }

    async function saveAndVerifyKey() {
      userApiKey = document.getElementById("apiKeyInput").value.trim();
      localStorage.setItem("maya_gemini_key", userApiKey);
      const pill = document.getElementById("connPill");
      const scan = document.getElementById("scanBox");
      if (!userApiKey) { pill.textContent = "Invalid"; pill.style.color = "#dc2626"; setBadge(false, "Invalid"); return; }
      scan.classList.remove("hidden"); pill.textContent = "Scanning...";
      try {
        const r = await fetch("/verify-key", { method: "POST", headers: {"Content-Type":"application/json"}, body: JSON.stringify({api_key: userApiKey}) });
        const d = await r.json();
        pill.textContent = d.valid ? ("VALID (" + d.model + ")") : "INVALID";
        pill.style.color = d.valid ? "#16a34a" : "#dc2626";
        setBadge(d.valid, d.valid ? "Valid" : "Invalid");
      } catch (_) { pill.textContent = "INVALID"; pill.style.color = "#dc2626"; }
      finally { scan.classList.add("hidden"); }
    }

    function setTheme(name) { userTheme = name; document.body.className = name + (rgbOn ? "" : " rgb-off"); localStorage.setItem("maya_theme", name); }
    function toggleRgb() { rgbOn = !rgbOn; document.getElementById("swRgb").classList.toggle("on", rgbOn); document.body.classList.toggle("rgb-off", !rgbOn); }
    function setShape(v) { document.documentElement.style.setProperty("--rgb-radius", v); }
    function setSpeed(v) { document.documentElement.style.setProperty("--rgb-speed", v + "s"); }
    function toggleLite() { liteMode = !liteMode; document.getElementById("swLite").classList.toggle("on", liteMode); }
    async function toggleWake() {
      try {
        if (!wakeLock && "wakeLock" in navigator) wakeLock = await navigator.wakeLock.request("screen");
        else if (wakeLock) { await wakeLock.release(); wakeLock = null; }
      } catch (_) {}
    }

    function switchTab(t) {
      ["home","chat","history","settings"].forEach(k => {
        document.getElementById("tab-" + k).classList.toggle("hidden", k !== t);
        document.getElementById("nav-" + k).classList.toggle("active", k === t);
      });
      if (t === "chat") renderChat();
      if (t === "history") renderHistory();
      if (t === "settings") document.getElementById("memCount").textContent = history.length + " saved";
    }

    function saveMsg(role, text) {
      history.push({ role, text, time: new Date().toLocaleTimeString([], {hour:"2-digit", minute:"2-digit"}) });
      localStorage.setItem("maya_hist", JSON.stringify(history.slice(-60)));
      renderChat();
    }
    function renderChat() {
      document.getElementById("chatList").innerHTML = history.map(m => `<div class="msg ${m.role === 'user' ? 'user' : 'bot'}">${m.text}</div>`).join("") || `<div class="msg bot">Hii boss, main Maya hoon.</div>`;
    }
    function renderHistory() {
      const q = (document.getElementById("histSearch").value || "").toLowerCase();
      const items = history.slice().reverse().filter(m => m.text.toLowerCase().includes(q));
      document.getElementById("histList").innerHTML = items.map(m => `<div class="hitem"><b>${m.role === 'user' ? 'You' : 'Maya'}</b> <small style="color:var(--sub);float:right;">${m.time}</small><div style="font-size:13px;margin-top:4px;">${m.text}</div></div>`).join("") || `<div class="hitem">No history.</div>`;
    }
    function clearHistory() { history = []; localStorage.removeItem("maya_hist"); renderChat(); renderHistory(); document.getElementById("memCount").textContent = "0 saved"; }

    function toggleMayaMute() {
      mayaMuted = !mayaMuted;
      document.getElementById("muteMayaBtn").textContent = mayaMuted ? "🔇" : "🔊";
      if (mayaMuted) { try { window.speechSynthesis && window.speechSynthesis.cancel(); } catch (_) {} }
    }

    function openVoice() {
      document.getElementById("voiceOverlay").classList.remove("hidden");
      inCall = true; speaking = false;
      speak("Hii boss");
      startListen();
    }
    function closeVoice(stopAll) {
      document.getElementById("voiceOverlay").classList.add("hidden");
      if (stopAll) { inCall = false; speaking = false; try { window.speechSynthesis && window.speechSynthesis.cancel(); } catch (_) {} try { rec && rec.stop(); } catch (_) {} }
    }
    function startListen() {
      if (!rec || !inCall || speaking) return;
      rec.lang = "hi-IN";
      try { rec.start(); } catch (_) {}
    }
    function speak(text) {
      if (mayaMuted || !hasTTS) { startListen(); return; }
      speaking = true; document.getElementById("vStatus").textContent = text;
      try { window.speechSynthesis.cancel(); } catch (_) {}
      try {
        const u = new SpeechSynthesisUtterance(text); u.lang = "hi-IN";
        u.onend = u.onerror = () => { speaking = false; if (inCall) setTimeout(startListen, 300); };
        window.speechSynthesis.speak(u);
      } catch (_) { speaking = false; }
    }

    function runAction(type, query = "") {
      if (type === "whatsapp") window.location.href = "whatsapp://send?text=";
      else if (type === "dial") window.location.href = "tel:";
      else if (type === "play_song") window.open("https://www.youtube.com/results?search_query=" + encodeURIComponent(query), "_blank");
      else if (type === "share" && navigator.share) navigator.share({ title: "Maya AI", text: "Maya AI Assistant" }).catch(() => {});
    }

    async function sendMsg(msg, mode = "companion") {
      if (!msg.trim()) return;
      playTone("send"); saveMsg("user", msg);
      document.getElementById("vText").textContent = "You: " + msg;
      document.getElementById("vStatus").textContent = "Soch rahi hoon...";
      try {
        const r = await fetch("/companion", { method: "POST", headers: {"Content-Type":"application/json"}, body: JSON.stringify({ message: msg, mode, api_key: userApiKey }) });
        const d = await r.json();
        playTone("recv"); saveMsg("bot", d.reply);
        document.getElementById("vText").textContent = d.reply;
        if (d.action) runAction(d.action.type, d.action.query || msg);
        speak(d.reply);
      } catch (_) {
        const fallback = "Offline/network issue hai boss, Settings mein key verify karo.";
        saveMsg("bot", fallback); speak(fallback);
      }
    }
    function sendFrom(id) { const inp = document.getElementById(id); const v = inp.value; inp.value = ""; if (id === "homeInput") switchTab("chat"); sendMsg(v, "text"); }
    if (rec) {
      rec.interimResults = false;
      rec.onstart = () => { if (!speaking) document.getElementById("vStatus").textContent = "Sun rahi hoon..."; };
      rec.onresult = (e) => sendMsg(e.results[0][0].transcript, "voice");
      rec.onerror = rec.onend = () => { if (inCall && !speaking) setTimeout(startListen, 500); };
    }
    renderChat();
  </script>
</body>
</html>"""

@app.get("/", response_class=HTMLResponse)
def home():
    return HTML_PAGE

@app.get("/maya.png")
def maya_image():
    p = Path(__file__).parent / "maya.png"
    return FileResponse(p) if p.exists() else HTMLResponse("not found", status_code=404)

@app.post("/verify-key")
def verify_key(req: KeyRequest):
    k = req.api_key.strip()
    if not k:
        return {"valid": False}
    try:
        _, model = call_gemini("hi", "verify", k)
        return {"valid": True, "model": model}
    except Exception:
        return {"valid": False}

@app.post("/companion")
def companion(req: ChatRequest):
    msg = req.message.strip()
    low = msg.lower()
    action = None
    if any(k in low for k in ["whatsapp", "व्हाट्सएप"]): action = {"type": "whatsapp", "query": msg}
    elif req.mode == "music" or any(k in low for k in ["gaana", "song", "गाना"]): action = {"type": "play_song", "query": msg}
    elif req.mode == "call" or any(k in low for k in ["call", "phone", "कॉल"]): action = {"type": "dial", "query": msg}
    api_key = (req.api_key or os.getenv("GEMINI_API_KEY", "")).strip()
    if not api_key:
        return {"reply": "Settings mein apni Gemini API key Save & Verify karo boss.", "action": action}
    try:
        reply, _ = call_gemini(msg, req.mode, api_key)
    except Exception:
        reply = "Gemini model verify nahi ho paaya boss, naya key ya billing/API access check karo."
    return {"reply": reply, "action": action}
