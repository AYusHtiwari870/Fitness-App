from fastapi import APIRouter, Depends, HTTPException
from database import get_collection
from routers.auth import get_current_user
from services.ai_service import generate_workout_plan, generate_nutrition_targets, search_exercise_info, search_food_info, generate_daily_meal_plan
from models.ai_schemas import WeeklyPlan, NutritionTarget
from bson import ObjectId
import datetime

router = APIRouter(prefix="/api/ai", tags=["ai"])


async def get_profile(user_id):
    """Fetch profile by ObjectId, falling back to string match."""
    profiles = await get_collection("profiles")
    profile = await profiles.find_one({"user_id": user_id})
    if not profile:
        profile = await profiles.find_one({"user_id": str(user_id)})
    return profile


@router.post("/generate-workout", response_model=WeeklyPlan)
async def generate_workout(current_user: dict = Depends(get_current_user)):
    user_id = current_user["_id"]
    print(f"AI: Generating workout for user_id={user_id}")

    profile = await get_profile(user_id)
    if not profile:
        raise HTTPException(status_code=400, detail="Profile not found. Please complete your profile first.")

    try:
        print(f"AI: Profile found: {profile.get('full_name')}. Calling Gemini...")
        plan_data = generate_workout_plan(profile)

        plans_col = await get_collection("workout_plans")

        # Deactivate old plans
        await plans_col.update_many({"user_id": user_id}, {"$set": {"is_active": False}})

        # Bug 5 fixed: store fields flat, not nested under "plan"
        plan_doc = {
            "user_id": user_id,
            "name": plan_data.get("name", "New Plan"),
            "summary": plan_data.get("summary", ""),
            "days": plan_data.get("days", []),
            "goal": profile.get("goal", "fitness"),
            "activity_level": profile.get("activity_level", "beginner"),
            "is_active": True,
            "created_at": datetime.datetime.utcnow()
        }
        await plans_col.insert_one(plan_doc)

        return plan_data
    except Exception as e:
        print(f"AI Error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate plan: {str(e)}")


@router.post("/generate-nutrition", response_model=NutritionTarget)
async def generate_nutrition(current_user: dict = Depends(get_current_user)):
    user_id = current_user["_id"]
    prefs_col = await get_collection("user_preferences")

    # Bug 4 fixed: use shared helper with string fallback
    profile = await get_profile(user_id)
    prefs = await prefs_col.find_one({"user_id": user_id}) or {}

    if not profile:
        raise HTTPException(status_code=400, detail="Profile not found. Please complete your profile first.")

    try:
        targets_data = generate_nutrition_targets(profile, prefs)

        # Bug 6 fixed: persist nutrition targets to DB
        targets_col = await get_collection("nutrition_targets")
        await targets_col.update_one(
            {"user_id": user_id},
            {"$set": {**targets_data, "user_id": user_id, "updated_at": datetime.datetime.utcnow()}},
            upsert=True
        )

        return targets_data
    except Exception as e:
        print(f"AI Error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to generate nutrition targets: {str(e)}")


@router.get("/search-exercise")
async def search_exercise(query: str, current_user: dict = Depends(get_current_user)):
    try:
        info = search_exercise_info(query)
        return info
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/search-food")
async def search_food(query: str, current_user: dict = Depends(get_current_user)):
    try:
        info = search_food_info(query)
        return info
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/generate-meal-plan")
async def generate_meal_plan(current_user: dict = Depends(get_current_user)):
    user_id = current_user["_id"]
    
    profile = await get_profile(user_id)
    prefs_col = await get_collection("user_preferences")
    prefs = await prefs_col.find_one({"user_id": user_id}) or {}
    targets_col = await get_collection("nutrition_targets")
    target = await targets_col.find_one({"user_id": user_id})
    
    if not target:
        raise HTTPException(status_code=400, detail="Please generate nutrition targets first.")
        
    try:
        plan = generate_daily_meal_plan(target, prefs)
        return plan
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
