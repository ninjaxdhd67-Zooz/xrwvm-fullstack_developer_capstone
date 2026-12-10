export async function api(path, options = {}) {
  const headers = { Accept: "application/json" };
  if (options.method === "POST") {
    headers["Content-Type"] = "application/json";
    const cookie = document.cookie.split("; ").find(item => item.startsWith("csrftoken="));
    if (cookie) headers["X-CSRFToken"] = decodeURIComponent(cookie.split("=")[1]);
  }
  const response = await fetch("/djangoapp/" + path, { ...options, headers });
  const data = await response.json();
  if (!response.ok) throw new Error(data.message || "The request could not be completed.");
  return data;
}
