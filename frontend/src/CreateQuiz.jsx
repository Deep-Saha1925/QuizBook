import { useEffect, useState } from "react";
import * as api from "./api";
import QuestionCard from "./QuestionCard";

export default function CreateQuiz({ token, docRefresh, onSaved }) {
  const [docs, setDocs] = useState([]);
  const [docId, setDocId] = useState("");
  const [topic, setTopic] = useState("");
  const [count, setCount] = useState(5);
  const [difficulty, setDifficulty] = useState("medium");
  const [questionType, setQuestionType] = useState("mcq");
  const [busy, setBusy] = useState(false);
  const [quiz, setQuiz] = useState(null);
  const [error, setError] = useState("");
  const [title, setTitle] = useState("");

  useEffect(() => {
    api.listDocuments(token).then(setDocs).catch(() => {});
  }, [docRefresh]);

  async function generate() {
    setError("");
    setQuiz(null);
    setBusy(true);
    try {
      const payload = {
        topic,
        num_questions: Number(count),
        difficulty,
        question_type: questionType,
      };
      if (docId) payload.document_ids = [Number(docId)];
      const result = await api.generateQuiz(token, payload);
      setQuiz(result);
      setTitle(topic);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  async function save() {
    setError("");
    try {
      await api.saveQuiz(token, { title, topic, questions: quiz.questions });
      setQuiz(null);
      setTopic("");
      onSaved();
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <div className="card">
      <h2>Create a quiz</h2>
      <p className="hint">Questions are written only from your uploaded material, with the source page shown.</p>

      <label>Topic</label>
      <input value={topic} placeholder="e.g. binary search trees" onChange={(e) => setTopic(e.target.value)} />

      <label>Use material from</label>
      <select value={docId} onChange={(e) => setDocId(e.target.value)}>
        <option value="">All my documents</option>
        {docs.map((d) => (
          <option key={d.id} value={d.id}>{d.title}</option>
        ))}
      </select>

      <div className="grid">
        <div>
          <label>Question type</label>
          <select value={questionType} onChange={(e) => setQuestionType(e.target.value)}>
            <option value="mcq">Multiple choice</option>
            <option value="true_false">True / False</option>
            <option value="short_answer">Short answer</option>
            <option value="fill_blank">Fill in the blank</option>
          </select>
        </div>
        <div>
          <label>Difficulty</label>
          <select value={difficulty} onChange={(e) => setDifficulty(e.target.value)}>
            <option value="easy">Easy</option>
            <option value="medium">Medium</option>
            <option value="hard">Hard</option>
          </select>
        </div>
        <div>
          <label>Number of questions</label>
          <input type="number" min="1" max="20" value={count} onChange={(e) => setCount(e.target.value)} />
        </div>
      </div>

      <div className="row">
        <button onClick={generate} disabled={busy || topic.length < 3}>
          {busy ? (<><span className="spinner" />Generating...</>) : "Generate quiz"}
        </button>
      </div>
      {error && <p className="error">{error}</p>}

      {quiz && (
        <div>
          {quiz.message && <p className="error">{quiz.message}</p>}
          {quiz.questions.length > 0 && (
            <>
              <h3>Preview ({quiz.questions.length} questions)</h3>
              <p className="hint">
                {quiz.dropped > 0 && `${quiz.dropped} draft question(s) were rejected because they did not match your material. `}
                Check the answers, then save.
              </p>
              <div className="row">
                <input className="grow" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="Quiz title" />
                <button onClick={save} disabled={!title}>Save quiz</button>
              </div>
              {quiz.questions.map((q, i) => (
                <QuestionCard key={i} q={q} number={i + 1} />
              ))}
            </>
          )}
        </div>
      )}
    </div>
  );
}