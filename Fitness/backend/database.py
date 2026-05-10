import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

MONGODB_URI = os.getenv("MONGODB_URI")
if not MONGODB_URI:
    raise ValueError("MONGODB_URI is missing from environment variables")

client = AsyncIOMotorClient(MONGODB_URI)
db = client.Personalized_Fitness_Database

async def get_collection(name: str):
    # Map frontend underscore names to backend collapsed names
    COLLECTION_MAP = {
        "body_metrics": "bodymetrics",
        "workout_plans": "workoutplans",
        "exercise_logs": "exerciselogs",
        "food_items": "fooditems",
        "nutrition_logs": "nutritionlogs",
        "nutrition_targets": "nutritiontargets",
        "water_logs": "waterlogs",
        "user_preferences": "userpreferences",
        "profiles": "profiles",
        "users": "users"
    }
    actual_name = COLLECTION_MAP.get(name, name)
    return db[actual_name]
