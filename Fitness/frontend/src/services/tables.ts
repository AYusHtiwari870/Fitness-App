/**
 * Per-table typed service wrappers — works with the MongoDB REST API.
 */
import { getAll, getById, createRecord, updateRecord, deleteRecord, ListOptions, TableName, InsertRow, UpdateRow } from "./db";

const make = <T extends TableName>(name: T) => ({
  list: (opts?: ListOptions<T>) => getAll(name, opts),
  get: (id: string) => getById(name, id),
  create: (v: InsertRow<T>) => createRecord(name, v),
  update: (id: string, v: UpdateRow<T>) => updateRecord(name, id, v),
  remove: (id: string) => deleteRecord(name, id),
});

export const profilesService = make("profiles");
export const workoutPlansService = make("workout_plans");
export const bodyMetricsService = make("body_metrics");
export const foodItemsService = make("food_items");
export const exercisesService = make("exercises");
export const nutritionLogsService = make("nutrition_logs");
export const waterLogsService = make("water_logs");
export const exerciseLogsService = make("exercise_logs");
export const nutritionTargetsService = make("nutrition_targets");
export const userPreferencesService = make("user_preferences");
