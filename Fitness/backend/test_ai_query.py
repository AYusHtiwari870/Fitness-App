import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
from dotenv import load_dotenv

load_dotenv()

async def test_ai_query():
    uri = os.getenv("MONGODB_URI")
    client = AsyncIOMotorClient(uri)
    db = client.Personalized_Fitness_Database
    
    # Use the test user ID from previous debug output
    user_id_str = "6a00528127c25b094f087830"
    user_id = ObjectId(user_id_str)
    
    print(f"Searching for profile with user_id={user_id} (type: {type(user_id)})")
    
    # Try different collection names just in case
    for col_name in ["profiles", "profile"]:
        col = db[col_name]
        profile = await col.find_one({"user_id": user_id})
        print(f"Collection '{col_name}' result: {'Found' if profile else 'Not Found'}")
        
        if not profile:
            # Try string match
            profile_str = await col.find_one({"user_id": user_id_str})
            print(f"Collection '{col_name}' (string match) result: {'Found' if profile_str else 'Not Found'}")

    # Let's see what's actually in 'profiles'
    print("\nActual records in 'profiles':")
    async for p in db.profiles.find().limit(5):
        uid = p.get('user_id')
        print(f"Record _id: {p['_id']}, user_id: {uid} (type: {type(uid)})")
        print(f"Match check: {uid == user_id}")

if __name__ == "__main__":
    asyncio.run(test_ai_query())
