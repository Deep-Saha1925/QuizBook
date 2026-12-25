const BASE = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

async function request(path, options = {}, token) {
  const headers = { ...(options.headers || {}) };
  if (token) headers.Authorization = `Bearer ${token}`;
  const res = await fetch(BASE + path, { ...options, headers });
  const data = await res.json().catch(() => null);
  
  if (res.status === 401 && token) {
    localStorage.removeItem("token");
    window.location.reload(); // back to the login screen
  }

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

export const saveQuiz = (token, payload) => request("/quizzes", json(payload), token);

export const listQuizzes = (token) => request("/quizzes", {}, token);

export const getQuiz = (token, id) => request(`/quizzes/${id}`, {}, token);

export const deleteQuiz = (token, id) =>
  request(`/quizzes/${id}`, { method: "DELETE" }, token);

export const deleteQuestion = (token, id) =>
  request(`/quizzes/questions/${id}`, { method: "DELETE" }, token);

export const updateQuestion = (token, id, body) =>
  request(
    `/quizzes/questions/${id}`,
    {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    },
    token
  );

export const listDocuments = (token) => request("/documents", {}, token);

export const getPages = (token, id) => request(`/documents/${id}/pages`, {}, token);

export const savePage = (token, pageId, text) =>
  request(
    `/documents/pages/${pageId}`,
    {
      method: "PUT",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text }),
    },
    token
  );

export const reindexDocument = (token, id) =>
  request(`/documents/${id}/reindex`, { method: "POST" }, token);

export const deleteDocument = (token, id) =>
  request(`/documents/${id}`, { method: "DELETE" }, token);

export const regenerateQuestion = (token, id) =>
  request(`/quizzes/questions/${id}/regenerate`, { method: "POST" }, token);

export async function downloadQuizPdf(token, id, withAnswers, title) {
  const res = await fetch(`${BASE}/quizzes/${id}/pdf?answers=${withAnswers}`, {
    headers: { Authorization: `Bearer ${token}` },
  });
  if (res.status === 401) {
    localStorage.removeItem("token");
    window.location.reload();
  }
  if (!res.ok) throw new Error("Could not create the PDF.");
  const url = URL.createObjectURL(await res.blob());
  const link = document.createElement("a");
  link.href = url;
  link.download = `${title}${withAnswers ? " - answer key" : ""}.pdf`;
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}