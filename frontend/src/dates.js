// The API stores times in UTC, but SQLite drops the timezone marker, so the
// API sends e.g. "2026-12-13T10:15:00" with no "Z". Browsers would read that
// as LOCAL time and show the wrong hour. We add the "Z" (meaning UTC) ourselves.
export function parseApiTimestamp(value) {
  const hasTimezone = /Z$|[+-]\d{2}:\d{2}$/.test(value);
  return new Date(hasTimezone ? value : `${value}Z`);
}

export function formatTimestamp(value) {
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(parseApiTimestamp(value));
}


// "2026-12-13" -> "Dec 13". Read as UTC so the day never shifts by timezone.
export function formatDay(value) {
  return new Intl.DateTimeFormat(undefined, {
    month: "short",
    day: "numeric",
    timeZone: "UTC",
  }).format(new Date(`${value}T00:00:00Z`));
}