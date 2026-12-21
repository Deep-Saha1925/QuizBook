import { useState } from "react";

const LABELS = {
  mcq: "multiple choice",
  true_false: "true/false",
  short_answer: "short answer",
  fill_blank: "fill in the blank",
};

export default function QuestionCard({ q, number, onDelete, onSave, onRegenerate }) {
  const [show, setShow] = useState(false);
  const [draft, setDraft] = useState(null); // null = not editing
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const hasOptions = q.options && q.options.length > 0;

  function startEdit() {
    setDraft({
      question: q.question,
      options: [...(q.options || [])],
      correct_index: q.correct_index,
      explanation: q.explanation,
      answer_text: q.answer_text || "",
    });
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
        {!hasOptions && (
          <input
            placeholder="Correct answer"
            value={draft.answer_text}
            onChange={(e) => setDraft({ ...draft, answer_text: e.target.value })}
          />
        )}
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
      {hasOptions && (
        <ol type="A">
          {q.options.map((opt, i) => (
            <li key={i} className={show && i === q.correct_index ? "correct" : ""}>{opt}</li>
          ))}
        </ol>
      )}
      {!hasOptions && show && (
        <p className="correct" style={{ padding: "4px 8px" }}>Answer: {q.answer_text}</p>
      )}
      <div className="row">
        <button className="secondary" onClick={() => setShow(!show)}>
          {show ? "Hide answer" : "Show answer"}
        </button>
        {onSave && <button className="secondary" onClick={startEdit}>Edit</button>}
        {onRegenerate && (
          <button className="secondary" onClick={regen} disabled={busy}>
            {busy ? "Regenerating..." : "Regenerate"}
          </button>
        )}
        {onDelete && <button className="secondary" onClick={onDelete}>Delete</button>}
      </div>
      {show && (
        <div className="details">
          <p><b>Explanation:</b> {q.explanation}</p>
          <p><b>Source text:</b> "{q.supporting_text}"</p>
        </div>
      )}
      <div className="meta">
        <span className="badge">{LABELS[q.type] || "multiple choice"}</span>
        <span className={`badge ${q.difficulty}`}>{q.difficulty}</span>
        <span className="source">{q.document} · page {q.page}</span>
      </div>
      {error && <p className="error">{error}</p>}
    </div>
  );
}