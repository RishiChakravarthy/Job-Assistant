import os
import streamlit as st
from pypdf import PdfReader
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

st.title("AI Job Application Assistant")

resume = st.file_uploader("Upload your resume (PDF)", type="pdf")
job = st.text_area("Paste the job description", height=200)

if st.button("Analyze"):
    if resume and job:
        reader = PdfReader(resume)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""

        prompt = f"""Compare the resume with the job description.
Give: 1) matching skills 2) missing skills 3) three tips to improve the resume.
Use only what is written in the resume. Do not invent skills.

Resume:
{text}

Job description:
{job}"""

        with st.spinner("Analyzing..."):
            response = client.chat.completions.create(
                model="openai/gpt-oss-120b",
                messages=[{"role": "user", "content": prompt}],
            )
        st.write(response.choices[0].message.content)
    else:
        st.warning("Please upload a resume and paste a job description.")