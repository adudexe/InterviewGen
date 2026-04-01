import os
from motor.motor_asyncio import AsyncIOMotorClient
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = "interview_db"

client = None
db = None
embedding_model = None

async def setup_db():
    global client, db, embedding_model
    client = AsyncIOMotorClient(MONGO_URI)
    db = client[DB_NAME]
    # Initialize the MiniLM model for creating embeddings of JD / Queries
    embedding_model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')

async def get_questions_by_skills(skills: list[str], difficulty: str, limit: int = 5, query_embedding: list[float] = None):
    """
    Search MongoDB for questions matching skills and difficulty.
    If full Vector Search is set up, we could embed the skills string and run vectorSearch.
    Here we show a hybrid approach: string matching skill + vector search logic placeholder.
    """
    import re
    # Create case-insensitive regex for skills
    skill_regexes = [re.compile(f"^{re.escape(s)}$", re.IGNORECASE) for s in skills]

    # Handle difficulties mapping (e.g. beginner/easy, advanced/hard)
    difficulty_map = {
        "easy": ["easy", "beginner", "basic"],
        "medium": ["medium", "intermediate"],
        "hard": ["hard", "advanced", "expert"]
    }
    
    # Get mapped difficulties, fallback to just the requested difficulty
    mapped_diffs = difficulty_map.get(difficulty.lower(), [difficulty.lower()])
    
    # Create case-insensitive regex for difficulties
    diff_regexes = [re.compile(f"^{re.escape(d)}$", re.IGNORECASE) for d in mapped_diffs]

    questions = []
    
    # Calculate how many questions to fetch per skill
    if not skills:
        return []
        
    base_count = limit // len(skills)
    remainder = limit % len(skills)
    
    # Process each skill individually to ensure fair distribution
    for idx, skill in enumerate(skills):
        skill_regex = re.compile(f"^{re.escape(skill)}$", re.IGNORECASE)
        # Add 1 to the count for the first 'remainder' skills
        current_limit = base_count + (1 if idx < remainder else 0)
        
        if current_limit == 0:
            continue
            
        if query_embedding:
            # When embedding is present, start with vector search
            pipeline = [
                {
                    "$vectorSearch": {
                        "index": "default",
                        "path": "embedding",
                        "queryVector": query_embedding,
                        "numCandidates": 100,
                        "limit": 100
                    }
                },
                {"$match": {
                    "skill": skill_regex,
                    "difficulty": {"$in": diff_regexes}
                }},
                {"$limit": current_limit}
            ]
        else:
            # Classic random sampling
            pipeline = [
                {"$match": {
                    "skill": skill_regex,
                    "difficulty": {"$in": diff_regexes}
                }},
                {"$sample": {"size": current_limit}}
            ]
            
        skill_questions = await db["interview_questions"].aggregate(pipeline).to_list(length=current_limit)
        
        # Fallback 1: Ignore difficulty if we didn't get enough
        if len(skill_questions) < current_limit:
            needed = current_limit - len(skill_questions)
            existing_ids = [q["_id"] for q in skill_questions]
            
            if query_embedding:
                pipeline = [
                    {
                        "$vectorSearch": {
                            "index": "default",
                            "path": "embedding",
                            "queryVector": query_embedding,
                            "numCandidates": 100,
                            "limit": 100
                        }
                    },
                    {"$match": {
                        "skill": skill_regex,
                        "_id": {"$nin": existing_ids}
                    }},
                    {"$limit": needed}
                ]
            else:
                pipeline = [
                    {"$match": {
                        "skill": skill_regex,
                        "_id": {"$nin": existing_ids}
                    }},
                    {"$sample": {"size": needed}}
                ]
            skill_questions.extend(await db["interview_questions"].aggregate(pipeline).to_list(length=needed))
            
        questions.extend(skill_questions)
        
    # Final Fallback: if we still don't have enough questions (e.g. some skills had 0 questions),
    # fill the rest with random questions from the matched skills, or just random questions overall
    if len(questions) < limit:
        needed = limit - len(questions)
        existing_ids = [q["_id"] for q in questions]
        
        skill_regexes = [re.compile(f"^{re.escape(s)}$", re.IGNORECASE) for s in skills]
        
        # Try to fill with any difficulty from the detected skills
        pipeline = [
            {"$match": {
                "_id": {"$nin": existing_ids},
                "skill": {"$in": skill_regexes}
            }},
            {"$sample": {"size": needed}}
        ]
        extra_q = await db["interview_questions"].aggregate(pipeline).to_list(length=needed)
        questions.extend(extra_q)
        
    if len(questions) < limit:
        needed = limit - len(questions)
        existing_ids = [q["_id"] for q in questions]
        
        # Final desperate fallback: just any random questions
        pipeline = [
            {"$match": {"_id": {"$nin": existing_ids}}},
            {"$sample": {"size": needed}}
        ]
        extra_q = await db["interview_questions"].aggregate(pipeline).to_list(length=needed)
        questions.extend(extra_q)
        
    # Shuffle the final combined list so skills aren't clumped together
    import random
    random.shuffle(questions)

    # Format output
    result = []
    for q in questions:
        result.append({
            "id": str(q["_id"]),
            "question": q["question"],
            "correct_answer": q["answer"],
            "skill": q["skill"]
        })
    return result
