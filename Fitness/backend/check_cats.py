import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

async def check_cats():
    uri = os.getenv("MONGODB_URI")
    client = AsyncIOMotorClient(uri)
    db = client.Personalized_Fitness_Database
    
    print("--- Food Categories ---")
    foods = await db.food_items.distinct("category")
    print(foods)
    
    print("\n--- Exercise Categories ---")
    exercises = await db.exercises.distinct("category")
    print(exercises)
    
    client.close()

if __name__ == "__main__":
    asyncio.run(check_cats())
