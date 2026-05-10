import asyncio
import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv

async def make_admin(email: str):
    load_dotenv()
    uri = os.getenv("MONGODB_URI")
    client = AsyncIOMotorClient(uri)
    db = client.Personalized_Fitness_Database
    users = db.users
    
    result = await users.update_one(
        {"email": email.lower().strip()},
        {"$set": {"is_admin": True}}
    )
    
    if result.modified_count > 0:
        print(f"User {email} is now an ADMIN.")
    else:
        print(f"User {email} not found or already an admin.")
    
    client.close()

if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        asyncio.run(make_admin(sys.argv[1]))
    else:
        print("Please provide an email address.")
