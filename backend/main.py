from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models import JDRequest, AnswerRequest
from llm import extract_skills, extract_jd_details, evaluate_answer, generate_overall_feedback
from database import setup_db, get_questions_by_skills
import database
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await setup_db()
    yield
    # Shutdown

app = FastAPI(title="Interview Prep System", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

async def process_jd(jd_text: str):
    jd_words = len(jd_text.split())
    query_embedding = None
    
    if jd_words > 30:
        details = await extract_jd_details(jd_text)
        skills = details.get("skills", [])
        chunk = details.get("chunk", "")
        if chunk and database.embedding_model:
            query_embedding = database.embedding_model.encode(chunk).tolist()
    else:
        skills = await extract_skills(jd_text)
        
    return skills, query_embedding

@app.post("/parse-jd")
async def parse_jd(req: JDRequest):
    skills, query_embedding = await process_jd(req.job_description)
    questions = await get_questions_by_skills(skills, req.difficulty, req.num_questions, query_embedding)
    return {
        "skills_detected": skills,
        "available_questions": len(questions)
    }

@app.post("/start-interview")
async def start_interview(req: JDRequest):
    skills, query_embedding = await process_jd(req.job_description)
    questions = await get_questions_by_skills(skills, req.difficulty, req.num_questions, query_embedding)
    return {"questions": questions}

@app.post("/submit-answer")
async def submit_answer(req: AnswerRequest):
    evaluation = await evaluate_answer(req.question, req.user_answer, req.correct_answer)
    return evaluation

@app.post("/interview-feedback")
async def get_feedback(results: list[dict]):
    # results containing questions and individual scores to aggregate
    # simple aggregation logic here or pass to LLM
    import re
    total = 0
    for r in results:
        raw_score = r.get("score")
        if raw_score is None:
            raw_score = 0
        elif isinstance(raw_score, str):
            match = re.search(r'\d+', raw_score)
            raw_score = int(match.group()) if match else 0
        try:
            total += int(raw_score)
        except ValueError:
            pass
            
    total_score = total / len(results) if len(results) > 0 else 0
    
    # Generate dynamic feedback based on the actual answers
    dynamic_feedback = await generate_overall_feedback(results)
    
    return {
        "score": f"{total_score:.1f}/10",
        "strengths": dynamic_feedback.get("strengths", []),
        "weaknesses": dynamic_feedback.get("weaknesses", [])
    }
