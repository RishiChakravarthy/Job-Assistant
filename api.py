import os
from fastapi import FastAPI, UploadFile, File, Form
from pypdf import PdfReader
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
app = FastAPI(title="AI Job Application Assistant")

@app.post("/analyze")
def analyze(resume: UploadFile = File(...), job: str = Form(...)):
    text = "".join(p.extract_text() or "" for p in PdfReader(resume.file).pages)
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content":
            f"List matching skills, missing skills and three resume tips.\n"
            f"Resume:\n{text}\nJob:\n{job}"}],
    )
    return {"result": response.choices[0].message.content}