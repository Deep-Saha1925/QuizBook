import { useEffect, useState } from "react";
import * as api from "./api";
import QuestionCard from "./QuestionCard";

export default function SavedQuizzes({ token, refreshKey }) {
  const [quizzes, setQuizzes] = useState([]);
  const [open, setOpen] = useState(null);
  const [error, setError] = useState("");

  async function load() {
    try {
      setQuizzes(await api.listQuizzes(token));
    } catch (e) {
      setError(e.message);
    }
  }

  // reload the list whenever the parent says a new quiz was saved
  useEffect(() => {
    load();
  }, [refreshKey]);

  async function openQuiz(id) {
    setError("");
    try {
      setOpen(await api.getQuiz(token, id));
    } catch (e) {
      setError(e.message);
    }
  }

  async function removeQuiz(id) {
    if (!window.confirm("Delete this quiz?")) return;
    await api.deleteQuiz(token, id);
    if (open?.id === id) setOpen(null);
    load();
  }

  async function removeQuestion(qid) {
    await api.deleteQuestion(token, qid);
    setOpen({ ...open, questions: open.questions.filter((q) => q.id !== qid) });
    load();
  }

  async function saveQuestion(qid, body) {
    const updated = await api.updateQuestion(token, qid, body);
    setOpen({ ...open, questions: open.questions.map((q) => (q.id === qid ? updated : q)) });
  }

  async function regenQuestion(qid) {
    const updated = await api.regenerateQuestion(token, qid);
    setOpen({ ...open, questions: open.questions.map((q) => (q.id === qid ? updated : q)) });
  }

  return (
    <div className="card">
      <h2>3. Saved quizzes</h2>
      {error && <p className="error">{error}</p>}
      {quizzes.length === 0 && <p className="source">No saved quizzes yet.</p>}
      {quizzes.map((z) => (
        <div className="row" key={z.id} style={{ alignItems: "center", margin: "6px 0" }}>
          <span style={{ flex: 1 }}>
            <b>{z.title}</b> <span className="source">({z.question_count} questions)</span>
          </span>
          <button onClick={() => openQuiz(z.id)}>Open</button>
          <button className="secondary" onClick={() => removeQuiz(z.id)}>Delete</button>
        </div>
      ))}
      {open && (
        <div>
          <h3>{open.title}</h3>
          {open.questions.map((q, i) => (
            <QuestionCard
              key={q.id}
              q={q}
              number={i + 1}
              onDelete={() => removeQuestion(q.id)}
              onSave={(body) => saveQuestion(q.id, body)}
              onRegenerate={() => regenQuestion(q.id)}
            />
          ))}
        </div>
      )}
    </div>
  );
}