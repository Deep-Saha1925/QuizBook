import { useState } from "react";
import * as api from "./api";

function Login({ onLogin }) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");

  async function submit(mode) {
    setError("");
    try {
      if (mode === "register") await api.register(email, password);
      onLogin(await api.login(email, password));
    } catch (e) {
      setError(e.message);
    }
  }

  return (
    <div className="card">
      <h2>Login or register</h2>
      <input placeholder="Email" value={email} onChange={(e) => setEmail(e.target.value)} />
      <input
        type="password"
        placeholder="Password (min 8 chars)"
        value={password}
        onChange={(e) => setPassword(e.target.value)}
      />
      <div className="row">
        <button onClick={() => submit("login")}>Login</button>
        <button className="secondary" onClick={() => submit("register")}>
          Register
        </button>
      </div>
      {error && <p className="error">{error}</p>}
    </div>
  );
}

function Upload({ token }) {
  const [subject, setSubject] = useState("Computer Science");
  const [chapter, setChapter] = useState("Data Structures");
  const [title, setTitle] = useState("");
  const [file, setFile] = useState(null);
  const [busy, setBusy] = useState(false);
  const [result, setResult] = useState("");
  const [error, setError] = useState("");

  async function submit() {
    setError("");
    setResult("");
    if (!file || !title) return setError("Enter a title and choose a file.");
    setBusy(true);
    try {
      const ids = await api.createChapter(token, subject, chapter);
      const doc = await api.uploadDocument(token, title, ids.chapter_id, file);
      setResult(`Indexed "${doc.title}": ${doc.pages} page(s), ${doc.chunks} chunks.`);
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="card">
      <h2>1. Upload study material</h2>
      <input placeholder="Subject" value={subject} onChange={(e) => setSubject(e.target.value)} />
      <input placeholder="Chapter" value={chapter} onChange={(e) => setChapter(e.target.value)} />
      <input placeholder="Document title" value={title} onChange={(e) => setTitle(e.target.value)} />
      <input type="file" accept=".jpg,.jpeg,.png,.pdf" onChange={(e) => setFile(e.target.files[0])} />
      <button onClick={submit} disabled={busy}>
        {busy ? "Processing (OCR + embeddings)..." : "Upload"}
      </button>
      {result && <p className="ok">{result}</p>}
      {error && <p className="error">{error}</p>}
    </div>
  );
}

function QuestionCard({ q, number }) {
  const [show, setShow] = useState(false);
  return (
    <div className="question">
      <strong>
        Q{number}. {q.question}
      </strong>
      <ol type="A">
        {q.options.map((opt, i) => (
          <li key={i} className={show && i === q.correct_index ? "correct" : ""}>
            {opt}
          </li>
        ))}
      </ol>
      <button className="secondary" onClick={() => setShow(!show)}>
        {show ? "Hide answer" : "Show answer"}
      </button>
      {show && (
        <div className="details">
          <p>
            <b>Explanation:</b> {q.explanation}
          </p>
          <p>
            <b>Source text:</b> "{q.supporting_text}"
          </p>
        </div>
      )}
      <p className="source">
        {q.document} · page {q.page} · {q.difficulty}
      </p>
    </div>
  );
}

function QuizPanel({ token }) {
  const [topic, setTopic] = useState("");
  const [count, setCount] = useState(5);
  const [difficulty, setDifficulty] = useState("medium");
  const [busy, setBusy] = useState(false);
  const [quiz, setQuiz] = useState(null);
  const [error, setError] = useState("");

  async function generate() {
    setError("");
    setQuiz(null);
    setBusy(true);
    try {
      setQuiz(
        await api.generateQuiz(token, {
          topic,
          num_questions: Number(count),
          difficulty,
        })
      );
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="card">
      <h2>2. Generate a quiz</h2>
      <input placeholder="Topic, e.g. binary search tree" value={topic} onChange={(e) => setTopic(e.target.value)} />
      <div className="row">
        <input type="number" min="1" max="20" value={count} onChange={(e) => setCount(e.target.value)} />
        <select value={difficulty} onChange={(e) => setDifficulty(e.target.value)}>
          <option>easy</option>
          <option>medium</option>
          <option>hard</option>
        </select>
      </div>
      <button onClick={generate} disabled={busy || topic.length < 3}>
        {busy ? "Generating..." : "Generate"}
      </button>
      {error && <p className="error">{error}</p>}
      {quiz && (
        <div>
          {quiz.message && <p className="error">{quiz.message}</p>}
          <p className="source">
            {quiz.questions.length} question(s) · {quiz.dropped} dropped by validation
          </p>
          {quiz.questions.map((q, i) => (
            <QuestionCard key={i} q={q} number={i + 1} />
          ))}
        </div>
      )}
    </div>
  );
}

export default function App() {
  const [token, setToken] = useState(localStorage.getItem("token"));

  function handleLogin(t) {
    localStorage.setItem("token", t);
    setToken(t);
  }
  function logout() {
    localStorage.removeItem("token");
    setToken(null);
  }

  return (
    <div className="app">
      <header>
        <h1>QuizBook</h1>
        {token && <button className="secondary" onClick={logout}>Logout</button>}
      </header>
      {token ? (
        <>
          <Upload token={token} />
          <QuizPanel token={token} />
        </>
      ) : (
        <Login onLogin={handleLogin} />
      )}
    </div>
  );
}