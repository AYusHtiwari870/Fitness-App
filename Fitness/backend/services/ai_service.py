import os
import json
import requests
from typing import Dict, Any

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-flash-latest:generateContent?key={GEMINI_API_KEY}"

def generate_workout_plan(profile: Dict[str, Any]) -> Dict[str, Any]:
    if not GEMINI_API_KEY:
        return {
            "name": f"{profile.get('goal', 'Fitness')} Plan",
            "summary": "AI generation requires GEMINI_API_KEY.",
            "days": []
        }

    prompt = f"""
    You are an expert personal trainer. Create a 7-day workout plan for:
    Goal: {profile.get('goal', 'maintenance')}
    Activity Level: {profile.get('activity_level', 'beginner')}
    
    Return ONLY a raw JSON object matching this schema:
    {{
        "name": "Plan Name",
        "summary": "Short description",
        "days": [
            {{
                "day": "Monday",
                "focus": "Upper Body",
                "duration": "45 min",
                "exercises": [{{"name": "Pushups", "sets": "3", "reps": "12-15", "rest": "60s"}}]
            }}
        ]
    }}
    """

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 0.7}
    }

    try:
        response = requests.post(GEMINI_URL, json=payload)
        if response.status_code == 429:
            return {
                "name": f"{profile.get('goal', 'Fitness')} Plan (Standard)",
                "summary": "AI at capacity. Using standard plan.",
                "days": [
                    {"day": "Monday", "focus": "Upper Body", "duration": "45 min", "exercises": [{"name": "Pushups", "sets": "3", "reps": "12-15", "rest": "60s"}]},
                    {"day": "Tuesday", "focus": "Rest", "duration": "0 min", "exercises": []},
                    {"day": "Wednesday", "focus": "Lower Body", "duration": "45 min", "exercises": [{"name": "Squats", "sets": "3", "reps": "15", "rest": "60s"}]},
                    {"day": "Thursday", "focus": "Rest", "duration": "0 min", "exercises": []},
                    {"day": "Friday", "focus": "Core", "duration": "30 min", "exercises": [{"name": "Plank", "sets": "3", "reps": "45s", "rest": "30s"}]},
                    {"day": "Saturday", "focus": "Active Recovery", "duration": "20 min", "exercises": [{"name": "Walking", "sets": "1", "reps": "20 min", "rest": "0"}]},
                    {"day": "Sunday", "focus": "Rest", "duration": "0 min", "exercises": []}
                ]
            }
        response.raise_for_status()
        data = response.json()
        text = data['candidates'][0]['content']['parts'][0]['text'].strip()
        start_idx = text.find('{')
        end_idx = text.rfind('}')
        return json.loads(text[start_idx:end_idx+1])
    except Exception:
        return {"name": "Default Plan", "summary": "Error generating plan", "days": []}

