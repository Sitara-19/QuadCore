
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from faster_whisper import WhisperModel
import os
from translate import Translator
app = FastAPI(title="MediBridge Voice Triage")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

model = WhisperModel("small", device="cpu", compute_type="int8")

@app.get("/")
def home():
    return {"message": "MediBridge is running"}

@app.post("/voice/triage")
async def voice_triage(audio: UploadFile = File(...)):
    os.makedirs("uploads", exist_ok=True)

    file_path = os.path.join("uploads", audio.filename)

    with open(file_path, "wb") as f:
        f.write(await audio.read())

   
    segments, info = model.transcribe(
        file_path,
        language="kn",
        task="transcribe",
        beam_size=5,
        vad_filter=False
    )

    segments = list(segments)

    transcript = " ".join(segment.text.strip() for segment in segments)


    transcript = " ".join(segment.text.strip() for segment in segments)

    print("DETECTED LANGUAGE:", info.language)
    print("TRANSCRIPT:", transcript)

    return {
        "filename": audio.filename,
        "language": info.language,
        "transcript": transcript
    }
@app.get("/translate")
def translate_text(text: str):
    try:
        translator = Translator(
            from_lang="kn",
            to_lang="en"
        )

        english_text = translator.translate(text)

        return {
            "kannada_text": text,
            "english_text": english_text
        }

    except Exception as e:
        return {
            "error": "Translation failed",
            "details": str(e)
        }