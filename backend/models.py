from pydantic import BaseModel
from typing import List

class JDRequest(BaseModel):
    job_description: str
    difficulty: str
    num_questions: int = 5

class AnswerRequest(BaseModel):
    question: str
    user_answer: str
    correct_answer: str
