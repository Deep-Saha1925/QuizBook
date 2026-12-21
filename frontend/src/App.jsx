import { useState } from "react";
import CreateQuiz from "./CreateQuiz";
import Documents from "./Documents";
import Login from "./Login";
import SavedQuizzes from "./SavedQuizzes";
import Upload from "./Upload";

const TABS = [
  ["library", "Library"],
  ["create", "Create quiz"],
  ["quizzes", "My quizzes"],
];

export default function App() {
  const [token, setToken] = useState(localStorage.getItem("token"));
  const [tab, setTab] = useState("library");
  const [docRefresh, setDocRefresh] = useState(0);
  const [quizRefresh, setQuizRefresh] = useState(0);

  function handleLogin(t) {
    localStorage.setItem("token", t);
    setToken(t);
  }
  function logout() {
    localStorage.removeItem("token");
    setToken(null);
  }

  if (!token) return <Login onLogin={handleLogin} />;

  return (
    <>
      <div className="topbar">
        <div className="topbar-inner">
          <div className="brand">
            QuizBook<small>Turn your study material into quizzes</small>
          </div>
          <div className="tabs">
            {TABS.map(([key, label]) => (
              <button key={key} className={`tab ${tab === key ? "active" : ""}`} onClick={() => setTab(key)}>
                {label}
              </button>
            ))}
          </div>
          <button className="secondary" onClick={logout}>Logout</button>
        </div>
      </div>

      <div className="page">
        {/* hidden (not unmounted), so a generated quiz survives switching tabs */}
        <div hidden={tab !== "library"}>
          <Upload token={token} onUploaded={() => setDocRefresh((r) => r + 1)} />
          <Documents token={token} refreshKey={docRefresh} />
        </div>
        <div hidden={tab !== "create"}>
          <CreateQuiz
            token={token}
            docRefresh={docRefresh}
            onSaved={() => {
              setQuizRefresh((r) => r + 1);
              setTab("quizzes");
            }}
          />
        </div>
        <div hidden={tab !== "quizzes"}>
          <SavedQuizzes token={token} refreshKey={quizRefresh} />
        </div>
      </div>
    </>
  );
}