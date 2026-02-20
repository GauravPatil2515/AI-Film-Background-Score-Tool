from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import os, httpx, json, random

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class Req(BaseModel):
    data: str = ""

INSTRUMENTS = {
    "happy": ["piano", "strings", "flute", "harp", "glockenspiel"],
    "sad": ["cello", "violin", "oboe", "english horn", "piano"],
    "tense": ["timpani", "low brass", "synth bass", "staccato strings", "snare drum"],
    "romantic": ["violin", "harp", "french horn", "celesta", "acoustic guitar"],
    "dark": ["low cello", "contrabassoon", "bass clarinet", "tubular bells", "synth pad"],
    "epic": ["full orchestra", "choir", "taiko drums", "brass fanfare", "pipe organ"],
    "mysterious": ["vibraphone", "muted trumpet", "glass harmonica", "prepared piano", "wind chimes"],
    "peaceful": ["acoustic guitar", "flute", "wind chimes", "soft strings", "music box"],
}

TEMPOS = {"slow": "Adagio (60-70 BPM)", "medium": "Moderato (90-110 BPM)", "fast": "Allegro (130-160 BPM)"}
KEYS = {"happy": "C Major", "sad": "D Minor", "tense": "F# Minor", "romantic": "Ab Major", "dark": "Eb Minor", "epic": "Bb Major", "mysterious": "B Minor", "peaceful": "G Major"}
DYNAMICS = {"happy": "mf → f", "sad": "pp → mp", "tense": "sfz, crescendo", "romantic": "p → mf", "dark": "ppp → ff", "epic": "ff → fff", "mysterious": "pp with swells", "peaceful": "pp → p"}

def detect_mood(text):
    text = text.lower()
    moods = {"happy": ["happy", "joy", "celebration", "wedding", "comedy", "fun", "bright", "cheerful"],
             "sad": ["sad", "grief", "loss", "funeral", "cry", "tears", "melancholy", "tragic"],
             "tense": ["tense", "chase", "thriller", "suspense", "danger", "action", "battle", "fight"],
             "romantic": ["love", "romantic", "kiss", "embrace", "passion", "heart", "tender"],
             "dark": ["dark", "horror", "evil", "villain", "nightmare", "death", "doom", "shadow"],
             "epic": ["epic", "hero", "victory", "triumph", "war", "grand", "power", "glory"],
             "mysterious": ["mystery", "secret", "detective", "clue", "unknown", "fog", "hidden"],
             "peaceful": ["peace", "calm", "nature", "sunrise", "meadow", "gentle", "serene", "quiet"]}
    for mood, keywords in moods.items():
        if any(k in text for k in keywords):
            return mood
    return random.choice(list(INSTRUMENTS.keys()))

def local_score(text):
    if not text.strip():
        return "Please describe a film scene (e.g., 'a tense chase through dark alleys at night')."
    mood = detect_mood(text)
    insts = random.sample(INSTRUMENTS[mood], min(3, len(INSTRUMENTS[mood])))
    tempo = random.choice(list(TEMPOS.values()))
    key = KEYS[mood]
    dyn = DYNAMICS[mood]
    techniques = random.choice(["legato phrasing", "tremolo effects", "pizzicato accents", "arco sustained notes", "staccato rhythms"])
    structure = random.choice(["ABA (intro → climax → resolution)", "through-composed (building tension)", "rondo (recurring theme with variations)", "binary (contrast between two themes)"])
    return (f"🎬 Scene Mood: {mood.upper()}\n\n"
            f"🎵 Recommended Score:\n"
            f"  Key: {key}\n"
            f"  Tempo: {tempo}\n"
            f"  Dynamics: {dyn}\n\n"
            f"🎻 Instrumentation:\n"
            f"  Primary: {insts[0]}\n"
            f"  Secondary: {insts[1] if len(insts)>1 else 'N/A'}\n"
            f"  Accent: {insts[2] if len(insts)>2 else 'N/A'}\n\n"
            f"🎼 Structure: {structure}\n"
            f"🎹 Technique: {techniques}\n\n"
            f"💡 Direction: Build the score around {insts[0]} carrying the main melody, "
            f"with {insts[1] if len(insts)>1 else 'supporting instruments'} providing harmonic depth. "
            f"Use {techniques} to enhance the {mood} atmosphere.")

async def ai_score(text):
    prompt = f"You are a film composer AI. Given this scene description, provide a detailed background score recommendation including mood, key, tempo, instruments, dynamics, structure, and creative direction. Be specific and practical. Scene: {text}"
    or_key = os.environ.get("OPENROUTER_API_KEY", "")
    if or_key:
        try:
            async with httpx.AsyncClient(timeout=10) as c:
                r = await c.post("https://openrouter.ai/api/v1/chat/completions",
                    headers={"Authorization": f"Bearer {or_key}"},
                    json={"model": "google/gemini-2.0-flash-001", "messages": [{"role": "user", "content": prompt}]})
                return r.json()["choices"][0]["message"]["content"]
        except Exception:
            pass
    hf_key = os.environ.get("HUGGINGFACE_API_KEY", "")
    if hf_key:
        try:
            async with httpx.AsyncClient(timeout=10) as c:
                r = await c.post("https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.3",
                    headers={"Authorization": f"Bearer {hf_key}"},
                    json={"inputs": prompt, "parameters": {"max_new_tokens": 500}})
                data = r.json()
                if isinstance(data, list) and data:
                    return data[0].get("generated_text", "")
        except Exception:
            pass
    groq_key = os.environ.get("GROQ_API_KEY", "")
    if groq_key:
        try:
            async with httpx.AsyncClient(timeout=10) as c:
                r = await c.post("https://api.groq.com/openai/v1/chat/completions",
                    headers={"Authorization": f"Bearer {groq_key}"},
                    json={"model": "llama-3.3-70b-versatile", "messages": [{"role": "user", "content": prompt}]})
                return r.json()["choices"][0]["message"]["content"]
        except Exception:
            pass
    return None

@app.post("/solve")
async def solve(req: Req):
    text = req.data.strip()
    if not text:
        return {"output": "Please describe a film scene (e.g., 'a tense chase through dark alleys at night')."}
    result = await ai_score(text)
    if not result:
        result = local_score(text)
    return {"output": result}

@app.get("/", response_class=HTMLResponse)
async def index():
    with open("index.html") as f:
        return f.read()

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 8000)))
