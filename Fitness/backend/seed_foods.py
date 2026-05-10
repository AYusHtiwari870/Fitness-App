import asyncio
import os
import datetime
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

async def seed_foods():
    uri = os.getenv("MONGODB_URI")
    client = AsyncIOMotorClient(uri)
    db = client.Personalized_Fitness_Database
    
    foods = [
        {"name": "Oatmeal", "category": "grain", "serving_size_g": 100, "calories": 389, "protein_g": 16.9, "carbs_g": 66.3, "fat_g": 6.9, "fiber_g": 10.6, "sodium_mg": 2, "potassium_mg": 429, "calcium_mg": 54, "iron_mg": 4.7, "magnesium_mg": 177, "primary_nutrient": "Carbs"},
        {"name": "Chicken Breast", "category": "non_veg", "serving_size_g": 100, "calories": 165, "protein_g": 31.0, "carbs_g": 0, "fat_g": 3.6, "fiber_g": 0, "sodium_mg": 74, "potassium_mg": 256, "calcium_mg": 15, "iron_mg": 1.0, "magnesium_mg": 29, "primary_nutrient": "Protein"},
        {"name": "Greek Yogurt", "category": "dairy", "serving_size_g": 100, "calories": 59, "protein_g": 10.0, "carbs_g": 3.6, "fat_g": 0.4, "fiber_g": 0, "sodium_mg": 36, "potassium_mg": 141, "calcium_mg": 110, "iron_mg": 0.1, "magnesium_mg": 11, "primary_nutrient": "Protein"},
        {"name": "Banana", "category": "fruit", "serving_size_g": 100, "calories": 89, "protein_g": 1.1, "carbs_g": 22.8, "fat_g": 0.3, "fiber_g": 2.6, "sodium_mg": 1, "potassium_mg": 358, "calcium_mg": 5, "iron_mg": 0.3, "magnesium_mg": 27, "primary_nutrient": "Carbs"},
        {"name": "Paneer", "category": "veg", "serving_size_g": 100, "calories": 265, "protein_g": 18.0, "carbs_g": 1.2, "fat_g": 20.8, "fiber_g": 0, "sodium_mg": 15, "potassium_mg": 50, "calcium_mg": 208, "iron_mg": 0.2, "magnesium_mg": 15, "primary_nutrient": "Fat"},
        {"name": "Almonds", "category": "nut_seed", "serving_size_g": 30, "calories": 173, "protein_g": 6.3, "carbs_g": 6.1, "fat_g": 15.0, "fiber_g": 3.5, "sodium_mg": 0, "potassium_mg": 200, "calcium_mg": 76, "iron_mg": 1.1, "magnesium_mg": 81, "primary_nutrient": "Fat"}
    ]
    
    await db.food_items.delete_many({})
    await db.food_items.insert_many(foods)
    print(f"Seeded {len(foods)} food items.")
    
    client.close()

if __name__ == "__main__":
    asyncio.run(seed_foods())
