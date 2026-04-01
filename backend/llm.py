import os
import aiohttp
import json
from dotenv import load_dotenv

load_dotenv()

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1")

async def extract_skills(jd_text: str) -> list[str]:
    """Uses LLM to extract a list of skills from the Job Description."""
    try:
        async with aiohttp.ClientSession() as session:
            payload = {
                "model": OLLAMA_MODEL,
                "prompt": f"System: You are an assistant that extracts technical skills and programming languages from job descriptions. Return ONLY a comma-separated list like 'Python, SQL, React', and absolutely NO other text.\n\nUser: Extract skills from this JD:\n{jd_text}",
                "stream": False,
                "options": {
                    "temperature": 0.0
                }
            }
            async with session.post(OLLAMA_URL, json=payload) as response:
                result = await response.json()
                
        skills_text = result.get("response", "")
        return [s.strip() for s in skills_text.split(",") if s.strip()]
    except Exception as e:
        print(f"Error extracting skills via Ollama: {e}")
        return ["Python", "SQL", "React"] # Fallback

async def extract_jd_details(jd_text: str) -> dict:
    """Uses LLM to extract skills and a summary chunk from the Job Description."""
    try:
        async with aiohttp.ClientSession() as session:
            prompt = f"""
System: You are an assistant that extracts technical skills and a concise summary from job descriptions.
Return ONLY a valid JSON object with two keys:
1. "skills": A list of strings representing the technical skills and programming languages (e.g. ["Python", "SQL", "React"]).
2. "chunk": A concise, 2-3 sentence informative summary of the core responsibilities and domain of the job.

User: Extract details from this JD:
{jd_text}
            """
            payload = {
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "format": "json",
                "options": {
                    "temperature": 0.0
                }
            }
            async with session.post(OLLAMA_URL, json=payload) as response:
                result = await response.json()
                
        content = result.get("response", "")
        # Parse the JSON response
        parsed = json.loads(content)
        skills = parsed.get("skills", ["Python", "SQL", "React"])
        chunk = parsed.get("chunk", "This is a software engineering role requiring technical expertise.")
        
        # Ensure skills is a list of strings
        if isinstance(skills, str):
            skills = [s.strip() for s in skills.split(",") if s.strip()]
            
        return {
            "skills": skills,
            "chunk": chunk
        }
    except Exception as e:
        print(f"Error extracting JD details via Ollama: {e}")
        return {
            "skills": ["Python", "SQL", "React"],
            "chunk": "This is a software engineering role requiring technical expertise."
        }

async def evaluate_answer(question: str, user_answer: str, correct_answer: str) -> dict:
    """Evaluates the user's answer against the correct answer using an LLM."""
    prompt = f"""
    Evaluate the user's answer to the interview question.
    Question: {question}
    Correct Answer/Concept: {correct_answer}
    User Answer: {user_answer}

    Provide your evaluation in the following format:
    Score: (1-10)
    Feedback: (Constructive feedback)
    Is Correct: (Yes/No)
    """

    try:
        async with aiohttp.ClientSession() as session:
            payload = {
                "model": OLLAMA_MODEL,
                "prompt": f"System: You are an expert technical interviewer evaluating a candidate's answer.\n\nUser: {prompt}",
                "stream": False,
                "options": {
                    "temperature": 0.2
                }
            }
            async with session.post(OLLAMA_URL, json=payload) as response:
                result = await response.json()
                
        content = result.get("response", "")
        # Robust parsing using regex
        import re
        
        score_match = re.search(r'Score[\s*:]+?(\d+)', content, re.IGNORECASE)
        score = score_match.group(1) if score_match else "0"
        
        is_correct_match = re.search(r'Is Correct[\s*:]+?(Yes|No|True|False)', content, re.IGNORECASE)
        is_correct = True
        if is_correct_match:
            is_correct = is_correct_match.group(1).lower() in ['yes', 'true']
            
        feedback_match = re.search(r'Feedback[\s*:]+?(.*)', content, re.IGNORECASE | re.DOTALL)
        if feedback_match:
            # Try to cut off before the next common field if it's there
            feedback = re.split(r'\n\*?\*?Is Correct', feedback_match.group(1), flags=re.IGNORECASE)[0].strip()
        else:
            feedback = content.strip()
        
        return {
            "score": score,
            "feedback": feedback,
            "is_correct": is_correct
        }
    except Exception as e:
        print(f"Error evaluating answer via Ollama: {e}")
        return {
            "score": "5",
            "feedback": "Unable to evaluate at this time due to an error.",
            "is_correct": False
        }

async def generate_overall_feedback(results: list[dict]) -> dict:
    """Evaluates the entire interview performance using an LLM to generate strengths and weaknesses."""
    
    # Construct a summary string of the entire interview
    interview_summary = ""
    for idx, r in enumerate(results):
        interview_summary += f"\n--- Question {idx+1} ({r.get('skill', 'Unknown Skill')}) ---\n"
        interview_summary += f"Question: {r.get('question')}\n"
        interview_summary += f"User Answer: {r.get('user_answer')}\n"
        interview_summary += f"Score Given: {r.get('score')}/10\n"
        interview_summary += f"Feedback Given: {r.get('feedback')}\n"

    prompt = f"""
    You are an expert technical interviewer. I will provide you with a transcript of a mock interview, including the questions asked, the user's answers, and the scores/feedback given for each answer.
    
    Based on this complete performance, provide:
    1. A list of 2-3 specific Strengths the candidate showed.
    2. A list of 2-3 specific Areas for Improvement (Weaknesses).
    
    Here is the interview transcript:
    {interview_summary}
    
    Respond STRICTLY in the following JSON format without any other markdown or text:
    {{
      "strengths": ["string", "string"],
      "weaknesses": ["string", "string"]
    }}
    """

    try:
        async with aiohttp.ClientSession() as session:
            payload = {
                "model": OLLAMA_MODEL,
                "prompt": prompt,
                "stream": False,
                "format": "json",
                "options": {
                    "temperature": 0.3
                }
            }
            async with session.post(OLLAMA_URL, json=payload, timeout=60) as response:
                result = await response.json()
                
        content = result.get("response", "")
        # Parse the JSON response
        parsed = json.loads(content)
        return {
            "strengths": parsed.get("strengths", ["Clear communication"]),
            "weaknesses": parsed.get("weaknesses", ["Could go into more technical depth"])
        }
    except Exception as e:
        print(f"Error generating overall feedback via Ollama: {e}")
        return {
            "strengths": ["Completed the interview successfully"],
            "weaknesses": ["Specific areas for improvement could not be generated at this time"]
        }
