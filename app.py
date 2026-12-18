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

HTML_PAGE = """<!DOCTYPE html>
<html lang="hi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Maya AI</title>
  <style>
    :root {
      --bg1: #160c2b; --bg2: #06040d; --accent: #8b5cf6; --cyan: #22d3ee;
      --pink: #ec4899; --card: rgba(255,255,255,0.08); --border: rgba(196,181,253,0.28);
      --blur: blur(12px);
    }
    body.rose { --bg1: #2b0b1d; --accent: #ec4899; --border: rgba(249,168,212,0.32); }
    body.neon { --bg1: #061c2c; --accent: #22d3ee; --border: rgba(103,232,249,0.32); }
    body.glass3d {
      --bg1: #1e1338; --bg2: #090614; --accent: #a78bfa;
      --card: rgba(255,255,255,0.12); --border: rgba(255,255,255,0.32);
      --blur: blur(22px);
    }
    * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
    body {
      margin: 0; font-family: system-ui, -apple-system, sans-serif; color: #fff;
      background: radial-gradient(circle at top, var(--bg1), var(--bg2) 72%);
      min-height: 100vh; padding: 14px 14px 104px;
    }
    body.glass3d::before {
      content: ""; position: fixed; inset: -20px; z-index: -1;
      background:
        radial-gradient(circle at 20% 20%, rgba(236,72,153,0.28), transparent 40%),
        radial-gradient(circle at 80% 30%, rgba(34,211,238,0.26), transparent 42%),
        radial-gradient(circle at 50% 80%, rgba(139,92,246,0.32), transparent 46%);
      filter: blur(40px);
    }
    .panel, .qcard, .ask-bar, .msg.bot, .hitem, .nav {
      backdrop-filter: var(--blur); -webkit-backdrop-filter: var(--blur);
    }
    body.glass3d .panel, body.glass3d .qcard, body.glass3d .nav {
      box-shadow: 0 12px 30px rgba(0,0,0,0.38), inset 0 1px 0 rgba(255,255,255,0.32);
    }
    .topbar { display: flex; justify-content: space-between; align-items: center; padding: 4px 2px 14px; }
    .brand { font-size: 20px; font-weight: 800; letter-spacing: 0.6px; }
    .brand span { color: var(--accent); }
    .sub { font-size: 11px; color: #cbd5e1; margin-top: 2px; }
    .pill {
      padding: 6px 11px; border-radius: 999px; font-size: 11px; font-weight: 600;
      background: rgba(34,197,94,0.18); border: 1px solid rgba(34,197,94,0.45); color: #86efac;
    }
    .orb-wrap { display: flex; flex-direction: column; align-items: center; padding: 20px 0 16px; }
    .mic-orb {
      width: 146px; height: 146px; border-radius: 50%; overflow: hidden;
      border: 3px solid var(--accent);
      box-shadow: 0 0 38px rgba(139,92,246,0.55), inset 0 0 24px rgba(34,211,238,0.25);
      display: grid; place-items: center; cursor: pointer; transition: 0.2s;
      background: radial-gradient(circle at 30% 30%, #2e1a5e, #0d071c 70%);
    }
    .mic-orb img { width: 100%; height: 100%; object-fit: cover; }
    .mic-orb:active { transform: scale(0.95); }
    .tap-txt { margin-top: 12px; font-size: 15px; font-weight: 600; color: #e2e8f0; }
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
      display: flex; justify-content: space-between; align-items: center; gap: 8px;
      padding: 12px 0; border-bottom: 1px solid rgba(255,255,255,0.07);
    }
    .srow:last-child { border-bottom: 0; }
    .srow b { display: block; font-size: 14px; }
    .srow small { font-size: 11px; color: #94a3b8; }
    .btn {
      border: 1px solid var(--border); background: rgba(0,0,0,0.4); color: #fff;
      padding: 8px 11px; border-radius: 10px; font-size: 12px; font-weight: 600; cursor: pointer;
    }
    .switch {
      width: 44px; height: 24px; border-radius: 99px; background: #334155;
      position: relative; cursor: pointer; border: 0; transition: 0.2s; flex-shrink: 0;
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
      position: fixed; left: 10px; right: 10px; bottom: 10px; height: 66px;
      background: rgba(14,10,28,0.82); border: 1px solid var(--border); border-radius: 24px;
      display: flex; justify-content: space-around; align-items: center;
    }
    .nbtn { text-align: center; font-size: 11px; color: #94a3b8; cursor: pointer; min-width: 52px; }
    .nbtn.active { color: #fb923c; font-weight: 700; }
    .nbtn span { display: block; font-size: 18px; margin-bottom: 2px; }
    .ncenter {
      width: 68px; height: 68px; border-radius: 50%; margin-top: -28px; overflow: hidden;
      border: 3px solid #f472b6; background: #1e1038;
      box-shadow: 0 0 22px rgba(236,72,153,0.6); cursor: pointer;
    }
    .ncenter img { width: 100%; height: 100%; object-fit: cover; display: block; }
    .voice-overlay {
      position: fixed; inset: 0; z-index: 99;
      background: radial-gradient(circle at center, #1d113a, #05030a 75%);
      display: flex; flex-direction: column; justify-content: space-between; align-items: center;
      padding: 36px 20px 44px;
    }
    .galaxy {
      width: 190px; height: 190px; border-radius: 50%; overflow: hidden;
      border: 3px solid #67e8f9;
      box-shadow: 0 0 60px rgba(34,211,238,0.6);
      animation: pulse 2.2s infinite ease-in-out;
    }
    .galaxy img { width: 100%; height: 100%; object-fit: cover; }
    .galaxy.thinking { border-color: #f472b6; box-shadow: 0 0 65px rgba(236,72,153,0.65); }
    .galaxy.speaking { border-color: #fb923c; box-shadow: 0 0 65px rgba(251,146,60,0.65); }
    @keyframes pulse { 0%,100% { transform: scale(1); } 50% { transform: scale(1.07); } }
    @keyframes floaty { 0%,100% { transform: translateY(0); } 50% { transform: translateY(-8px); } }
    .vcontrols { display: flex; gap: 28px; align-items: center; }
    .vbtn {
      width: 62px; height: 62px; border-radius: 50%; border: 0; color: #fff;
      background: rgba(255,255,255,0.12); font-size: 20px; cursor: pointer;
    }
    .vbtn.end { width: 70px; height: 70px; background: #ef4444; font-size: 24px; }
    .login-overlay {
      position: fixed; inset: 0; z-index: 120;
      background: radial-gradient(circle at top, #2d124a, #080412 75%);
      display: grid; place-items: center; padding: 20px;
    }
    .login-card {
      width: 100%; max-width: 340px; text-align: center;
      background: rgba(255,255,255,0.1); border: 1px solid rgba(255,255,255,0.28);
      backdrop-filter: blur(22px); border-radius: 26px; padding: 24px 20px;
      box-shadow: 0 18px 40px rgba(0,0,0,0.45);
    }
    .login-avatar {
      width: 96px; height: 96px; border-radius: 50%; margin: 0 auto 12px;
      border: 3px solid #f472b6; overflow: hidden;
      animation: floaty 2.6s ease-in-out infinite;
    }
    .login-avatar img { width: 100%; height: 100%; object-fit: cover; }
    .linp {
      width: 100%; padding: 11px 13px; border-radius: 12px; margin-top: 10px;
      border: 1px solid var(--border); background: rgba(0,0,0,0.38); color: #fff; font-size: 14px;
    }
  </style>
</head>
<body>
  <!-- CUTE ANIMATED LOGIN -->
  <div id="loginOverlay" class="login-overlay hidden">
    <div class="login-card">
      <div class="login-avatar"><img src="/maya.png" alt="Maya" /></div>
      <div style="font-size:20px;font-weight:800;">Welcome to Maya AI</div>
      <div style="font-size:12px;color:#e9d5ff;margin-top:4px;">Apne Gmail se login karo ✨</div>
      <input id="loginName" class="linp" placeholder="Tumhara naam..." />
      <input id="loginEmail" class="linp" type="email" placeholder="example@gmail.com" />
      <button class="send-btn" style="width:100%;margin-top:14px;font-size:15px;font-weight:700;" onclick="doLogin()">Start Maya AI</button>
    </div>
  </div>

  <div class="topbar">
    <div>
      <div class="brand">MAYA <span>AI</span></div>
      <div class="sub" id="userGreet">Your Personal Jarvis Assistant</div>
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
    <div class="ask-bar" style="position:sticky;bottom:86px;background:rgba(18,11,36,0.9);">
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
    <div class="sec-title">GEMINI API KEY (APNA KEY DAALO)</div>
    <div class="panel">
      <input id="apiKeyInput" class="linp" style="margin-top:0;" placeholder="Paste your Gemini API key..." />
      <div style="display:flex;gap:8px;margin-top:10px;align-items:center;">
        <button class="btn" onclick="saveApiKey()">Save Key</button>
        <span id="connPill" style="font-size:12px;color:#cbd5e1;">Not set</span>
      </div>
    </div>

    <div class="sec-title">AI & APP SETTINGS</div>
    <div class="panel">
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
        <div><b>Look & Feel (3D Glass)</b><small>Theme switch</small></div>
        <div style="display:flex;gap:5px;flex-wrap:wrap;justify-content:flex-end;">
          <button class="btn" onclick="setTheme('')">Galaxy</button>
          <button class="btn" onclick="setTheme('glass3d')">3D Glass</button>
          <button class="btn" onclick="setTheme('rose')">Rose</button>
          <button class="btn" onclick="setTheme('neon')">Neon</button>
        </div>
      </div>
      <div class="srow">
        <div><b>Keep Screen Awake</b><small>Listening ke time screen on</small></div>
        <button id="swWake" class="switch" onclick="toggleWake()"></button>
      </div>
      <div class="srow">
        <div><b>Account</b><small id="accEmail">Not logged in</small></div>
        <button class="btn" onclick="logout()">Logout</button>
      </div>
      <div class="srow">
        <div><b>Chats & Memory</b><small id="memCount">0 saved messages</small></div>
        <button class="btn" onclick="clearHistory()">Clear</button>
      </div>
    </div>
  </div>

  <!-- JARVIS VOICE OVERLAY -->
  <div id="voiceOverlay" class="voice-overlay hidden">
    <div style="font-size:22px;font-weight:700;">Maya AI</div>
    <div style="text-align:center;">
      <div id="galaxyOrb" class="galaxy"><img src="/maya.png" alt="Maya" /></div>
      <div id="vStatus" style="margin-top:24px;font-size:18px;font-weight:600;">Maya is listening...</div>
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
    <div class="ncenter" onclick="openVoice()"><img src="/maya.png" alt="Maya" /></div>
    <div class="nbtn" id="nav-history" onclick="switchTab('history')"><span>🕒</span>History</div>
    <div class="nbtn" id="nav-settings" onclick="switchTab('settings')"><span>⚙</span>Settings</div>
  </div>

  <script>
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    const rec = SpeechRec ? new SpeechRec() : null;
    const hasTTS = typeof window.speechSynthesis !== "undefined" && typeof SpeechSynthesisUtterance !== "undefined";
    let inCall = false, speaking = false, muted = false, autoLoop = true, wakeLock = null;
    let history = JSON.parse(localStorage.getItem("maya_hist") || "[]");
    let userApiKey = localStorage.getItem("maya_gemini_key") || "";
    let userTheme = localStorage.getItem("maya_theme") || "glass3d";
    let userEmail = localStorage.getItem("maya_email") || "";
    let userName = localStorage.getItem("maya_name") || "";

    document.body.className = userTheme;
    document.getElementById("apiKeyInput").value = userApiKey;
    refreshKeyStatus();
    if (!userEmail) {
      document.getElementById("loginOverlay").classList.remove("hidden");
    } else {
      document.getElementById("userGreet").textContent = "Hi " + (userName || "Boss") + " • Maya Ready";
      document.getElementById("accEmail").textContent = userEmail;
    }

    function doLogin() {
      const n = document.getElementById("loginName").value.trim() || "Boss";
      const e = document.getElementById("loginEmail").value.trim();
      if (!e || !e.includes("@")) return alert("Sahi Gmail ID daalo.");
      userName = n; userEmail = e;
      localStorage.setItem("maya_name", n);
      localStorage.setItem("maya_email", e);
      document.getElementById("userGreet").textContent = "Hi " + n + " • Maya Ready";
      document.getElementById("accEmail").textContent = e;
      document.getElementById("loginOverlay").classList.add("hidden");
    }
    function logout() {
      localStorage.removeItem("maya_email");
      document.getElementById("loginOverlay").classList.remove("hidden");
    }
    function saveApiKey() {
      userApiKey = document.getElementById("apiKeyInput").value.trim();
      localStorage.setItem("maya_gemini_key", userApiKey);
      refreshKeyStatus();
      alert(userApiKey ? "Gemini API Key save ho gayi!" : "API Key hata di gayi.");
    }
    function refreshKeyStatus() {
      const ok = !!userApiKey;
      const badge = document.getElementById("apiBadge");
      const pill = document.getElementById("connPill");
      badge.textContent = ok ? "Key Ready" : "No Key";
      pill.textContent = ok ? "Saved in device" : "Key Missing";
      badge.style.background = ok ? "rgba(34,197,94,0.18)" : "rgba(239,68,68,0.2)";
      badge.style.color = ok ? "#86efac" : "#fca5a5";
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
    function setTheme(name) {
      document.body.className = name;
      localStorage.setItem("maya_theme", name);
    }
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
      el.innerHTML = history.map(m => `<div class="msg ${m.role === 'user' ? 'user' : 'bot'}">${m.text}</div>`).join("") || `<div class="msg bot">Hey ${userName || 'Boss'}, main Maya hoon! Settings mein apni Gemini API key daal do.</div>`;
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
        setOrbState("", "Tap Maya to Talk");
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
          else setOrbState("", "Tap Maya to Talk");
        };
        window.speechSynthesis.speak(u);
      } catch (_) { speaking = false; }
    }

    function runAction(type, query = "") {
      if (type === "whatsapp") {
        window.location.href = "whatsapp://send?text=";
      } else if (type === "dial") {
        window.location.href = "tel:";
      } else if (type === "play_song") {
        window.open("https://www.youtube.com/results?search_query=" + encodeURIComponent(query), "_blank");
      }
    }

    async function sendMsg(msg, mode = "companion") {
      if (!msg.trim()) return;
      saveMsg("user", msg);
      document.getElementById("vText").textContent = "You: " + msg;
      setOrbState("thinking", "Maya is thinking...");
      try {
        const r = await fetch("/companion", {
          method: "POST", headers: {"Content-Type": "application/json"},
          body: JSON.stringify({ message: msg, mode, api_key: userApiKey })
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

def ask_gemini(prompt: str, mode: str, user_key: str) -> str:
    api_key = (user_key or os.getenv("GEMINI_API_KEY", "")).strip()
    if not api_key:
        return "Settings mein apni Gemini API key daal kar Save Key dabao."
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

@app.get("/maya.png")
def maya_image():
    p = Path(__file__).parent / "maya.png"
    if p.exists():
        return FileResponse(p)
    return HTMLResponse("maya.png not found", status_code=404)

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
        reply = ask_gemini(msg, req.mode, req.api_key)
    except Exception as e:
        reply = f"Gemini error: {e}"
    return {"reply": reply, "action": action}
