import { useEffect, useState } from "react";
import * as api from "./api";

function PageEditor({ token, page, onChanged }) {
  const [text, setText] = useState(page.text);
  const [msg, setMsg] = useState("");

  async function save() {
    try {
      await api.savePage(token, page.id, text);
      setMsg("Saved. Re-index to apply.");
      onChanged();
    } catch (e) {
      setMsg(e.message);
    }
  }

  return (
    <div className="question">
      <b>Page {page.page_number}</b>{" "}
      <span className="source">
        {page.ocr_confidence == null
          ? "(text read directly from PDF)"
          : `(OCR confidence ${page.ocr_confidence.toFixed(0)}/100)`}
      </span>
      <textarea
        style={{ minHeight: 160 }}
        value={text}
        onChange={(e) => setText(e.target.value)}
      />
      <button className="secondary" onClick={save}>Save page text</button>
      {msg && <span className="source"> {msg}</span>}
    </div>
  );
}

export default function Documents({ token, refreshKey }) {
  const [docs, setDocs] = useState([]);
  const [open, setOpen] = useState(null); // { doc, pages }
  const [msg, setMsg] = useState("");

  async function load() {
    setDocs(await api.listDocuments(token));
  }

  useEffect(() => {
    load().catch((e) => setMsg(e.message));
  }, [refreshKey]);

  async function review(doc) {
    setMsg("");
    setOpen({ doc, pages: await api.getPages(token, doc.id) });
  }

  async function reindex(doc) {
    setMsg("Re-indexing...");
    try {
      const r = await api.reindexDocument(token, doc.id);
      setMsg(`Re-indexed "${doc.title}": ${r.chunks} chunks.`);
      load();
    } catch (e) {
      setMsg(e.message);
    }
  }

  async function remove(doc) {
    if (!window.confirm(`Delete "${doc.title}" and its indexed text?`)) return;
    await api.deleteDocument(token, doc.id);
    if (open?.doc.id === doc.id) setOpen(null);
    load();
  }

  return (
    <div className="card">
      <h2>Your documents</h2>
      {docs.length === 0 && <p className="source">No documents yet.</p>}
      {docs.map((d) => (
        <div className="row" key={d.id} style={{ alignItems: "center", margin: "6px 0" }}>
          <span style={{ flex: 1 }}>
            <b>{d.title}</b> <span className="source">({d.pages} pages, {d.status})</span>
          </span>
          <button onClick={() => review(d)}>Review text</button>
          <button className="secondary" onClick={() => reindex(d)}>Re-index</button>
          <button className="secondary" onClick={() => remove(d)}>Delete</button>
        </div>
      ))}
      {msg && <p className="ok">{msg}</p>}
      {open &&
        open.pages.map((p) => (
          <PageEditor key={p.id} token={token} page={p} onChanged={load} />
        ))}
    </div>
  );
}