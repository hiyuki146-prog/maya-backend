from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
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

@app.get("/")
def home():
    return {"status": "Maya backend chal raha hai"}

@app.post("/companion")
def companion(req: ChatRequest):
    msg = req.message.lower()
    if "gaana" in msg or "song" in msg:
        return {
            "reply": "Haan, gaana chala rahi hoon.",
            "action": {"type": "play_song", "query": req.message},
        }
    return {
        "reply": f"Tumne kaha: {req.message}. Main sun rahi hoon dost!",
        "action": None,
    }
  
