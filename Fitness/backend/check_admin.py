import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

load_dotenv()

async def check_admin():
    uri = os.getenv("MONGODB_URI")
    client = AsyncIOMotorClient(uri)
    db = client.Personalized_Fitness_Database
    
    user = await db.users.find_one({"email": "testuser123@example.com"})
    if user:
        print(f"User: {user['email']}, Is Admin: {user.get('is_admin')}")
    else:
        print("User not found")

if __name__ == "__main__":
    asyncio.run(check_admin())
