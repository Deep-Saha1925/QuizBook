import { useState } from "react";
import * as api from "./api";

export default function Login({ onLogin }) {
  const [mode, setMode] = useState("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function submit() {
    setError("");
    setBusy(true);
    try {
      if (mode === "register") await api.register(email, password);
      onLogin(await api.login(email, password));
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="login-wrap">
      <div className="brand">QuizBook</div>
      <p className="tagline">Turn your study material into quizzes.</p>
      <div className="card">
        <div className="seg">
          <button className={mode === "login" ? "active" : ""} onClick={() => setMode("login")}>
            Login
          </button>
          <button className={mode === "register" ? "active" : ""} onClick={() => setMode("register")}>
            Create account
          </button>
        </div>
        <label>Email</label>
        <input value={email} onChange={(e) => setEmail(e.target.value)} placeholder="teacher@school.com" />
        <label>Password</label>
        <input
          type="password"
          value={password}
          placeholder="At least 8 characters"
          onChange={(e) => setPassword(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && submit()}
        />
        <div className="row">
          <button className="grow" onClick={submit} disabled={busy || !email || !password}>
            {busy ? "Please wait..." : mode === "login" ? "Login" : "Create account"}
          </button>
        </div>
        {error && <p className="error">{error}</p>}
      </div>
    </div>
  );
}