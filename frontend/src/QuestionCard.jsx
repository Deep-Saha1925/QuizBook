import { useState } from "react";

export default function QuestionCard({ q, number, onDelete, onSave, onRegenerate }) {
  const [show, setShow] = useState(false);
  const [draft, setDraft] = useState(null); // null = not editing
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  function startEdit() {
    setDraft({
      question: q.question,
      options: [...q.options],
      correct_index: q.correct_index,
      explanation: q.explanation,
    });
  }

  async function regen() {
    setError("");
    setBusy(true);
    try {
      await onRegenerate();
      setShow(false);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  async function save() {
    setError("");
    try {
      await onSave(draft);
      setDraft(null);
    } catch (e) {
      setError(e.message);
    }
  }

  if (draft) {
    return (
      <div className="question">
        <textarea
          value={draft.question}
          onChange={(e) => setDraft({ ...draft, question: e.target.value })}
        />
        {draft.options.map((opt, i) => (
          <div className="row" key={i}>
            <input
              type="radio"
              name={`correct-${q.id}`}
              checked={draft.correct_index === i}
              onChange={() => setDraft({ ...draft, correct_index: i })}
              style={{ width: "auto" }}
            />
            <input
              value={opt}
              onChange={(e) => {
                const options = [...draft.options];
                options[i] = e.target.value;
                setDraft({ ...draft, options });
              }}
            />
          </div>
        ))}
        <textarea
          value={draft.explanation}
          onChange={(e) => setDraft({ ...draft, explanation: e.target.value })}
        />
        <div className="row">
          <button onClick={save}>Save changes</button>
          <button className="secondary" onClick={() => setDraft(null)}>Cancel</button>
        </div>
        {error && <p className="error">{error}</p>}
      </div>
    );
  }

  return (
    <div className="question">
      <strong>Q{number}. {q.question}</strong>
      <ol type="A">
        {q.options.map((opt, i) => (
          <li key={i} className={show && i === q.correct_index ? "correct" : ""}>{opt}</li>
        ))}
      </ol>
      <div className="row">
        <button className="secondary" onClick={() => setShow(!show)}>
          {show ? "Hide answer" : "Show answer"}
        </button>
        {onSave && <button className="secondary" onClick={startEdit}>Edit</button>}
        {onDelete && <button className="secondary" onClick={onDelete}>Delete</button>}
        {onRegenerate && (
          <button className="secondary" onClick={regen} disabled={busy}>
            {busy ? "Regenerating..." : "Regenerate"}
          </button>
        )}
        {error && <p className="error">{error}</p>}
      </div>
      {show && (
        <div className="details">
          <p><b>Explanation:</b> {q.explanation}</p>
          <p><b>Source text:</b> "{q.supporting_text}"</p>
        </div>
      )}
      <p className="source">{q.document} · page {q.page} · {q.difficulty}</p>
    </div>
  );
}