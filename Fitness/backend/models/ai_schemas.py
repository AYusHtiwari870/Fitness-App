from pydantic import BaseModel, Field
from typing import List

from typing import List, Any

class ExerciseItem(BaseModel):
    name: str
    sets: Any
    reps: str
    rest: str

class DayPlan(BaseModel):
    day: str
    focus: str
    duration: str
    exercises: List[ExerciseItem]

class WeeklyPlan(BaseModel):
    name: str
    summary: str
    days: List[DayPlan]

class NutritionTarget(BaseModel):
    calories: float
    protein_g: float
    carbs_g: float
    fat_g: float
    water_ml: float
    notes: str
