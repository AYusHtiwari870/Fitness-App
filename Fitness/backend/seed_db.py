import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

async def seed_database():
    load_dotenv()
    uri = os.getenv("MONGODB_URI")
    client = AsyncIOMotorClient(uri)
    db = client.Personalized_Fitness_Database
    
    print("Seeding Exercises...")
    exercises_col = db.exercises
    exercises = [
        {
            "name": "Pushups",
            "category": "Strength",
            "muscle_group": "Chest",
            "equipment": "Bodyweight",
            "difficulty": "Beginner",
            "instructions": "Keep your back straight and lower your chest to the floor.",
            "met_value": 3.8
        },
        {
            "name": "Bench Press",
            "category": "Strength",
            "muscle_group": "Chest",
            "equipment": "Barbell",
            "difficulty": "Intermediate",
            "instructions": "Lower the bar to your mid-chest and press back up.",
            "met_value": 6.0
        },
        {
            "name": "Squats",
            "category": "Strength",
            "muscle_group": "Legs",
            "equipment": "Bodyweight",
            "difficulty": "Beginner",
            "instructions": "Lower your hips until your thighs are parallel to the floor.",
            "met_value": 5.0
        },
        {
            "name": "Running",
            "category": "Cardio",
            "muscle_group": "Full Body",
            "equipment": "None",
            "difficulty": "Beginner",
            "instructions": "Maintain a steady pace and breathe deeply.",
            "met_value": 8.0
        },
        {
            "name": "Deadlift",
            "category": "Strength",
            "muscle_group": "Back",
            "equipment": "Barbell",
            "difficulty": "Advanced",
            "instructions": "Keep your back flat and pull the bar up from the floor.",
            "met_value": 7.5
        }
    ]
    
    # Delete existing and insert new
    await exercises_col.delete_many({})
    await exercises_col.insert_many(exercises)
    print(f"Inserted {len(exercises)} exercises.")

    print("\nSeeding Food Items...")
    food_col = db.fooditems # Note: Mapping in generic.py handles food_items -> fooditems
    foods = [
        {
            "name": "Chicken Breast",
            "category": "Protein",
            "serving_size_g": 100,
            "calories": 165,
            "protein_g": 31,
            "carbs_g": 0,
            "fat_g": 3.6,
            "fiber_g": 0,
            "sodium_mg": 74,
            "potassium_mg": 256,
            "calcium_mg": 15,
            "iron_mg": 1,
            "magnesium_mg": 29,
            "primary_nutrient": "Protein"
        },
        {
            "name": "Brown Rice",
            "category": "Carbohydrates",
            "serving_size_g": 100,
            "calories": 111,
            "protein_g": 2.6,
            "carbs_g": 23,
            "fat_g": 0.9,
            "fiber_g": 1.8,
            "sodium_mg": 5,
            "potassium_mg": 43,
            "calcium_mg": 10,
            "iron_mg": 0.4,
            "magnesium_mg": 43,
            "primary_nutrient": "Carbohydrates"
        },
        {
            "name": "Broccoli",
            "category": "Vegetables",
            "serving_size_g": 100,
            "calories": 34,
            "protein_g": 2.8,
            "carbs_g": 7,
            "fat_g": 0.4,
            "fiber_g": 2.6,
            "sodium_mg": 33,
            "potassium_mg": 316,
            "calcium_mg": 47,
            "iron_mg": 0.7,
            "magnesium_mg": 21,
            "primary_nutrient": "Vitamins"
        },
        {
            "name": "Whole Egg",
            "category": "Protein",
            "serving_size_g": 50,
            "calories": 78,
            "protein_g": 6.3,
            "carbs_g": 0.6,
            "fat_g": 5.3,
            "fiber_g": 0,
            "sodium_mg": 62,
            "potassium_mg": 63,
            "calcium_mg": 25,
            "iron_mg": 0.6,
            "magnesium_mg": 5,
            "primary_nutrient": "Protein"
        },
        {
            "name": "Almonds",
            "category": "Fats",
            "serving_size_g": 30,
            "calories": 173,
            "protein_g": 6,
            "carbs_g": 6,
            "fat_g": 15,
            "fiber_g": 3.5,
            "sodium_mg": 0,
            "potassium_mg": 200,
            "calcium_mg": 75,
            "iron_mg": 1,
            "magnesium_mg": 80,
            "primary_nutrient": "Fats"
        }
    ]
    
    await food_col.delete_many({})
    await food_col.insert_many(foods)
    print(f"Inserted {len(foods)} food items.")
    
    print("\nDatabase seeding complete!")
    client.close()

if __name__ == "__main__":
    asyncio.run(seed_database())