def generate_nutrition_targets(profile: Dict[str, Any], prefs: Dict[str, Any]) -> Dict[str, Any]:
    if not GEMINI_API_KEY:
        return {"calories": 2000, "protein_g": 150, "carbs_g": 250, "fat_g": 65, "water_ml": 2500, "notes": "No key."}

    prompt = f"""
    Nutrition expert. Targets for:
    Goal: {profile.get('goal', 'maintenance')}
    Weight: {profile.get('weight_kg', '70')} kg
    
    Return ONLY a raw JSON:
    {{
        "calories": 2500, "protein_g": 160, "carbs_g": 300, "fat_g": 75, "water_ml": 3000, "notes": "..."
    }}
    """
    try:
        response = requests.post(GEMINI_URL, json={"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.2}})
        if response.status_code == 429:
            return {"calories": 2000, "protein_g": 150, "carbs_g": 250, "fat_g": 65, "water_ml": 2500, "notes": "AI at capacity."}
        response.raise_for_status()
        data = response.json()
        text = data['candidates'][0]['content']['parts'][0]['text'].strip()
        start_idx = text.find('{')
        end_idx = text.rfind('}')
        return json.loads(text[start_idx:end_idx+1])
    except Exception:
        return {"calories": 2000, "protein_g": 150, "carbs_g": 250, "fat_g": 65, "water_ml": 2500}

def search_exercise_info(query: str) -> Dict[str, Any]:
    if not GEMINI_API_KEY: return {"name": query, "category": "Strength", "met_value": 3.5}
    prompt = f"Fitness encyclopedia. Info for: {query}. Return JSON with name, category, muscle_group, met_value."
    try:
        response = requests.post(GEMINI_URL, json={"contents": [{"parts": [{"text": prompt}]}]})
        data = response.json()
        text = data['candidates'][0]['content']['parts'][0]['text'].strip()
        start_idx = text.find('{')
        end_idx = text.rfind('}')
        return json.loads(text[start_idx:end_idx+1])
    except Exception:
        return {"name": query, "category": "Strength", "met_value": 4.0}

def search_food_info(query: str) -> Dict[str, Any]:
    if not GEMINI_API_KEY: return {"name": query, "calories": 100}
    prompt = f"Nutrition expert. Macros for: {query}. Return JSON with name, calories, protein_g, carbs_g, fat_g, category."
    try:
        response = requests.post(GEMINI_URL, json={"contents": [{"parts": [{"text": prompt}]}]})
        data = response.json()
        text = data['candidates'][0]['content']['parts'][0]['text'].strip()
        start_idx = text.find('{')
        end_idx = text.rfind('}')
        return json.loads(text[start_idx:end_idx+1])
    except Exception:
        return {"name": query, "calories": 100, "protein_g": 5, "carbs_g": 10, "fat_g": 2}

def generate_daily_meal_plan(target: Dict[str, Any], prefs: Dict[str, Any]) -> Dict[str, Any]:
    # FALLBACK DATA
    fallback = {
        "day_summary": "Our AI is currently at capacity. Here is a high-protein balanced plan for your goal.",
        "meals": [
            {"time": "Breakfast", "name": "Greek Yogurt with Berries", "calories": 350, "macros": "P:25g, C:40g, F:10g", "ingredients": ["200g Greek Yogurt", "50g Blueberries"]},
            {"time": "Lunch", "name": "Grilled Chicken Salad", "calories": 500, "macros": "P:40g, C:20g, F:15g", "ingredients": ["150g Chicken", "Mixed Greens", "Olive Oil"]},
            {"time": "Snack", "name": "Apple & Almonds", "calories": 200, "macros": "P:5g, C:25g, F:10g", "ingredients": ["1 Apple", "15 Almonds"]},
            {"time": "Dinner", "name": "Baked Salmon with Broccoli", "calories": 550, "macros": "P:35g, C:15g, F:30g", "ingredients": ["150g Salmon", "150g Broccoli"]}
        ]
    }

    if not GEMINI_API_KEY:
        return fallback
        
    prompt = f"""
    Create a 1-day meal plan based on:
    Calories: {target.get('calories', 2000)} kcal
    Protein: {target.get('protein_g', 150)}g
    Diet: {prefs.get('diet_preference', 'non-veg')}
    
    Return ONLY raw JSON matching:
    {{
        "day_summary": "...",
        "meals": [
            {{
                "time": "...", "name": "...", "calories": 0, "macros": "P:0g, C:0g, F:0g", "ingredients": ["..."]
            }}
        ]
    }}
    """
    
    try:
        response = requests.post(GEMINI_URL, json={"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.5}})
        if response.status_code == 429:
            return fallback
        response.raise_for_status()
        data = response.json()
        text = data['candidates'][0]['content']['parts'][0]['text'].strip()
        start_idx = text.find('{')
        end_idx = text.rfind('}')
        if start_idx == -1 or end_idx == -1: return fallback
        return json.loads(text[start_idx:end_idx+1])
    except Exception as e:
        print(f"Meal Plan AI Error: {str(e)}")
        return fallback
