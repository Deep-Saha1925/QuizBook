const BASE = "http://127.0.0.1:8000";

async function request(path, options = {}, token) {
  const headers = { ...(options.headers || {}) };
  if (token) headers.Authorization = `Bearer ${token}`;
  const res = await fetch(BASE + path, { ...options, headers });
  const data = await res.json().catch(() => null);
  if (!res.ok) {
    const detail = data?.detail;
    throw new Error(
      typeof detail === "string" ? detail : JSON.stringify(detail) || res.statusText
    );
  }
  return data;
}

const json = (body) => ({
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(body),
});

export const register = (email, password) =>
  request("/auth/register", json({ email, password }));

export async function login(email, password) {
  // our login endpoint expects a form, with the email in a field called "username"
  const body = new URLSearchParams({ username: email, password });
  const data = await request("/auth/login", { method: "POST", body });
  return data.access_token;
}

export const createChapter = (token, subject_name, chapter_title) =>
  request("/library/chapters", json({ subject_name, chapter_title }), token);

export function uploadDocument(token, title, chapterId, file) {
  const form = new FormData();
  form.append("title", title);
  form.append("chapter_id", chapterId);
  form.append("file", file);
  return request("/documents/upload", { method: "POST", body: form }, token);
}

export const generateQuiz = (token, payload) =>
  request("/quizzes/generate", json(payload), token);