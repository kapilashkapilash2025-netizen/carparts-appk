const BASE_URL = "http://127.0.0.1:8000";

export async function searchParts(query, sort = "low") {
  const url = `${BASE_URL}/search?q=${encodeURIComponent(query)}&sort=${sort}`;
  const res = await fetch(url);
  if (!res.ok) throw new Error("Backend error");
  return res.json();
}
