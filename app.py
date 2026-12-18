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

MODELS = ["gemini-2.0-flash", "gemini-1.5-flash", "gemini-2.5-flash"]

class ChatRequest(BaseModel):
    message: str
    mode: str = "companion"
    api_key: str = ""

class KeyRequest(BaseModel):
    api_key: str

def call_gemini(prompt: str, mode: str, api_key: str):
    last_err = ""
    for m in MODELS:
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent?key={api_key}"
            payload = {
                "system_instruction": {"parts": [{"text": f"Tum Maya ho, ek smart Jarvis-style personal AI assistant. Mode: {mode}. Hinglish mein short, natural aur helpful jawab do."}]},
                "contents": [{"parts": [{"text": prompt}]}]
            }
            req = urllib.request.Request(
                url, data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"}, method="POST"
            )
            with urllib.request.urlopen(req, timeout=18) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            parts = data.get("candidates", [{}])[0].get("content", {}).get("parts", [])
            txt = "".join(p.get("text", "") for p in parts).strip()
            if txt:
                return txt, m
        except Exception as e:
            last_err = str(e)
    raise RuntimeError(last_err or "No valid Gemini model found")

HTML_PAGE = """<!DOCTYPE html>
<html lang="hi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Maya AI</title>
  <style>
    :root {
      --bg1: #f8f6ff; --bg2: #e9e4f5; --text: #1e1b2e; --sub: #5b5470;
      --accent: #7c3aed; --pink: #ec4899; --cyan: #06b6d4;
      --card: rgba(255,255,255,0.68); --border: rgba(124,58,237,0.22);
      --shadow: 0 12px 30px rgba(76,29,149,0.12), inset 0 1px 0 rgba(255,255,255,0.9);
    }
    body.galaxy {
      --bg1: #160c2b; --bg2: #06040d; --text: #fff; --sub: #cbd5e1;
      --accent: #8b5cf6; --card: rgba(255,255,255,0.08); --border: rgba(196,181,253,0.28);
      --shadow: 0 12px 30px rgba(0,0,0,0.4);
    }
    body.rose {
      --bg1: #2b0b1d; --bg2: #0d0409; --text: #fff; --sub: #f9a8d4;
      --accent: #ec4899; --card: rgba(255,255,255,0.09); --border: rgba(249,168,212,0.32);
      --shadow: 0 12px 30px rgba(0,0,0,0.4);
    }
    body.neon {
      --bg1: #061c2c; --bg2: #030a12; --text: #fff; --sub: #67e8f9;
      --accent: #22d3ee; --card: rgba(255,255,255,0.08); --border: rgba(103,232,249,0.32);
      --shadow: 0 12px 30px rgba(0,0,0,0.4);
    }
    * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
    body {
      margin: 0; font-family: system-ui, -apple-system, sans-serif; color: var(--text);
      background: radial-gradient(circle at top, var(--bg1), var(--bg2) 78%);
      min-height: 100vh; padding: 16px 14px 104px; overflow-x: hidden;
    }

    /* Screen RGB Edge Lines */
    .rgb-frame {
      position: fixed; inset: 0; pointer-events: none; z-index: 60;
      border-radius: 14px; padding: 3px;
      background: linear-gradient(90deg, #ff0080, #7928ca, #0070f3, #00dfd8, #ff0080);
      background-size: 300% 300%;
      animation: rgbFlow 3.5s linear infinite;
      -webkit-mask: linear-gradient(#fff 0 0) content-box, linear-gradient(#fff 0 0);
      -webkit-mask-composite: xor; mask-composite: exclude;
    }
    body.rgb-off .rgb-frame { display: none; }
    @keyframes rgbFlow { 0% { background-position: 0% 50%; } 100% { background-position: 300% 50%; } }

    /* 3-sec Welcome Splash */
    .splash {
      position: fixed; inset: 0; z-index: 200;
      background: radial-gradient(circle at center, #2d124a, #090412 75%);
      display: flex; flex-direction: column; justify-content: center; align-items: center;
      color: #fff; transition: opacity 0.6s ease;
    }
    .splash.hide { opacity: 0; pointer-events: none; }
    .splash-ring {
      width: 132px; height: 132px; border-radius: 50%; padding: 5px;
      background: conic-gradient(#ff0080, #00dfd8, #8b5cf6, #ff0080);
      animation: spin 2s linear infinite;
    }
    .splash-ring img { width: 100%; height: 100%; border-radius: 50%; object-fit: cover; display: block; }
    @keyframes spin { to { transform: rotate(360deg); } }

    .panel, .qcard, .ask-bar, .msg.bot, .hitem, .nav {
      backdrop-filter: blur(18px); -webkit-backdrop-filter: blur(18px);
      box-shadow: var(--shadow);
    }
    .topbar { display: flex; justify-content: space-between; align-items: center; padding: 4px 2px 12px; }
    .brand { font-size: 21px; font-weight: 800; letter-spacing: 0.5px; }
    .brand span { color: var(--accent); }
    .sub { font-size: 11px; color: var(--sub); margin-top: 2px; }
    .pill {
      padding: 6px 11px; border-radius: 999px; font-size: 11px; font-weight: 700;
      background: rgba(34,197,94,0.16); border: 1px solid rgba(34,197,94,0.45); color: #16a34a;
    }
    .orb-wrap { display: flex; flex-direction: column; align-items: center; padding: 16px 0 14px; }
    .mic-orb {
      width: 146px; height: 146px; border-radius: 50%; overflow: hidden;
      border: 4px solid #fff;
      box-shadow: 0 12px 32px rgba(124,58,237,0.35), 0 0 0 4px rgba(124,58,237,0.22);
      cursor: pointer; transition: 0.2s;
    }
    .mic-orb img { width: 100%; height: 100%; object-fit: cover; }
    .mic-orb:active { transform: scale(0.95); }
    .tap-txt { margin-top: 10px; font-size: 15px; font-weight: 700; }

    .ask-bar {
      display: flex; gap: 8px; align-items: center; margin-top: 10px;
      background: var(--card); border: 1px solid var(--border); border-radius: 18px; padding: 6px 6px 6px 12px;
    }
    .ask-bar input { flex: 1; background: transparent; border: 0; color: var(--text); font-size: 14px; outline: none; }
    .send-btn {
      width: 42px; height: 42px; border-radius: 13px; border: 0; color: #fff;
      background: linear-gradient(135deg, var(--accent), var(--pink)); font-size: 18px; cursor: pointer;
    }
    .grid3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 9px; margin-top: 12px; }
    .qcard {
      background: var(--card); border: 1px solid var(--border); border-radius: 18px;
      padding: 13px 8px; text-align: center; cursor: pointer; color: var(--text);
    }
    .qcard b { display: block; font-size: 13px; margin-top: 4px; }
    .qcard span { font-size: 10px; color: var(--sub); }
    .panel {
      background: var(--card); border: 1px solid var(--border);
      border-radius: 20px; padding: 14px; margin-bottom: 12px;
    }
    .sec-title { font-size: 11px; letter-spacing: 1px; color: var(--accent); margin: 12px 4px 8px; font-weight: 800; }
    .srow {
      display: flex; justify-content: space-between; align-items: center; gap: 8px;
      padding: 11px 0; border-bottom: 1px solid rgba(128,128,128,0.16);
    }
    .srow:last-child { border-bottom: 0; }
    .srow b { display: block; font-size: 13px; }
    .srow small { font-size: 11px; color: var(--sub); }
    .btn {
      border: 1px solid var(--border); background: var(--card); color: var(--text);
      padding: 8px 11px; border-radius: 11px; font-size: 12px; font-weight: 700; cursor: pointer;
    }
    .switch {
      width: 44px; height: 24px; border-radius: 99px; background: #94a3b8;
      position: relative; cursor: pointer; border: 0; transition: 0.2s; flex-shrink: 0;
    }
    .switch.on { background: var(--accent); }
    .switch::after {
      content: ""; position: absolute; width: 18px; height: 18px; border-radius: 50%;
      background: #fff; top: 3px; left: 3px; transition: 0.2s;
    }
    .switch.on::after { left: 23px; }

    /* Chat Room with RGB animation */
    .chat-wrap {
      padding: 10px; border-radius: 20px; min-height: 58vh;
      border: 2px solid transparent;
      background: linear-gradient(var(--bg1), var(--bg1)) padding-box,
                  linear-gradient(120deg, #ff0080, #7928ca, #00dfd8, #ff0080) border-box;
      background-size: 300% 300%; animation: rgbFlow 4s linear infinite;
    }
    body.rgb-off .chat-wrap { border-color: var(--border); background: var(--card); animation: none; }
    .chat-list { display: flex; flex-direction: column; gap: 10px; }
    .msg {
      max-width: 82%; padding: 11px 14px; border-radius: 16px; font-size: 14px; line-height: 1.4;
      animation: popIn 0.22s ease;
    }
    @keyframes popIn { from { transform: translateY(8px) scale(0.96); opacity: 0; } to { transform: translateY(0) scale(1); opacity: 1; } }
    .msg.user { align-self: flex-end; background: linear-gradient(135deg, var(--accent), var(--pink)); color: #fff; border-bottom-right-radius: 4px; }
    .msg.bot { align-self: flex-start; background: var(--card); border: 1px solid var(--border); border-bottom-left-radius: 4px; }
    .hitem { padding: 12px; border-radius: 14px; background: var(--card); border: 1px solid var(--border); margin-bottom: 8px; }
    .hidden { display: none !important; }

    /* Bottom Nav & Animated Center Orb */
    .nav {
      position: fixed; left: 10px; right: 10px; bottom: 10px; height: 66px; z-index: 50;
      background: var(--card); border: 1px solid var(--border); border-radius: 24px;
      display: flex; justify-content: space-around; align-items: center;
    }
    .nbtn { text-align: center; font-size: 11px; color: var(--sub); cursor: pointer; min-width: 52px; }
    .nbtn.active { color: var(--accent); font-weight: 800; }
    .nbtn span { display: block; font-size: 18px; margin-bottom: 2px; }
    .ncenter {
      width: 68px; height: 68px; border-radius: 50%; margin-top: -28px; position: relative;
      display: grid; place-items: center; cursor: pointer; padding: 4px;
      background: conic-gradient(#ff0080, #00dfd8, #7c3aed, #ff0080);
      animation: spin 3s linear infinite;
      box-shadow: 0 0 22px rgba(236,72,153,0.55);
    }
    .ncenter-inner {
      width: 100%; height: 100%; border-radius: 50%; overflow: hidden;
      background: #140b24; display: grid; place-items: center;
      animation: spin 3s linear infinite reverse;
    }
    .ncenter-inner .pulse-core {
      width: 22px; height: 22px; border-radius: 50%;
      background: radial-gradient(circle, #67e8f9, #8b5cf6);
      animation: pulse 1.2s ease-in-out infinite;
    }

    /* Call Overlay */
    .voice-overlay {
      position: fixed; inset: 0; z-index: 99; color: #fff;
      background: radial-gradient(circle at center, #1d113a, #05030a 75%);
      display: flex; flex-direction: column; justify-content: space-between; align-items: center;
      padding: 36px 20px 44px;
    }
    .galaxy {
      width: 190px; height: 190px; border-radius: 50%; overflow: hidden; padding: 5px;
      background: conic-gradient(#22d3ee, #8b5cf6, #ec4899, #22d3ee);
      animation: spin 4s linear infinite, pulse 2.2s infinite ease-in-out;
    }
    .galaxy img { width: 100%; height: 100%; border-radius: 50%; object-fit: cover; display: block; animation: spin 4s linear infinite reverse; }
    @keyframes pulse { 0%,100% { transform: scale(1); } 50% { transform: scale(1.08); } }
    .vcontrols { display: flex; gap: 26px; align-items: center; }
    .vbtn {
      width: 64px; height: 64px; border-radius: 50%; border: 2px solid rgba(255,255,255,0.28);
      color: #fff; background: rgba(255,255,255,0.12); backdrop-filter: blur(12px);
      font-size: 22px; cursor: pointer; transition: 0.2s;
      box-shadow: 0 0 18px rgba(139,92,246,0.4);
    }
    .vbtn:active { transform: scale(0.9); }
    .vbtn.end {
      width: 74px; height: 74px; border: 0;
      background: linear-gradient(135deg, #ef4444, #f43f5e);
      box-shadow: 0 0 28px rgba(239,68,68,0.65); font-size: 26px;
    }

    /* Key Scan Animation */
    .scan-box {
      height: 6px; width: 100%; border-radius: 99px; margin-top: 8px; overflow: hidden;
      background: rgba(124,58,237,0.18); position: relative;
    }
    .scan-bar {
      position: absolute; top: 0; bottom: 0; width: 42%; border-radius: 99px;
      background: linear-gradient(90deg, transparent, #06b6d4, #ec4899, transparent);
      animation: scanMove 1s linear infinite;
    }
    @keyframes scanMove { from { left: -45%; } to { left: 105%; } }
    .linp {
      width: 100%; padding: 10px 12px; border-radius: 12px;
      border: 1px solid var(--border); background: var(--card); color: var(--text); font-size: 13px;
    }
  </style>
</head>
<body>
  <div class="rgb-frame"></div>

  <!-- 3s Welcome Clip -->
  <div id="splash" class="splash">
    <div class="splash-ring"><img src="/maya.png" alt="Maya" /></div>
    <div style="font-size:24px;font-weight:800;margin-top:16px;">Welcome to Maya AI</div>
    <div style="font-size:13px;color:#d8b4fe;margin-top:6px;">Initializing Smart Voice Engine...</div>
  </div>

  <div class="topbar">
    <div>
      <div class="brand">MAYA <span>AI</span></div>
      <div class="sub" id="userGreet">Hi Ruhan • Maya Ready</div>
    </div>
    <div class="pill" id="apiBadge">Checking...</div>
  </div>

  <!-- HOME -->
  <div id="tab-home">
    <div class="orb-wrap">
      <div class="mic-orb" onclick="openVoice()"><img src="/maya.png" alt="Maya" /></div>
      <div class="tap-txt" id="homeStatus">Tap Maya to Talk</div>
    </div>
    <div class="ask-bar">
      <input id="homeInput" placeholder="Ask me anything..." />
      <button class="send-btn" onclick="sendFrom('homeInput')">➤</button>
    </div>
    <div class="grid3">
      <button class="qcard" onclick="switchTab('chat')">💬<b>Chat</b><span>RGB Room</span></button>
      <button class="qcard" onclick="sendMsg('ek gaana bajao', 'music')">🎵<b>Music</b><span>YouTube</span></button>
      <button class="qcard" onclick="sendMsg('ek website layout do', 'write')">📝<b>Write</b><span>Notes & code</span></button>
    </div>
    <div class="panel" style="margin-top:12px;">
      <div style="font-size:12px;color:var(--sub);margin-bottom:8px;">Quick Phone Control</div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;">
        <button class="btn" onclick="runAction('whatsapp')">WhatsApp</button>
        <button class="btn" onclick="runAction('dial')">Call Dialer</button>
        <button class="btn" onclick="sendMsg('Arijit Singh song', 'music')">YouTube Song</button>
      </div>
    </div>
  </div>

  <!-- CHAT -->
  <div id="tab-chat" class="hidden">
    <div class="chat-wrap">
      <div class="chat-list" id="chatList"></div>
    </div>
    <div class="ask-bar" style="position:sticky;bottom:86px;">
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
        <input id="apiKeyInput" class="linp" type="password" placeholder="Paste your Gemini API key..." />
        <button class="btn" onclick="toggleKeyVis()" id="eyeBtn">See</button>
      </div>
      <div style="display:flex;gap:8px;margin-top:10px;align-items:center;flex-wrap:wrap;">
        <button class="btn" onclick="saveAndVerifyKey()">Save & Verify</button>
        <span id="connPill" style="font-size:12px;font-weight:700;">Not verified</span>
      </div>
      <div id="scanBox" class="scan-box hidden"><div class="scan-bar"></div></div>
    </div>

    <div class="sec-title">THEME & RGB LIGHTS</div>
    <div class="panel">
      <div class="srow">
        <div><b>RGB Screen & Chat Light</b><small>Edge lines + chat border</small></div>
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
        <div><b>Voice & Language</b><small>Hindi / Hinglish</small></div>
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
  </div>

  <!-- VOICE OVERLAY -->
  <div id="voiceOverlay" class="voice-overlay hidden">
    <div style="font-size:22px;font-weight:800;">Maya AI</div>
    <div style="text-align:center;">
      <div class="galaxy"><img src="/maya.png" alt="Maya" /></div>
      <div id="vStatus" style="margin-top:24px;font-size:18px;font-weight:700;">Maya is listening...</div>
      <div id="vText" style="margin-top:8px;font-size:13px;color:#cbd5e1;max-width:290px;">Tap mic or speak now</div>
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
    <div class="ncenter" onclick="openVoice()"><div class="ncenter-inner"><div class="pulse-core"></div></div></div>
    <div class="nbtn" id="nav-history" onclick="switchTab('history')"><span>🕒</span>History</div>
    <div class="nbtn" id="nav-settings" onclick="switchTab('settings')"><span>⚙</span>Settings</div>
  </div>

  <script>
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    const rec = SpeechRec ? new SpeechRec() : null;
    const hasTTS = typeof window.speechSynthesis !== "undefined" && typeof SpeechSynthesisUtterance !== "undefined";
    let inCall = false, speaking = false, muted = false, autoLoop = true, rgbOn = true;
    let history = JSON.parse(localStorage.getItem("maya_hist") || "[]");
    let userApiKey = localStorage.getItem("maya_gemini_key") || "";
    let userTheme = localStorage.getItem("maya_theme") || "";

    setTimeout(() => document.getElementById("splash").classList.add("hide"), 3000);

    document.body.className = userTheme;
    document.getElementById("apiKeyInput").value = userApiKey;
    if (userApiKey) setBadge(true, "Key Ready"); else setBadge(false, "No Key");

    function playTone(type) {
      try {
        const ctx = new (window.AudioContext || window.webkitAudioContext)();
        const o = ctx.createOscillator(), g = ctx.createGain();
        o.type = "sine";
        o.frequency.value = type === "send" ? 560 : 820;
        g.gain.setValueAtTime(0.08, ctx.currentTime);
        g.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.14);
        o.connect(g); g.connect(ctx.destination);
        o.start(); o.stop(ctx.currentTime + 0.15);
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
      const isPwd = inp.type === "password";
      inp.type = isPwd ? "text" : "password";
      btn.textContent = isPwd ? "Hide" : "See";
    }

    async function saveAndVerifyKey() {
      userApiKey = document.getElementById("apiKeyInput").value.trim();
      localStorage.setItem("maya_gemini_key", userApiKey);
      const pill = document.getElementById("connPill");
      const scan = document.getElementById("scanBox");
      if (!userApiKey) { pill.textContent = "Invalid (Empty)"; pill.style.color = "#dc2626"; setBadge(false, "No Key"); return; }
      scan.classList.remove("hidden");
      pill.textContent = "Scanning & Verifying..."; pill.style.color = "var(--accent)";
      try {
        const r = await fetch("/verify-key", {
          method: "POST", headers: {"Content-Type": "application/json"},
          body: JSON.stringify({ api_key: userApiKey })
        });
        const d = await r.json();
        if (d.valid) {
          pill.textContent = "VALID (" + d.model + ")"; pill.style.color = "#16a34a";
          setBadge(true, "Valid");
        } else {
          pill.textContent = "INVALID"; pill.style.color = "#dc2626";
          setBadge(false, "Invalid");
        }
      } catch (e) {
        pill.textContent = "Verify Error"; pill.style.color = "#dc2626";
      } finally {
        scan.classList.add("hidden");
      }
    }

    function toggleRgb() {
      rgbOn = !rgbOn;
      document.getElementById("swRgb").classList.toggle("on", rgbOn);
      document.body.classList.toggle("rgb-off", !rgbOn);
    }
    function setTheme(name) {
      userTheme = name;
      document.body.className = name + (rgbOn ? "" : " rgb-off");
      localStorage.setItem("maya_theme", name);
    }
    function switchTab(t) {
      ["home","chat","history","settings"].forEach(k => {
        document.getElementById("tab-" + k).classList.toggle("hidden", k !== t);
        document.getElementById("nav-" + k).classList.toggle("active", k === t);
      });
      if (t === "chat") renderChat();
      if (t === "history") renderHistory();
      if (t === "settings") document.getElementById("memCount").textContent = history.length + " saved messages";
    }
    function toggleLoop() { autoLoop = !autoLoop; document.getElementById("swLoop").classList.toggle("on", autoLoop); }
    function saveMsg(role, text) {
      history.push({ role, text, time: new Date().toLocaleTimeString([], {hour:"2-digit", minute:"2-digit"}) });
      localStorage.setItem("maya_hist", JSON.stringify(history.slice(-100)));
      renderChat();
    }
    function renderChat() {
      const el = document.getElementById("chatList");
      el.innerHTML = history.map(m => `<div class="msg ${m.role === 'user' ? 'user' : 'bot'}">${m.text}</div>`).join("") || `<div class="msg bot">Hi! Settings mein apni Gemini API key Save & Verify karo.</div>`;
    }
    function renderHistory() {
      const q = (document.getElementById("histSearch").value || "").toLowerCase();
      const items = history.slice().reverse().filter(m => m.text.toLowerCase().includes(q));
      document.getElementById("histList").innerHTML = items.map(m => `<div class="hitem"><b>${m.role === 'user' ? 'You' : 'Maya'}</b> <small style="color:var(--sub);float:right;">${m.time}</small><div style="font-size:13px;margin-top:4px;">${m.text}</div></div>`).join("") || `<div class="hitem">No conversations yet.</div>`;
    }
    function clearHistory() { history = []; localStorage.removeItem("maya_hist"); renderChat(); renderHistory(); document.getElementById("memCount").textContent = "0 saved messages"; }

    function openVoice() { document.getElementById("voiceOverlay").classList.remove("hidden"); inCall = true; muted = false; speaking = false; startListen(); }
    function closeVoice(stopAll) {
      document.getElementById("voiceOverlay").classList.add("hidden");
      if (stopAll) { inCall = false; speaking = false; try { window.speechSynthesis && window.speechSynthesis.cancel(); } catch (_) {} try { rec && rec.stop(); } catch (_) {} }
    }
    function toggleMute() {
      muted = !muted; document.getElementById("muteBtn").textContent = muted ? "🔇" : "🎤";
      if (muted) { try { rec && rec.stop(); } catch (_) {} } else startListen();
    }
    function startListen() {
      if (!rec || !inCall || speaking || muted) return;
      rec.lang = document.getElementById("langSel").value;
      try { rec.start(); } catch (_) {}
    }
    function speak(text) {
      if (!hasTTS) { startListen(); return; }
      speaking = true; document.getElementById("vStatus").textContent = "Maya is speaking...";
      try { window.speechSynthesis.cancel(); } catch (_) {}
      try {
        const u = new SpeechSynthesisUtterance(text); u.lang = document.getElementById("langSel").value;
        u.onend = u.onerror = () => { speaking = false; if (inCall && autoLoop && !muted) startListen(); };
        window.speechSynthesis.speak(u);
      } catch (_) { speaking = false; }
    }
    function runAction(type, query = "") {
      if (type === "whatsapp") window.location.href = "whatsapp://send?text=";
      else if (type === "dial") window.location.href = "tel:";
      else if (type === "play_song") window.open("https://www.youtube.com/results?search_query=" + encodeURIComponent(query), "_blank");
    }
    async function sendMsg(msg, mode = "companion") {
      if (!msg.trim()) return;
      playTone("send");
      saveMsg("user", msg);
      document.getElementById("vText").textContent = "You: " + msg;
      document.getElementById("vStatus").textContent = "Maya is thinking...";
      try {
        const r = await fetch("/companion", {
          method: "POST", headers: {"Content-Type": "application/json"},
          body: JSON.stringify({ message: msg, mode, api_key: userApiKey })
        });
        const d = await r.json();
        playTone("recv");
        saveMsg("bot", d.reply);
        document.getElementById("vText").textContent = d.reply;
        if (d.action) runAction(d.action.type, d.action.query || msg);
        speak(d.reply);
      } catch (e) { saveMsg("bot", "Error: " + e.message); }
    }
    function sendFrom(id) {
      const inp = document.getElementById(id); const val = inp.value; inp.value = "";
      if (id === "homeInput") switchTab("chat"); sendMsg(val, "text");
    }
    if (rec) {
      rec.interimResults = false;
      rec.onstart = () => { if (!speaking) document.getElementById("vStatus").textContent = "Maya is listening..."; };
      rec.onresult = (e) => sendMsg(e.results[0][0].transcript, "voice");
      rec.onerror = rec.onend = () => { if (inCall && !speaking && autoLoop && !muted) setTimeout(startListen, 500); };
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
    if p.exists():
        return FileResponse(p)
    return HTMLResponse("maya.png not found", status_code=404)

@app.post("/verify-key")
def verify_key(req: KeyRequest):
    k = req.api_key.strip()
    if not k:
        return {"valid": False, "error": "Empty key"}
    try:
        _, model = call_gemini("hi", "verify", k)
        return {"valid": True, "model": model}
    except Exception as e:
        return {"valid": False, "error": str(e)}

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
    api_key = (req.api_key or os.getenv("GEMINI_API_KEY", "")).strip()
    if not api_key:
        return {"reply": "Settings mein apni Gemini API key daal kar Save & Verify dabao.", "action": action}
    try:
        reply, _ = call_gemini(msg, req.mode, api_key)
    except Exception as e:
        reply = f"Gemini error: {e}"
    return {"reply": reply, "action": action}
