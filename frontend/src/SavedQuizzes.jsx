import { useEffect, useState, Fragment } from "react";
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

    async function exportPdf(quiz, withAnswers) {
    setError("");
    try {
      await api.downloadQuizPdf(token, quiz.id, withAnswers, quiz.title);
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <div className="card">
      <h2>My quizzes</h2>
      {error && <p className="error">{error}</p>}
      {quizzes.length === 0 && <p className="empty">No saved quizzes yet. Create one in the "Create quiz" tab.</p>}
      {quizzes.map((z) => {
        const isOpen = open?.id === z.id;
        return (
          <Fragment key={z.id}>
            <div className="item">
              <div className="item-title">
                {z.title}
                <small>{z.question_count} questions</small>
              </div>
              <button onClick={() => (isOpen ? setOpen(null) : openQuiz(z.id))}>
                {isOpen ? "Close" : "Open"}
              </button>
              <button className="secondary" onClick={() => exportPdf(z, false)}>Student PDF</button>
              <button className="secondary" onClick={() => exportPdf(z, true)}>Answer key PDF</button>
              <button className="danger" onClick={() => removeQuiz(z.id)}>Delete</button>
            </div>

            {isOpen && (
              <div className="open-quiz">
                {open.questions.length === 0 && (
                  <p className="empty">No questions left in this quiz.</p>
                )}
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
                <div className="row">
                  <button className="secondary" onClick={() => setOpen(null)}>Close quiz</button>
                </div>
              </div>
            )}
          </Fragment>
        );
      })}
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