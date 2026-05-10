/**
 * Maps API/MongoDB error messages to safe, user-facing messages.
 */
export function friendlyDbError(err: unknown, fallback = "Something went wrong. Please try again."): string {
  // eslint-disable-next-line no-console
  console.error("[api error]", err);
  if (err instanceof Error) {
    const msg = err.message.toLowerCase();
    if (msg.includes("already exists") || msg.includes("duplicate") || msg.includes("e11000")) {
      return "That record already exists.";
    }
    if (msg.includes("not found")) return "Record not found.";
    if (msg.includes("unauthorized") || msg.includes("invalid token")) return "You are not authorized.";
    if (msg.includes("validation") || msg.includes("required")) return "Some required fields are missing or invalid.";
    if (err.message) return err.message;
  }
  return fallback;
}
