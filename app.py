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
  <title>Maya Voice</title>
  <style>
    body { font-family: sans-serif; background: #111; color: #fff; padding: 24px; }
    button { padding: 12px 18px; font-size: 16px; margin-right: 8px; border-radius: 8px; border: 0; }
    #start { background: #22c55e; color: #000; }
    #stop { background: #ef4444; color: #fff; }
    #status { margin: 16px 0; color: #93c5fd; }
    #log { white-space: pre-wrap; background: #1c1c1c; padding: 14px; border-radius: 10px; }
  </style>
</head>
<body>
  <h2>Maya Voice Call</h2>
  <button id="start">Start Call</button>
  <button id="stop">End Call</button>
  <div id="status">Idle</div>
  <div id="log"></div>
  <script>
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    const rec = SpeechRec ? new SpeechRec() : null;
    let inCall = false, speaking = false;
    const statusEl = document.getElementById("status");
    const logEl = document.getElementById("log");
    const log = (t) => { logEl.textContent = t + "\\n" + logEl.textContent; };

    function restartListen() {
      if (!rec || !inCall || speaking) return;
      try { rec.start(); } catch (_) {}
    }

    function speak(text) {
      speaking = true;
      statusEl.textContent = "Bol rahi hoon...";
      window.speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(text);
      u.lang = "hi-IN";
      u.onend = u.onerror = () => { speaking = false; restartListen(); };
      window.speechSynthesis.speak(u);
    }

    if (rec) {
      rec.lang = "hi-IN";
      rec.interimResults = false;
      rec.onstart = () => { if (!speaking) statusEl.textContent = "Sun rahi hoon..."; };
      rec.onresult = async (e) => {
        const msg = e.results[0][0].transcript;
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
      };
      rec.onerror = rec.onend = () => {
        if (inCall && !speaking) setTimeout(restartListen, 500);
      };
    }

    document.getElementById("start").onclick = () => {
      if (!rec) return alert("Is browser mein voice recognition support nahi hai.");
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
        return {"reply": "Dialer kholne ka signal bhej rahi hoon.", "action": {"type": "dial", "query": req.message}}
    return {"reply": f"Tumne kaha: {req.message}. Main sun rahi hoon dost!", "action": None}
        
