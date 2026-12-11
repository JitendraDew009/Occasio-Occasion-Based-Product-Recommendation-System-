
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL ||
  "http://127.0.0.1:8000/api/v1";

export async function fetchOccasions() {
  const response = await fetch(`${API_BASE_URL}/occasions/`);

  if (!response.ok) {
    throw new Error("Unable to load occasions.");
  }

  return response.json();
}

export async function fetchRecommendations(occasion, limit = 10) {
  const response = await fetch(`${API_BASE_URL}/recommendations/`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      occasion,
      limit,
    }),
  });

  if (!response.ok) {
    const errorData = await response.json().catch(() => ({}));

    throw new Error(
      errorData.detail || "Unable to fetch recommendations."
    );
  }

  return response.json();
}
