from fastapi import FastAPI
from pydantic import BaseModel
from groq import Groq
from gtts import gTTS
import os
from dotenv import load_dotenv
from moviepy.editor import ImageClip, AudioFileClip
load_dotenv()

app = FastAPI()

# Load Groq API
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# Request model
class Question(BaseModel):
    question: str

@app.post("/ask")
def ask_question(data: Question):
    user_question = data.question

    # 1. Generate Answer (LLM)
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[
            {"role": "system", "content": "Explain in short and simple (5-6 lines)."},
            {"role": "user", "content": user_question}
        ]
    )

    answer = response.choices[0].message.content

    # 2. Generate Audio
    audio_path = f"audio/output.mp3"
    tts = gTTS(answer)
    tts.save(audio_path)
    # 3. Create Video
    image_path = "sample.jpg"   # abhi static image use karenge
    video_path = "video/output.mp4"

    audio_clip = AudioFileClip(audio_path)
    image_clip = ImageClip(image_path).set_duration(audio_clip.duration)

    video = image_clip.set_audio(audio_clip)
    video.write_videofile(video_path, fps=24)
    return {
        "question": user_question,
        "answer": answer,
        "audio_file": audio_path,
        "video_file": video_path
    }