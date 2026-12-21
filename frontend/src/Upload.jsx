import { useState } from "react";
import * as api from "./api";

export default function Upload({ token, onUploaded }) {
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
      setResult(`"${doc.title}" is ready: ${doc.pages} page(s), ${doc.chunks} searchable chunks.`);
      setTitle("");
      setFile(null);
      onUploaded();
    } catch (e) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="card">
      <h2>Upload study material</h2>
      <p className="hint">Photos of textbook pages, scans, or PDFs (JPG, PNG, PDF).</p>
      <div className="grid">
        <div>
          <label>Subject</label>
          <input value={subject} onChange={(e) => setSubject(e.target.value)} />
        </div>
        <div>
          <label>Chapter</label>
          <input value={chapter} onChange={(e) => setChapter(e.target.value)} />
        </div>
      </div>
      <label>Document title</label>
      <input value={title} placeholder="e.g. Trees, pages 12-15" onChange={(e) => setTitle(e.target.value)} />
      <label>File</label>
      <input
        key={result} /* resets the file picker after a successful upload */
        type="file"
        accept=".jpg,.jpeg,.png,.pdf"
        onChange={(e) => setFile(e.target.files[0])}
      />
      <div className="row">
        <button onClick={submit} disabled={busy}>
          {busy ? (<><span className="spinner" />Reading text and indexing...</>) : "Upload and index"}
        </button>
      </div>
      {result && <p className="ok">{result}</p>}
      {error && <p className="error">{error}</p>}
    </div>
  );
}