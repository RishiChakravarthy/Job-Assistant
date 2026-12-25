# AI Job Application Assistant

Compares your resume with a job description and runs a mock interview.

## Features
- Matching and missing skills, with resume tips
- Resume section search using ChromaDB (RAG)
- Interview questions with score and feedback

## Tech
Python, Streamlit, ChromaDB, Groq API, pypdf

## Run
1. pip install -r requirements.txt
2. Add GROQ_API_KEY to a .env file
3. streamlit run app.py

## API
Run `python -m uvicorn api:app --reload` and open http://127.0.0.1:8000/docs