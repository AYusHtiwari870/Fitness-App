import asyncio
import os
import requests
import json
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

async def get_ai_data(prompt: str):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-3-flash-preview:generateContent?key={GEMINI_API_KEY}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}]
    }
    r = requests.post(url, json=payload)
    if r.status_code != 200:
        raise Exception(f"AI Error: {r.text}")
    
    text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
    # Extract JSON
    start = text.find("[")
    end = text.rfind("]") + 1
    return json.loads(text[start:end])

async def ai_seed():
    print("Asking AI to generate Exercise Catalog...")
    exercise_prompt = """
    Generate a JSON list of 20 diverse fitness exercises. 
    Each object must have these fields:
    - name (string)
    - category (string, e.g. Strength, Cardio, Flexibility)
    - muscle_group (string or null)
    - equipment (string or null)
    - difficulty (string: Beginner, Intermediate, Advanced)
    - instructions (string)
    - met_value (number, e.g. 3.5, 6.0)
    
    Return ONLY the JSON array.
    """
    exercises = await get_ai_data(exercise_prompt)
    print(f"AI generated {len(exercises)} exercises.")

    print("\nAsking AI to generate Food Catalog...")
    food_prompt = """
    Generate a JSON list of 20 common food items with nutritional info per 100g.
    Each object must have these fields:
    - name (string)
    - category (string, e.g. Protein, Carbohydrates, Fruits, Vegetables)
    - serving_size_g (number, usually 100)
    - calories (number)
    - protein_g (number)
    - carbs_g (number)
    - fat_g (number)
    - fiber_g (number)
    - sodium_mg (number)
    - potassium_mg (number)
    - calcium_mg (number)
    - iron_mg (number)
    - magnesium_mg (number)
    - primary_nutrient (string or null)
    
    Return ONLY the JSON array.
    """
    foods = await get_ai_data(food_prompt)
    print(f"AI generated {len(foods)} food items.")

    print("\nConnecting to Database...")
    uri = os.getenv("MONGODB_URI")
    client = AsyncIOMotorClient(uri)
    db = client.Personalized_Fitness_Database
    
    # Clear and Insert
    print("Clearing old data and inserting AI-generated content...")
    await db.exercises.delete_many({})
    await db.exercises.insert_many(exercises)
    
    await db.fooditems.delete_many({})
    await db.fooditems.insert_many(foods)
    
    print("\nAI SEEDING COMPLETE!")
    client.close()

if __name__ == "__main__":
    asyncio.run(ai_seed())
