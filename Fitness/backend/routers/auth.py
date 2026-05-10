from fastapi import APIRouter, Depends, HTTPException, status, Header
from pydantic import BaseModel
from typing import Optional
from database import get_collection
from models.schemas import UserCreate, UserInDB
from services.auth_utils import get_password_hash, verify_password, create_access_token, decode_access_token
from bson import ObjectId

router = APIRouter(prefix="/api/auth", tags=["auth"])

class LoginRequest(BaseModel):
    email: str
    password: str

class SignUpRequest(BaseModel):
    email: str
    password: str
    full_name: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    height_cm: Optional[float] = None
    weight_kg: Optional[float] = None
    goal: Optional[str] = None
    activity_level: Optional[str] = None

async def get_current_user(authorization: Optional[str] = Header(None)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    token = authorization.split(" ")[1]
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    user_id = payload.get("id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Invalid token payload")
    
    users = await get_collection("users")
    user = await users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user

async def admin_required(current_user: dict = Depends(get_current_user)):
    if not current_user.get("is_admin"):
        raise HTTPException(status_code=403, detail="Admin access required")
    return current_user

@router.post("/signup")
@router.post("/register")
async def signup(req: SignUpRequest):
    users = await get_collection("users")
    existing = await users.find_one({"email": req.email.lower().strip()})
    if existing:
        raise HTTPException(status_code=409, detail="An account with this email already exists")
    
    hashed_password = get_password_hash(req.password)
    user_doc = {
        "email": req.email.lower().strip(),
        "password": hashed_password,
        "is_admin": False # Default to False
    }
    result = await users.insert_one(user_doc)
    user_id = str(result.inserted_id)
    
    # Initialize profile and preferences
    profiles = await get_collection("profiles")
    prefs = await get_collection("user_preferences")
    
    profile_doc = {
        "user_id": ObjectId(user_id),
        "full_name": req.full_name,
        "age": req.age,
        "gender": req.gender,
        "height_cm": req.height_cm,
        "weight_kg": req.weight_kg,
        "goal": req.goal,
        "activity_level": req.activity_level
    }
    
    await profiles.insert_one(profile_doc)
    await prefs.insert_one({"user_id": ObjectId(user_id)})
    
    token = create_access_token({"id": user_id})
    return {"token": token, "user": {"id": user_id, "email": user_doc["email"], "is_admin": user_doc["is_admin"]}}

@router.post("/login")
async def login(req: LoginRequest):
    users = await get_collection("users")
    user = await users.find_one({"email": req.email.lower().strip()})
    if not user or not verify_password(req.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    user_id = str(user["_id"])
    token = create_access_token({"id": user_id})
    return {"token": token, "user": {"id": user_id, "email": user["email"], "is_admin": user.get("is_admin", False)}}

@router.get("/me")
async def me(current_user: dict = Depends(get_current_user)):
    user_id = current_user["_id"]
    profiles = await get_collection("profiles")
    profile = await profiles.find_one({"user_id": user_id})
    
    if profile:
        profile["_id"] = str(profile["_id"])
        profile["user_id"] = str(profile["user_id"])
    
    return {
        "user": {
            "id": str(user_id), 
            "email": current_user["email"], 
            "is_admin": current_user.get("is_admin", False)
        }, 
        "profile": profile
    }

@router.get("/stats")
async def get_stats(current_user: dict = Depends(admin_required)):
    users_col = await get_collection("users")
    profiles_col = await get_collection("profiles")
    plans_col = await get_collection("workout_plans")
    metrics_col = await get_collection("body_metrics")
    
    user_count = await users_col.count_documents({})
    profile_count = await profiles_col.count_documents({})
    plan_count = await plans_col.count_documents({})
    metric_count = await metrics_col.count_documents({})
    
    return {
        "total_users": user_count,
        "completed_profiles": profile_count,
        "total_workout_plans": plan_count,
        "total_metrics_logged": metric_count
    }

@router.get("/streak")
async def get_streak(current_user: dict = Depends(get_current_user)):
    user_id = current_user["_id"]
    metrics_col = await get_collection("body_metrics")
    ex_logs_col = await get_collection("exercise_logs")
    
    # Get all unique dates from logs
    metrics = await metrics_col.find({"user_id": user_id}, {"logged_at": 1}).to_list(length=1000)
    exercises = await ex_logs_col.find({"user_id": user_id}, {"logged_at": 1}).to_list(length=1000)
    
    dates = set()
    for m in metrics:
        if m.get("logged_at"):
            dates.add(m["logged_at"].date() if isinstance(m["logged_at"], datetime.datetime) else datetime.datetime.fromisoformat(str(m["logged_at"]).replace('Z', '+00:00')).date())
    for e in exercises:
        if e.get("logged_at"):
            dates.add(e["logged_at"].date() if isinstance(e["logged_at"], datetime.datetime) else datetime.datetime.fromisoformat(str(e["logged_at"]).replace('Z', '+00:00')).date())
            
    if not dates:
        return {"streak": 0}
        
    sorted_dates = sorted(list(dates), reverse=True)
    today = datetime.datetime.utcnow().date()
    yesterday = today - datetime.timedelta(days=1)
    
    if sorted_dates[0] < yesterday:
        return {"streak": 0}
        
    streak = 0
    curr = today if sorted_dates[0] == today else yesterday
    
    for d in sorted_dates:
        if d == curr:
            streak += 1
            curr -= datetime.timedelta(days=1)
        elif d < curr:
            break
            
    return {"streak": streak}
