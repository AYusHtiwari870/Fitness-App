import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
from dotenv import load_dotenv

load_dotenv()

async def debug_db():
    uri = os.getenv("MONGODB_URI")
    client = AsyncIOMotorClient(uri)
    db = client.Personalized_Fitness_Database
    
    print("--- Users ---")
    users = await db.users.find().to_list(10)
    for u in users:
        print(f"ID: {u['_id']} (type: {type(u['_id'])}), Email: {u['email']}")
        
    print("\n--- Profiles ---")
    profiles = await db.profiles.find().to_list(10)
    for p in profiles:
        uid = p.get('user_id')
        print(f"Profile ID: {p['_id']}, User ID: {uid} (type: {type(uid)}), Name: {p.get('full_name')}")

    print("\n--- Body Metrics ---")
    metrics = await db.bodymetrics.find().to_list(10)
    for m in metrics:
        print(f"Metric ID: {m['_id']}, User ID: {m.get('user_id')}, Logged At: {m.get('logged_at')}")

if __name__ == "__main__":
    asyncio.run(debug_db())
