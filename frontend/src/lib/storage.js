// Crash-proof Web Storage access: a corrupted or unavailable value falls back instead of throwing.
export function readJSON(key, fallback, store) {
  try {
    const raw = (store || window.localStorage).getItem(key);
    if (raw == null) return fallback;
    const v = JSON.parse(raw);
    return v ?? fallback;
  } catch {
    return fallback;
  }
}

export function writeJSON(key, value, store) {
  try {
    (store || window.localStorage).setItem(key, JSON.stringify(value));
  } catch {
    /* quota / private mode: preference not kept */
  }
}

export function readChoice(key, allowed, fallback, store) {
  try {
    const v = (store || window.localStorage).getItem(key);
    return allowed.includes(v) ? v : fallback;
  } catch {
    return fallback;
  }
}
