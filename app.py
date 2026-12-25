import os
import uuid
import streamlit as st
from pypdf import PdfReader
from groq import Groq
from dotenv import load_dotenv
import chromadb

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

        # split into 500-character chunks with 100 overlap
        chunks = [text[i:i + 500] for i in range(0, len(text), 400)]

        chroma = chromadb.Client()
        db = chroma.create_collection(f"resume-{uuid.uuid4().hex}")
        db.add(documents=chunks, ids=[str(i) for i in range(len(chunks))])

        lines = [line for line in job.splitlines() if line.strip()]
        results = db.query(query_texts=lines, n_results=min(2, len(chunks)))
        matches = []
        for docs in results["documents"]:
            for doc in docs:
                if doc not in matches:
                    matches.append(doc)
        chroma.delete_collection(db.name)
        context = "\n\n".join(matches)

        prompt = f"""Compare the resume with the job description.
Give: 1) matching skills 2) missing skills 3) three tips to improve the resume.
Use only what is written in the resume. Do not invent skills.

Resume:
{context}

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

st.header("Mock Interview")

def ask_ai(prompt):
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[{"role": "user", "content": prompt}],
    )
    return response.choices[0].message.content

if st.button("Ask me a question"):
    if resume and job:
        resume_text = "".join(p.extract_text() or "" for p in PdfReader(resume).pages)
        asked = st.session_state.setdefault("asked", [])
        question = ask_ai(
            f"Ask one short interview question for a fresher.\n"
            f"Resume: {resume_text}\nJob: {job}\n"
            f"Do not repeat these: {asked}\nReturn only the question."
        )
        asked.append(question)
        st.session_state.question = question
    else:
        st.warning("Please upload a resume and paste a job description.")

if "question" in st.session_state:
    st.write(st.session_state.question)
    answer = st.text_area("Your answer")
    if st.button("Check my answer") and answer:
        st.write(ask_ai(
            f"Question: {st.session_state.question}\nAnswer: {answer}\n"
            "Give a score out of 10, what was good, what to improve, "
            "and a short sample answer in simple English."
        ))