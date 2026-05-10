/**
 * Generic, type-safe data-access layer over the MongoDB REST API.
 * All calls go to the Express/Mongoose backend at VITE_API_URL.
 */
import { api } from "@/lib/api";

// ─── Types ────────────────────────────────────────────────────────────────────

export type TableName =
  | "profiles"
  | "body_metrics"
  | "workout_plans"
  | "exercises"
  | "exercise_logs"
  | "food_items"
  | "nutrition_logs"
  | "nutrition_targets"
  | "water_logs"
  | "user_preferences"
  | "users";

// MongoDB docs have _id, but we expose it as id too for convenience
export type Row<T extends TableName> = MongoRow & TableShapes[T];
export type InsertRow<T extends TableName> = Partial<TableShapes[T]>;
export type UpdateRow<T extends TableName> = Partial<TableShapes[T]>;

interface MongoRow {
  _id: string;
  id?: string;       // alias for _id set by helpers below
  created_at?: string;
  updated_at?: string;
}

// ─── Table shapes (match Mongoose models) ─────────────────────────────────────

interface TableShapes {
  profiles: {
    user_id: string;
    full_name: string | null;
    age: number | null;
    gender: string | null;
    height_cm: number | null;
    weight_kg: number | null;
    goal: string | null;
    activity_level: string | null;
  };
  body_metrics: {
    user_id: string;
    weight_kg: number;
    chest_cm: number | null;
    waist_cm: number | null;
    hips_cm: number | null;
    arm_cm: number | null;
    notes: string | null;
    logged_at: string;
  };
  workout_plans: {
    user_id: string;
    name: string;
    goal: string;
    activity_level: string;
    plan: unknown;
    is_active: boolean;
  };
  exercises: {
    name: string;
    category: string;
    muscle_group: string | null;
    equipment: string | null;
    difficulty: string | null;
    instructions: string | null;
    met_value: number;
  };
  exercise_logs: {
    user_id: string;
    exercise_id: string | null;
    custom_name: string | null;
    sets: number | null;
    reps: number | null;
    weight_kg: number | null;
    duration_min: number | null;
    calories_burned: number | null;
    notes: string | null;
    logged_at: string;
  };
  food_items: {
    name: string;
    category: string;
    serving_size_g: number;
    calories: number;
    protein_g: number;
    carbs_g: number;
    fat_g: number;
    fiber_g: number;
    sodium_mg: number;
    potassium_mg: number;
    calcium_mg: number;
    iron_mg: number;
    magnesium_mg: number;
    primary_nutrient: string | null;
  };
  nutrition_logs: {
    user_id: string;
    food_item_id: string | null;
    custom_name: string | null;
    meal: string;
    servings: number;
    calories: number;
    protein_g: number;
    carbs_g: number;
    fat_g: number;
    logged_at: string;
  };
  nutrition_targets: {
    user_id: string;
    calories: number;
    protein_g: number;
    carbs_g: number;
    fat_g: number;
    fiber_g: number;
    water_ml: number;
    sodium_mg: number;
    potassium_mg: number;
    calcium_mg: number;
    iron_mg: number;
    magnesium_mg: number;
    source: string;
    notes: string | null;
  };
  water_logs: {
    user_id: string;
    amount: number;
    unit: string;
    logged_at: string;
  };
  user_preferences: {
    user_id: string;
    diet_preference: string;
    unit_system: string;
  };
  users: {
    email: string;
    is_admin: boolean;
  };
}

// ─── Options & Results ────────────────────────────────────────────────────────

export interface ListOptions<T extends TableName> {
  filters?: Partial<Record<keyof TableShapes[T], unknown>>;
  search?: string;
  orderBy?: string;
  ascending?: boolean;
  page?: number;
  pageSize?: number;
  userId?: string;
}

export interface ListResult<T> {
  rows: T[];
  count: number;
  page: number;
  pageSize: number;
  totalPages: number;
}

// ─── Normalise _id → id ───────────────────────────────────────────────────────

function normalise<T extends MongoRow>(doc: T): T {
  if (doc._id && !doc.id) doc.id = doc._id;
  return doc;
}

function normaliseList<T extends MongoRow>(docs: T[]): T[] {
  return docs.map(normalise);
}

// ─── Build query string ────────────────────────────────────────────────────────

function buildQS(params: Record<string, unknown>): string {
  const qs = new URLSearchParams();
  for (const [k, v] of Object.entries(params)) {
    if (v !== undefined && v !== null && v !== "") qs.set(k, String(v));
  }
  const s = qs.toString();
  return s ? `?${s}` : "";
}

// ─── CRUD API ─────────────────────────────────────────────────────────────────

export async function getAll<T extends TableName>(
  table: T,
  opts: ListOptions<T> = {}
): Promise<ListResult<Row<T>>> {
  const { filters = {}, search, orderBy, ascending = false, page = 1, pageSize = 50 } = opts;
  const params: Record<string, unknown> = { page, pageSize, ...filters };
  if (search) params.search = search;
  if (orderBy) params.orderBy = orderBy;
  params.ascending = String(ascending);

  const res = await api.get<ListResult<Row<T>>>(`/api/${table}${buildQS(params)}`);
  res.rows = normaliseList(res.rows);
  return res;
}

export async function getById<T extends TableName>(
  table: T,
  id: string
): Promise<Row<T> | null> {
  try {
    const doc = await api.get<Row<T>>(`/api/${table}/${id}`);
    return normalise(doc);
  } catch {
    return null;
  }
}

export async function createRecord<T extends TableName>(
  table: T,
  values: InsertRow<T>
): Promise<Row<T>> {
  const doc = await api.post<Row<T>>(`/api/${table}`, values);
  return normalise(doc);
}

export async function updateRecord<T extends TableName>(
  table: T,
  id: string,
  values: UpdateRow<T>
): Promise<Row<T>> {
  const doc = await api.patch<Row<T>>(`/api/${table}/${id}`, values);
  return normalise(doc);
}

export async function deleteRecord<T extends TableName>(
  table: T,
  id: string
): Promise<void> {
  await api.delete(`/api/${table}/${id}`);
}

export class DbError extends Error {
  constructor(public code: string, message: string, public details?: unknown) {
    super(message);
    this.name = "DbError";
  }
}
