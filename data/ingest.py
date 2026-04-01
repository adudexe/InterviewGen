import json
import os
import asyncio
from motor.motor_asyncio import AsyncIOMotorClient
from sentence_transformers import SentenceTransformer
from dotenv import load_dotenv

load_dotenv(dotenv_path="../backend/.env")

MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
DB_NAME = "interview_db"

async def ingest_data():
    print("Connecting to MongoDB...")
    client = AsyncIOMotorClient(MONGO_URI)
    db = client[DB_NAME]
    
    print("Loading embedding model (all-MiniLM-L6-v2, 384-dimensional)...")
    model = SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')

    with open('interview_questions.json', 'r') as f:
        questions = json.load(f)

    skills_set = set()

    for idx, q in enumerate(questions):
        print(f"Processing question {idx+1}/{len(questions)}: {q['question']}")
        
        # Combine question and answer into informative chunk
        chunk_text = f"Question: {q['question']}\nAnswer: {q['answer']}"
        q['chunk'] = chunk_text
        
        # Create embedding
        embedding = model.encode(chunk_text).tolist() # Convert numpy array to list
        q['embedding'] = embedding
        
        # Keep track of skills
        skills_set.add(q['skill'])

        # Upsert or Insert
        await db['interview_questions'].update_one(
            {"question": q["question"]}, 
            {"$set": q}, 
            upsert=True
        )

    # Store list of skills in 'skills' collection
    for skill in skills_set:
        count = await db['interview_questions'].count_documents({"skill": skill})
        await db['skills'].update_one(
            {"skill": skill},
            {"$set": {"skill": skill, "question_count": count}},
            upsert=True
        )

    print("Data ingestion complete!")
    """
    NOTE TO USER:
    After running this, go to your MongoDB Atlas UI -> Database -> Search -> Create Index -> Atlas Vector Search -> JSON Editor for the `interview_questions` collection:
    {
      "fields": [
        {
          "type": "vector",
          "path": "embedding",
          "numDimensions": 384,
          "similarity": "cosine"
        }
      ]
    }
    """

if __name__ == "__main__":
    asyncio.run(ingest_data())
